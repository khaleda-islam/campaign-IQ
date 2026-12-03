"""Repeatable US-03 data inspection, validation, and preprocessing workflow."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Sequence

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler


TARGET = "y"
SELECTED_FEATURES: tuple[str, ...] = (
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
)
NUMERIC_FEATURES: tuple[str, ...] = ("age", "balance", "pdays", "previous")
CATEGORICAL_FEATURES: tuple[str, ...] = (
    "job",
    "marital",
    "education",
    "default",
    "housing",
    "loan",
    "contact",
    "poutcome",
)

NUMERIC_BOUNDS: dict[str, tuple[int, int]] = {
    "age": (18, 95),
    "balance": (-8_019, 102_127),
    "pdays": (-1, 871),
    "previous": (0, 275),
}

CATEGORICAL_VALUES: dict[str, frozenset[str]] = {
    "job": frozenset(
        ("admin.", "blue-collar", "entrepreneur", "housemaid", "management",
         "retired", "self-employed", "services", "student", "technician",
         "unemployed", "unknown")
    ),
    "marital": frozenset(("divorced", "married", "single")),
    "education": frozenset(("primary", "secondary", "tertiary", "unknown")),
    "default": frozenset(("yes", "no")),
    "housing": frozenset(("yes", "no")),
    "loan": frozenset(("yes", "no")),
    "contact": frozenset(("cellular", "telephone", "unknown")),
    "poutcome": frozenset(("unknown", "failure", "other", "success")),
}

RANDOM_SEED = 42
TEST_SIZE = 0.20


class DataContractError(ValueError):
    """Raised when input data does not satisfy the US-02 feature contract."""


@dataclass(frozen=True)
class DataInspection:
    """Aggregate-only dataset profile suitable for repeatable reporting."""

    rows: int
    source_columns: tuple[str, ...]
    contract_columns: tuple[str, ...]
    dtypes: dict[str, str]
    missing_counts: dict[str, int]
    target_distribution: dict[str, int]
    numeric_distributions: dict[str, dict[str, int | float]]
    categorical_distributions: dict[str, dict[str, int]]


@dataclass(frozen=True)
class PreparedData:
    """Training/evaluation partitions and fitted preprocessing output."""

    x_train: pd.DataFrame
    x_evaluation: pd.DataFrame
    y_train: pd.Series
    y_evaluation: pd.Series
    preprocessor: ColumnTransformer
    x_train_transformed: np.ndarray
    x_evaluation_transformed: np.ndarray


def default_input_path() -> Path:
    return Path(__file__).resolve().parents[2] / "data" / "raw" / "bank-full.csv"


def load_dataset(path: str | Path) -> pd.DataFrame:
    """Load a semicolon-delimited CSV and fail clearly if it cannot be read."""

    csv_path = Path(path)
    if not csv_path.exists():
        raise FileNotFoundError(f"Dataset not found: {csv_path}")
    if not csv_path.is_file():
        raise DataContractError(f"Dataset path is not a file: {csv_path}")

    try:
        frame = pd.read_csv(csv_path, sep=";")
    except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError) as exc:
        raise DataContractError(f"Invalid CSV at {csv_path}: {exc}") from exc
    if frame.empty:
        raise DataContractError(f"Dataset is empty: {csv_path}")
    return frame


def validate_contract(frame: pd.DataFrame) -> pd.DataFrame:
    """Validate the target and US-02 approved feature contract."""

    required = set(SELECTED_FEATURES) | {TARGET}
    missing_columns = sorted(required.difference(frame.columns))
    if missing_columns:
        raise DataContractError(
            "Missing required contract columns: " + ", ".join(missing_columns)
        )

    contract_columns = list(SELECTED_FEATURES) + [TARGET]
    data = frame.loc[:, contract_columns].copy()

    missing = data.isna().sum()
    missing_columns = sorted(name for name, count in missing.items() if count > 0)
    if missing_columns:
        raise DataContractError(
            "Missing values are not permitted by US-03: "
            + ", ".join(missing_columns)
            + ". Re-run with complete synthetic/local records."
        )

    if set(data[TARGET].unique()) - {"yes", "no"}:
        raise DataContractError("Target 'y' must contain only 'yes' and 'no'")
    if data[TARGET].nunique() != 2:
        raise DataContractError("Target 'y' must contain both 'yes' and 'no'")

    for name in NUMERIC_FEATURES:
        if not pd.api.types.is_numeric_dtype(data[name]):
            raise DataContractError(f"Numeric feature '{name}' must contain integer values")
        if not (data[name].dropna() % 1 == 0).all():
            raise DataContractError(f"Numeric feature '{name}' must contain integers")
        minimum, maximum = NUMERIC_BOUNDS[name]
        invalid = data[(data[name] < minimum) | (data[name] > maximum)]
        if not invalid.empty:
            raise DataContractError(
                f"Numeric feature '{name}' has values outside provisional bounds "
                f"{minimum} through {maximum}"
            )
    invalid_pdays_zero = data["pdays"] == 0
    if invalid_pdays_zero.any():
        raise DataContractError(
            "Numeric feature 'pdays' may be -1 or range 1 through 871; 0 is invalid"
        )

    for name, allowed in CATEGORICAL_VALUES.items():
        unexpected = sorted(set(data[name].astype(str).unique()).difference(allowed))
        if unexpected:
            raise DataContractError(
                f"Categorical feature '{name}' has unexpected values: "
                + ", ".join(unexpected)
            )

    no_history = data["pdays"] == -1
    if no_history.any():
        if not (
            (data.loc[no_history, "previous"] == 0).all()
            and (data.loc[no_history, "poutcome"] == "unknown").all()
        ):
            raise DataContractError(
                "pdays=-1 must retain semantics: previous=0 and poutcome='unknown'"
            )

    return data


def inspect_data(frame: pd.DataFrame) -> DataInspection:
    """Create an aggregate-only profile; it never serializes individual rows."""

    data = validate_contract(frame)
    target_counts = data[TARGET].value_counts().sort_index().to_dict()
    numeric_distributions: dict[str, dict[str, int | float]] = {}
    for name in NUMERIC_FEATURES:
        values = data[name]
        quartiles = values.quantile([0.25, 0.5, 0.75])
        numeric_distributions[name] = {
            "count": int(values.count()),
            "min": int(values.min()),
            "q1": float(quartiles.loc[0.25]),
            "median": float(quartiles.loc[0.5]),
            "q3": float(quartiles.loc[0.75]),
            "max": int(values.max()),
            "mean": float(values.mean()),
        }
    categorical_distributions = {
        name: data[name].value_counts().sort_index().to_dict()
        for name in CATEGORICAL_FEATURES
    }
    return DataInspection(
        rows=len(data),
        source_columns=tuple(frame.columns),
        contract_columns=tuple(data.columns),
        dtypes={name: str(frame[name].dtype) for name in frame.columns},
        missing_counts={name: int(frame[name].isna().sum()) for name in frame.columns},
        target_distribution={str(key): int(value) for key, value in target_counts.items()},
        numeric_distributions=numeric_distributions,
        categorical_distributions={
            name: {str(key): int(value) for key, value in counts.items()}
            for name, counts in categorical_distributions.items()
        },
    )


def build_preprocessor() -> ColumnTransformer:
    """Build preprocessing fitted only from the training partition."""

    return ColumnTransformer(
        transformers=[
            ("numeric", StandardScaler(), list(NUMERIC_FEATURES)),
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                list(CATEGORICAL_FEATURES),
            ),
        ],
        remainder="drop",
        verbose_feature_names_out=False,
    )


def prepare_data(
    frame: pd.DataFrame,
    test_size: float = TEST_SIZE,
    random_state: int = RANDOM_SEED,
) -> PreparedData:
    """Split first, then fit and apply preprocessing using training data only."""

    data = validate_contract(frame)
    x = data.loc[:, SELECTED_FEATURES]
    y = data[TARGET]
    x_train, x_evaluation, y_train, y_evaluation = train_test_split(
        x,
        y,
        test_size=test_size,
        random_state=random_state,
        stratify=y,
    )

    preprocessor = build_preprocessor()
    x_train_transformed = preprocessor.fit_transform(x_train)
    x_evaluation_transformed = preprocessor.transform(x_evaluation)
    return PreparedData(
        x_train=x_train,
        x_evaluation=x_evaluation,
        y_train=y_train,
        y_evaluation=y_evaluation,
        preprocessor=preprocessor,
        x_train_transformed=x_train_transformed,
        x_evaluation_transformed=x_evaluation_transformed,
    )


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Inspect and prepare CampaignIQ US-03 data without creating a model."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=default_input_path(),
        help="Permitted semicolon-delimited CSV; defaults to data/raw/bank-full.csv",
    )
    parser.add_argument(
        "--random-state",
        type=int,
        default=RANDOM_SEED,
        help="Repeatable stratified split seed",
    )
    args = parser.parse_args(argv)

    try:
        frame = load_dataset(args.input)
        profile = inspect_data(frame)
        prepare_data(frame, random_state=args.random_state)
    except (FileNotFoundError, DataContractError) as exc:
        parser.error(str(exc))
    print(json.dumps(asdict(profile), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
