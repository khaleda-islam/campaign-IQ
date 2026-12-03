"""FastAPI application foundation for CampaignIQ."""

from typing import Any

from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi

from .schemas import HealthResponse, PredictionRequest, PredictionResponse

app = FastAPI(
    title="CampaignIQ API",
    description=(
        "CampaignIQ service foundation. Prediction probabilities, when "
        "provided by a future prediction route, represent P(yes) and are "
        "not established as calibrated."
    ),
    version="0.1.0",
)


@app.get("/api/health", response_model=HealthResponse, tags=["health"])
def get_health() -> HealthResponse:
    """Report API service readiness without checking model availability."""
    return HealthResponse(status="ok", service="campaigniq-api", readiness="ready")


def custom_openapi() -> dict[str, Any]:
    """Include the US-02 prediction schemas in docs without exposing a route."""
    if app.openapi_schema is not None:
        return app.openapi_schema

    schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )
    components = schema.setdefault("components", {}).setdefault("schemas", {})
    for model in (PredictionRequest, PredictionResponse):
        model_schema = model.model_json_schema(
            ref_template="#/components/schemas/{model}"
        )
        definitions = model_schema.pop("$defs", {})
        components.update(definitions)
        components[model.__name__] = model_schema

    app.openapi_schema = schema
    return schema


app.openapi = custom_openapi
