from typing import List, Dict, Any
from pydantic import BaseModel, Field


class CropPredictionRequest(BaseModel):
    N: float = Field(..., ge=0, le=300, description="Soil Nitrogen content (kg/ha)")
    P: float = Field(..., ge=0, le=300, description="Soil Phosphorus content (kg/ha)")
    K: float = Field(..., ge=0, le=300, description="Soil Potassium content (kg/ha)")
    temperature: float = Field(..., ge=-5, le=60, description="Ambient temperature (C)")
    humidity: float = Field(..., ge=0, le=100, description="Relative atmospheric humidity (%)")
    ph: float = Field(..., ge=0, le=14, description="Soil pH level (0-14)")
    rainfall: float = Field(..., ge=0, le=1000, description="Seasonal rainfall (mm)")


class CropCandidate(BaseModel):
    rank: int
    crop: str
    probability: float
    confidence_pct: float


class CropPredictionResponse(BaseModel):
    status: str
    recommended_crop: str
    confidence: float
    confidence_pct: float
    top_3_recommendations: List[CropCandidate]
    engineered_summary: Dict[str, float]
    model_version: str


class HealthResponse(BaseModel):
    status: str
    service: str
    model_loaded: bool
    model_name: str
    model_version: str
    num_classes: int
    classes: List[str]
    metrics: Dict[str, Any]
