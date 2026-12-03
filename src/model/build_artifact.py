"""Build the trusted, versioned CampaignIQ inference pipeline offline."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Sequence

import joblib
import pandas as pd
from sklearn.pipeline import Pipeline

from model.data_preparation import (
    CATEGORICAL_FEATURES,
    CATEGORICAL_VALUES,
    NUMERIC_BOUNDS,
    NUMERIC_FEATURES,
    SELECTED_FEATURES,
    TARGET,
    build_preprocessor,
    default_input_path,
    load_dataset,
    validate_contract,
)
from model.train_evaluate import DECISION_THRESHOLD, LABEL_ORDER, POSITIVE_LABEL
from sklearn.linear_model import LogisticRegression


MODEL_VERSION = "1.0.0"
ARTIFACT_PATH = Path(__file__).with_name("campaigniq_pipeline.joblib")
METADATA_PATH = Path(__file__).with_name("campaigniq_pipeline.metadata.json")
CLASSIFIER_PARAMETERS = {
    "class_weight": "balanced",
    "max_iter": 1_000,
    "random_state": 42,
    "solver": "lbfgs",
}
DATASET_CITATION = (
    "Moro, S., Rita, P., & Cortez, P. (2014). Bank Marketing [Dataset]. "
    "UCI Machine Learning Repository. https://doi.org/10.24432/C5K306"
)


def _package_version(package: str) -> str:
    try:
        return version(package)
    except PackageNotFoundError:
        return "not-installed"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as artifact:
        for chunk in iter(lambda: artifact.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_pipeline(data: pd.DataFrame) -> Pipeline:
    """Fit the approved preprocessing and US-04 classifier on all validated rows."""

    validated = validate_contract(data)
    features = validated.loc[:, list(SELECTED_FEATURES)]
    target = validated[TARGET]
    pipeline = Pipeline(
        steps=[
            ("preprocessor", build_preprocessor()),
            (
                "classifier",
                LogisticRegression(**CLASSIFIER_PARAMETERS),
            ),
        ]
    )
    pipeline.fit(features, target)
    return pipeline


def _feature_metadata() -> dict[str, dict[str, object]]:
    metadata: dict[str, dict[str, object]] = {}
    for name in SELECTED_FEATURES:
        if name in NUMERIC_FEATURES:
            low, high = NUMERIC_BOUNDS[name]
            metadata[name] = {
                "type": "integer",
                "provisional_bounds_inclusive": [low, high],
            }
        else:
            metadata[name] = {
                "type": "categorical",
                "categories": sorted(CATEGORICAL_VALUES[name]),
            }
    return metadata


def _make_metadata(
    pipeline: Pipeline,
    artifact_path: Path,
    dataset_path: Path,
    rows: int,
    class_distribution: dict[str, int],
) -> dict[str, object]:
    return {
        "model_version": MODEL_VERSION,
        "artifact": artifact_path.name,
        "artifact_sha256": _sha256(artifact_path),
        "training_source": {
            "dataset": "UCI Bank Marketing, Dataset 222, bank-full.csv",
            "input_file_name": dataset_path.name,
            "default_local_path": "data/raw/bank-full.csv",
            "official_page": "https://archive.ics.uci.edu/dataset/222/bank+marketing",
            "doi": "https://doi.org/10.24432/C5K306",
            "license": "CC BY 4.0",
            "citation": DATASET_CITATION,
            "rows_used": rows,
            "class_distribution": class_distribution,
            "records_serialized": False,
        },
        "feature_order": list(SELECTED_FEATURES),
        "features": _feature_metadata(),
        "target": {
            "column": TARGET,
            "labels": list(LABEL_ORDER),
            "positive_label": POSITIVE_LABEL,
        },
        "classifier": {
            "estimator": "sklearn.linear_model.LogisticRegression",
            "parameters": CLASSIFIER_PARAMETERS,
            "decision_threshold": DECISION_THRESHOLD,
            "decision_rule": "predict yes when P(yes) >= 0.50; otherwise no",
        },
        "probability_note": (
            "predict_proba outputs are model probability estimates; calibration "
            "has not been tested and they are not established as calibrated."
        ),
        "runtime": {
            "python": platform.python_version(),
            "joblib": _package_version("joblib"),
            "numpy": _package_version("numpy"),
            "pandas": _package_version("pandas"),
            "scikit_learn": _package_version("scikit-learn"),
            "scipy": _package_version("scipy"),
        },
        "pipeline_steps": list(pipeline.named_steps),
    }


def build_artifact(
    input_path: str | Path = default_input_path(),
    artifact_path: str | Path = ARTIFACT_PATH,
    metadata_path: str | Path = METADATA_PATH,
) -> dict[str, object]:
    """Validate all source rows, fit the final pipeline, and write its sidecar."""

    source = Path(input_path)
    output = Path(artifact_path)
    sidecar = Path(metadata_path)
    data = validate_contract(load_dataset(source))
    pipeline = build_pipeline(data)

    output.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, output, compress=3)
    metadata = _make_metadata(
        pipeline,
        output,
        source,
        len(data),
        {
            str(label): int(count)
            for label, count in data[TARGET].value_counts().sort_index().items()
        },
    )
    sidecar.parent.mkdir(parents=True, exist_ok=True)
    sidecar.write_text(
        json.dumps(metadata, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return metadata


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Build the CampaignIQ US-05 trusted inference artifact offline; "
            "no customer rows are written to the artifact."
        )
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=default_input_path(),
        help="Permitted semicolon-delimited CSV; defaults to data/raw/bank-full.csv",
    )
    parser.add_argument("--output", type=Path, default=ARTIFACT_PATH)
    parser.add_argument("--metadata", type=Path, default=METADATA_PATH)
    args = parser.parse_args(argv)
    metadata = build_artifact(args.input, args.output, args.metadata)
    print(
        json.dumps(
            {
                "artifact": str(args.output),
                "artifact_sha256": metadata["artifact_sha256"],
                "metadata": str(args.metadata),
                "rows_used": metadata["training_source"]["rows_used"],  # type: ignore[index]
                "model_version": metadata["model_version"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
