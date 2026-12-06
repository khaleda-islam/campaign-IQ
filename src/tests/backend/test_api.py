"""Focused tests for the US-06 API foundation and schema contract."""

from fastapi.testclient import TestClient
import pytest
from pydantic import ValidationError

from backend.app.main import FRONTEND_DIST_DIR, app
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


def test_production_frontend_is_served_at_root_when_built() -> None:
    if not FRONTEND_DIST_DIR.is_dir():
        pytest.skip("production frontend bundle is not built")

    response = client.get("/")

    assert response.status_code == 200
    assert "<div id=\"root\"></div>" in response.text


def test_openapi_docs_are_available() -> None:
    assert client.get("/docs").status_code == 200


def test_openapi_documents_prediction_route_and_contract_schemas() -> None:
    openapi = client.get("/openapi.json").json()

    assert "/api/predict" in openapi["paths"]
    assert "post" in openapi["paths"]["/api/predict"]
    assert "/api/health" in openapi["paths"]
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


def test_predict_accepts_synthetic_request_and_returns_documented_result() -> None:
    with TestClient(app) as prediction_client:
        response = prediction_client.post("/api/predict", json=VALID_PAYLOAD)

    assert response.status_code == 200
    body = response.json()
    assert body["prediction"] in {"no", "yes"}
    assert 0 <= body["probability"] <= 1
    assert body["prediction"] == "yes"
    assert body["probability"] == pytest.approx(0.5434407461, abs=1e-8)


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {key: value for key, value in VALID_PAYLOAD.items() if key != "age"},
        {**VALID_PAYLOAD, "age": "42"},
        {**VALID_PAYLOAD, "age": 17},
        {**VALID_PAYLOAD, "job": "unknown-job"},
        {**VALID_PAYLOAD, "pdays": 0},
        {**VALID_PAYLOAD, "duration": 30},
    ],
)
def test_predict_rejects_missing_or_invalid_input(payload: dict[str, object]) -> None:
    with TestClient(app) as prediction_client:
        response = prediction_client.post("/api/predict", json=payload)

    assert response.status_code == 422
    assert isinstance(response.json()["detail"], list)


def test_predict_malformed_json_returns_client_error() -> None:
    with TestClient(app) as prediction_client:
        response = prediction_client.post(
            "/api/predict",
            content="{",
            headers={"content-type": "application/json"},
        )

    assert response.status_code == 422


def test_predict_returns_service_unavailable_when_pipeline_is_not_loaded() -> None:
    with TestClient(app) as prediction_client:
        app.state.pipeline = None
        response = prediction_client.post("/api/predict", json=VALID_PAYLOAD)

    assert response.status_code == 503
    assert response.json() == {"detail": "Prediction service is unavailable."}
    assert "Traceback" not in response.text


class FailingPipeline:
    classes_ = ["no", "yes"]

    def predict(self, frame: object) -> object:
        raise IndexError("synthetic inference failure")

    def predict_proba(self, frame: object) -> object:
        raise AssertionError("predict_proba should not be reached")


def test_predict_surfaces_inference_failure_without_internal_details(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with TestClient(app) as prediction_client:
        app.state.pipeline = FailingPipeline()
        response = prediction_client.post("/api/predict", json=VALID_PAYLOAD)

    assert response.status_code == 500
    assert response.json() == {"detail": "Prediction could not be completed."}
    assert "synthetic inference failure" not in response.text
