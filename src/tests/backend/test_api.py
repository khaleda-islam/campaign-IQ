"""Focused tests for the US-06 API foundation and schema contract."""

from fastapi.testclient import TestClient
import pytest
from pydantic import ValidationError

from backend.app.main import app
from backend.app.schemas import PredictionRequest, PredictionResponse


client = TestClient(app)

VALID_PAYLOAD = {
    "age": 42,
    "job": "admin.",
    "marital": "married",
    "education": "secondary",
    "default": "no",
    "balance": 1200,
    "housing": "no",
    "loan": "no",
    "contact": "cellular",
    "pdays": -1,
    "previous": 0,
    "poutcome": "unknown",
}


def test_health_reports_api_readiness_only() -> None:
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "campaigniq-api",
        "readiness": "ready",
    }


def test_openapi_docs_are_available() -> None:
    assert client.get("/docs").status_code == 200


def test_openapi_documents_contract_schemas_without_prediction_route() -> None:
    openapi = client.get("/openapi.json").json()

    assert "/api/predict" not in openapi["paths"]
    request_schema = openapi["components"]["schemas"]["PredictionRequest"]
    assert list(request_schema["properties"]) == list(VALID_PAYLOAD)
    assert openapi["components"]["schemas"]["PredictionResponse"]["properties"][
        "probability"
    ]["description"].find("Calibration has not been established") >= 0


def test_prediction_request_accepts_contract_and_preserves_feature_order() -> None:
    request = PredictionRequest.model_validate(VALID_PAYLOAD)

    assert list(request.model_dump()) == [
        "age",
        "job",
        "marital",
        "education",
        "default",
        "balance",
        "housing",
        "loan",
        "contact",
        "pdays",
        "previous",
        "poutcome",
    ]


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"age": "42"}, "age"),
        ({"age": True}, "age"),
        ({"age": 17}, "age"),
        ({"job": "unknown-job"}, "job"),
        ({"balance": 102128}, "balance"),
        ({"pdays": 0}, "pdays"),
        ({"previous": 276}, "previous"),
    ],
)
def test_prediction_request_rejects_invalid_values(
    changes: dict[str, object], message: str
) -> None:
    payload = {**VALID_PAYLOAD, **changes}

    with pytest.raises(ValidationError, match=message):
        PredictionRequest.model_validate(payload)


def test_prediction_request_rejects_missing_and_extra_fields() -> None:
    missing = {key: value for key, value in VALID_PAYLOAD.items() if key != "loan"}
    extra = {**VALID_PAYLOAD, "duration": 30}

    with pytest.raises(ValidationError, match="loan"):
        PredictionRequest.model_validate(missing)
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        PredictionRequest.model_validate(extra)


@pytest.mark.parametrize(
    "changes",
    [
        {"previous": 1},
        {"poutcome": "failure"},
    ],
)
def test_no_history_sentinel_requires_consistent_prior_history(
    changes: dict[str, object],
) -> None:
    with pytest.raises(ValidationError, match="When pdays is -1"):
        PredictionRequest.model_validate({**VALID_PAYLOAD, **changes})


@pytest.mark.parametrize("label", ["no", "yes"])
def test_prediction_response_contract_uses_target_labels_and_probability(
    label: str,
) -> None:
    response = PredictionResponse(prediction=label, probability=0.6)

    assert response.model_dump() == {"prediction": label, "probability": 0.6}
    assert "Calibration has not been established" in (
        PredictionResponse.model_fields["probability"].description or ""
    )


def test_prediction_response_rejects_out_of_range_probability() -> None:
    with pytest.raises(ValidationError, match="less than or equal to 1"):
        PredictionResponse(prediction="yes", probability=1.1)
