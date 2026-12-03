from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routes.prediction import router as prediction_router

app = FastAPI(
    title="AgriSmart AI - Crop Recommendation API",
    description="CSE305 CA4 Production REST API serving the serialized StackingClassifier pipeline.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(prediction_router)


@app.get("/", tags=["Root"])
def root():
    return {
        "message": "AgriSmart AI Backend API is running.",
        "docs_url": "/docs",
        "health_endpoint": "/health",
        "predict_endpoint": "/predict",
    }
