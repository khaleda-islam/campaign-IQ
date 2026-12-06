"""FastAPI application for CampaignIQ."""

from contextlib import asynccontextmanager
import hashlib
import json
import logging
from pathlib import Path
from typing import AsyncIterator

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles

from model.data_preparation import SELECTED_FEATURES

from .schemas import HealthResponse, PredictionRequest, PredictionResponse


logger = logging.getLogger("campaigniq.api")
MODEL_DIR = Path(__file__).resolve().parents[2] / "model"
ARTIFACT_PATH = MODEL_DIR / "campaigniq_pipeline.joblib"
METADATA_PATH = MODEL_DIR / "campaigniq_pipeline.metadata.json"
FRONTEND_DIST_DIR = Path(__file__).resolve().parents[3] / "dist"


def load_trusted_pipeline() -> object:
    """Load and verify the US-05 artifact once during application startup."""
    digest = hashlib.sha256(ARTIFACT_PATH.read_bytes()).hexdigest()
    metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    if metadata["artifact_sha256"] != digest:
        raise RuntimeError("CampaignIQ model artifact failed integrity verification")
    if metadata["feature_order"] != list(SELECTED_FEATURES):
        raise RuntimeError("CampaignIQ model artifact feature order is incompatible")

    pipeline = joblib.load(ARTIFACT_PATH)
    classes = list(pipeline.classes_)
    if classes != ["no", "yes"]:
        raise RuntimeError("CampaignIQ model artifact target labels are incompatible")
    return pipeline


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    application.state.pipeline = load_trusted_pipeline()
    yield
    application.state.pipeline = None


app = FastAPI(
    title="CampaignIQ API",
    description=(
        "CampaignIQ prediction API. Prediction probabilities represent P(yes) "
        "and are model estimates, not established calibrated probabilities."
    ),
    version="0.2.0",
    lifespan=lifespan,
)


@app.get("/api/health", response_model=HealthResponse, tags=["health"])
def get_health() -> HealthResponse:
    """Report API service readiness without checking model availability."""
    return HealthResponse(status="ok", service="campaigniq-api", readiness="ready")


@app.post(
    "/api/predict",
    response_model=PredictionResponse,
    tags=["prediction"],
)
def predict(request: PredictionRequest, http_request: Request) -> PredictionResponse:
    """Run the trusted US-05 pipeline for a validated US-02 feature record."""
    pipeline = getattr(http_request.app.state, "pipeline", None)
    if pipeline is None:
        logger.error("Prediction pipeline is unavailable")
        raise HTTPException(
            status_code=503,
            detail="Prediction service is unavailable.",
        )

    feature_frame = pd.DataFrame(
        [request.model_dump()],
        columns=list(SELECTED_FEATURES),
    )
    try:
        predicted = pipeline.predict(feature_frame)
        probabilities = pipeline.predict_proba(feature_frame)
        classes = list(pipeline.classes_)
        positive_index = classes.index("yes")
        probability = float(probabilities[0, positive_index])
        label = str(predicted[0])
        if label not in {"no", "yes"}:
            raise ValueError("Prediction pipeline returned an unsupported label")
        return PredictionResponse(prediction=label, probability=probability)
    except Exception:
        logger.error("Prediction inference failed")
        raise HTTPException(
            status_code=500,
            detail="Prediction could not be completed.",
        ) from None


# Register the static mount after API endpoints so /api routes always take
# precedence. Local API-only development remains possible before `npm run build`.
if FRONTEND_DIST_DIR.is_dir():
    app.mount(
        "/",
        StaticFiles(directory=FRONTEND_DIST_DIR, html=True),
        name="frontend",
    )
