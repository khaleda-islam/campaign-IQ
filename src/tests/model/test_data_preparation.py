from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from model.data_preparation import (
    CATEGORICAL_FEATURES,
    NUMERIC_FEATURES,
    SELECTED_FEATURES,
    DataContractError,
    inspect_data,
    load_dataset,
    prepare_data,
    validate_contract,
)


def synthetic_frame(rows: int = 40) -> pd.DataFrame:
    """Create deterministic, aggregate-safe synthetic records."""

    labels = (["no"] * (rows // 2)) + (["yes"] * (rows - rows // 2))
    frame = pd.DataFrame(
        {
            "age": [18 + (index % 78) for index in range(rows)],
            "job": ["unknown" if index % 9 == 0 else "admin." for index in range(rows)],
            "marital": ["married" if index % 2 == 0 else "single" for index in range(rows)],
            "education": ["unknown" if index % 11 == 0 else "secondary" for index in range(rows)],
            "default": ["no" if index % 5 else "yes" for index in range(rows)],
            "balance": [1000 - index * 25 for index in range(rows)],
            "housing": ["yes" if index % 3 else "no" for index in range(rows)],
            "loan": ["no" if index % 4 else "yes" for index in range(rows)],
            "contact": ["unknown" if index % 7 == 0 else "cellular" for index in range(rows)],
            "pdays": [-1 if index % 10 == 0 else 30 + index for index in range(rows)],
            "previous": [0 if index % 10 == 0 else 1 for index in range(rows)],
            "poutcome": ["unknown" if index % 10 == 0 else "failure" for index in range(rows)],
            "day": [1 + (index % 28) for index in range(rows)],
            "month": ["jan"] * rows,
            "duration": [100 + index for index in range(rows)],
            "campaign": [1 + (index % 4) for index in range(rows)],
            "y": labels,
        }
    )
    return frame


def test_schema_validation_accepts_selected_synthetic_contract() -> None:
    frame = synthetic_frame()

    validated = validate_contract(frame)

    assert list(validated.columns) == list(SELECTED_FEATURES) + ["y"]
    assert set(validated["job"]) <= {"admin.", "unknown"}
    assert validated["pdays"].ge(-1).all()


@pytest.mark.parametrize(
    ("column", "bad_value", "message"),
    [
        ("age", 17, "provisional bounds"),
        ("pdays", 0, "0 is invalid"),
        ("job", "not-a-job", "unexpected values"),
        ("education", None, "Missing values"),
    ],
)
def test_contract_errors_are_explicit(
    column: str, bad_value: object, message: str
) -> None:
    frame = synthetic_frame()
    frame.loc[0, column] = bad_value

    with pytest.raises(DataContractError, match=message):
        validate_contract(frame)


def test_missing_target_column_is_explicit() -> None:
    frame = synthetic_frame().drop(columns=["y"])

    with pytest.raises(DataContractError, match="Missing required contract columns"):
        validate_contract(frame)


def test_inspection_reports_aggregate_feature_distributions() -> None:
    frame = synthetic_frame()

    profile = inspect_data(frame)

    assert profile.rows == len(frame)
    assert len(profile.source_columns) == 17
    assert profile.contract_columns == (*SELECTED_FEATURES, "y")
    assert profile.target_distribution == {"no": 20, "yes": 20}
    assert profile.numeric_distributions["age"]["min"] == 18
    assert profile.numeric_distributions["age"]["max"] == 57
    assert profile.categorical_distributions["job"]["unknown"] > 0
    assert "duration" not in profile.contract_columns
    assert set(profile.missing_counts.values()) == {0}


def test_missing_input_file_is_explicit(tmp_path: Path) -> None:
    missing = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError, match="Dataset not found"):
        load_dataset(missing)


def test_split_is_reproducible_and_stratified() -> None:
    frame = synthetic_frame(100)

    first = prepare_data(frame)
    second = prepare_data(frame)

    pd.testing.assert_frame_equal(first.x_train, second.x_train)
    pd.testing.assert_frame_equal(first.x_evaluation, second.x_evaluation)
    pd.testing.assert_series_equal(first.y_train, second.y_train)
    pd.testing.assert_series_equal(first.y_evaluation, second.y_evaluation)

    for partition in (first.y_train, first.y_evaluation):
        assert set(partition) == {"no", "yes"}
        assert 0.45 <= (partition == "yes").mean() <= 0.55


def test_preprocessing_is_fitted_only_on_training_partition() -> None:
    frame = synthetic_frame(100)
    prepared = prepare_data(frame)

    train_indices = prepared.x_train.index
    evaluation_indices = prepared.x_evaluation.index
    assert train_indices.is_unique
    assert evaluation_indices.is_unique
    assert train_indices.intersection(evaluation_indices).empty

    scaler = prepared.preprocessor.named_transformers_["numeric"]
    numeric_means = frame.loc[train_indices, list(NUMERIC_FEATURES)].mean().to_numpy()

    # The fitted scaler mean must equal the training partition, not the full data.
    assert (scaler.mean_ == numeric_means).all()
    assert prepared.x_evaluation_transformed.shape[0] == len(prepared.x_evaluation)

    encoder = prepared.preprocessor.named_transformers_["categorical"]
    assert set(CATEGORICAL_FEATURES).issubset(
        set(prepared.preprocessor.feature_names_in_)
    )
    assert encoder.handle_unknown == "ignore"
