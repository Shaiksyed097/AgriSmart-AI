import sys
import json
from pathlib import Path
import numpy as np
import pandas as pd
import joblib
from fastapi import APIRouter, HTTPException

BACKEND_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BACKEND_DIR.parent
MODEL_PATH = ROOT_DIR / "models" / "model_pipeline.joblib"
METADATA_PATH = ROOT_DIR / "models" / "model_metadata.json"

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from schemas import CropPredictionRequest, CropPredictionResponse, CropCandidate, HealthResponse

router = APIRouter()

if not MODEL_PATH.exists():
    raise RuntimeError(f"Saved model pipeline not found at {MODEL_PATH}")

pipeline = joblib.load(MODEL_PATH)
metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8")) if METADATA_PATH.exists() else {}
CLASS_LABELS = getattr(pipeline, "classes_labels_", metadata.get("classes", []))
MODEL_VERSION = getattr(pipeline, "model_version_", metadata.get("model_version", "1.0.0"))


@router.get("/health", response_model=HealthResponse, tags=["System"])
def health_check():
    return HealthResponse(
        status="healthy",
        service="AgriSmart AI Inference API",
        model_loaded=pipeline is not None,
        model_name=metadata.get("model_name", "Stacking Classifier"),
        model_version=MODEL_VERSION,
        num_classes=len(CLASS_LABELS),
        classes=CLASS_LABELS,
        metrics=metadata.get("metrics", {}),
    )


@router.post("/predict", response_model=CropPredictionResponse, tags=["Inference"])
def predict_crop(payload: CropPredictionRequest):
    try:
        input_df = pd.DataFrame([{
            "N": payload.N,
            "P": payload.P,
            "K": payload.K,
            "temperature": payload.temperature,
            "humidity": payload.humidity,
            "ph": payload.ph,
            "rainfall": payload.rainfall,
        }])

        probs = pipeline.predict_proba(input_df)[0]
        top_indices = np.argsort(probs)[::-1][:3]

        top_3 = [
            CropCandidate(
                rank=rank,
                crop=CLASS_LABELS[idx],
                probability=round(float(probs[idx]), 4),
                confidence_pct=round(float(probs[idx]) * 100.0, 2),
            )
            for rank, idx in enumerate(top_indices, start=1)
        ]

        best = top_3[0]
        engineered_summary = {
            "NPK_total": round(payload.N + payload.P + payload.K, 2),
            "N_to_P_ratio": round(payload.N / (payload.P + 1e-5), 2),
            "temp_humidity_index": round((payload.temperature * payload.humidity) / 100.0, 2),
            "moisture_supply_index": round(payload.rainfall * (payload.humidity / 100.0), 2),
        }

        return CropPredictionResponse(
            status="success",
            recommended_crop=best.crop,
            confidence=best.probability,
            confidence_pct=best.confidence_pct,
            top_3_recommendations=top_3,
            engineered_summary=engineered_summary,
            model_version=MODEL_VERSION,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Inference error: {str(exc)}")
