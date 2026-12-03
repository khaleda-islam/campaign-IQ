from __future__ import annotations

import hashlib
import json
from pathlib import Path

import joblib
import pandas as pd
import pytest
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline

from model.data_preparation import SELECTED_FEATURES


MODEL_DIR = Path(__file__).resolve().parents[2] / "model"
ARTIFACT_PATH = MODEL_DIR / "campaigniq_pipeline.joblib"
METADATA_PATH = MODEL_DIR / "campaigniq_pipeline.metadata.json"


def synthetic_input() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "age": 42,
                "job": "admin.",
                "marital": "married",
                "education": "secondary",
                "default": "no",
                "balance": 1_200,
                "housing": "no",
                "loan": "no",
                "contact": "cellular",
                "pdays": -1,
                "previous": 0,
                "poutcome": "unknown",
            }
        ],
        columns=SELECTED_FEATURES,
    )


def test_trusted_artifact_has_approved_pipeline_schema_and_predicts() -> None:
    # This project-built artifact is trusted input; do not load external joblib files.
    pipeline = joblib.load(ARTIFACT_PATH)
    metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    sample = synthetic_input()

    assert isinstance(pipeline, Pipeline)
    assert list(pipeline.named_steps) == ["preprocessor", "classifier"]
    assert list(pipeline.feature_names_in_) == list(SELECTED_FEATURES)
    assert metadata["feature_order"] == list(SELECTED_FEATURES)
    preprocessor = pipeline.named_steps["preprocessor"]
    classifier = pipeline.named_steps["classifier"]
    assert isinstance(preprocessor.named_transformers_["numeric"], StandardScaler)
    encoder = preprocessor.named_transformers_["categorical"]
    assert isinstance(encoder, OneHotEncoder)
    assert encoder.handle_unknown == "ignore"
    assert isinstance(classifier, LogisticRegression)
    assert {
        key: classifier.get_params()[key]
        for key in ("class_weight", "max_iter", "random_state", "solver")
    } == {
        "class_weight": "balanced",
        "max_iter": 1000,
        "random_state": 42,
        "solver": "lbfgs",
    }
    assert list(pipeline.named_steps["classifier"].classes_) == ["no", "yes"]

    prediction = pipeline.predict(sample)
    probabilities = pipeline.predict_proba(sample)
    assert prediction.shape == (1,)
    assert prediction[0] in {"no", "yes"}
    assert probabilities.shape == (1, 2)
    assert probabilities[0].sum() == pytest.approx(1.0)
    assert prediction[0] == (
        "yes" if probabilities[0, 1] >= metadata["classifier"]["decision_threshold"]
        else "no"
    )
    assert prediction[0] == "yes"
    assert probabilities[0, 1] == pytest.approx(0.5434407461, abs=1e-8)


def test_sidecar_hash_and_schema_match_artifact() -> None:
    metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    digest = hashlib.sha256(ARTIFACT_PATH.read_bytes()).hexdigest()

    assert metadata["artifact_sha256"] == digest
    assert metadata["feature_order"] == list(SELECTED_FEATURES)
    assert metadata["features"]["age"] == {
        "type": "integer",
        "provisional_bounds_inclusive": [18, 95],
    }
    assert metadata["features"]["job"]["type"] == "categorical"
    assert metadata["features"]["job"]["categories"] == [
        "admin.",
        "blue-collar",
        "entrepreneur",
        "housemaid",
        "management",
        "retired",
        "self-employed",
        "services",
        "student",
        "technician",
        "unemployed",
        "unknown",
    ]
    assert metadata["target"]["labels"] == ["no", "yes"]
    assert metadata["classifier"]["decision_threshold"] == 0.5
    assert metadata["classifier"]["parameters"] == {
        "class_weight": "balanced",
        "max_iter": 1000,
        "random_state": 42,
        "solver": "lbfgs",
    }
    assert metadata["runtime"]["python"]
    assert metadata["probability_note"].find("calibration has not been tested") >= 0
