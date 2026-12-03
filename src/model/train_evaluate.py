"""Repeatable US-04 training and held-out evaluation; no artifact is written."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Sequence

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support

from model.data_preparation import (
    RANDOM_SEED,
    PreparedData,
    default_input_path,
    load_dataset,
    prepare_data,
)


LABEL_ORDER: tuple[str, str] = ("no", "yes")
POSITIVE_LABEL = "yes"
DECISION_THRESHOLD = 0.5


@dataclass(frozen=True)
class EvaluationReport:
    """Aggregate training/evaluation results; deliberately contains no row data."""

    model: str
    class_weight: str
    positive_label: str
    decision_rule: str
    decision_threshold: float
    label_order: tuple[str, str]
    train_rows: int
    evaluation_rows: int
    train_class_distribution: dict[str, int]
    evaluation_class_distribution: dict[str, int]
    accuracy: float
    confusion_matrix: tuple[tuple[int, int], tuple[int, int]]
    precision_yes: float
    recall_yes: float
    f1_yes: float
    converged_iterations: int


def train_baseline(prepared: PreparedData) -> LogisticRegression:
    """Fit class-weighted logistic regression on training data only."""

    classifier = LogisticRegression(
        class_weight="balanced",
        max_iter=1_000,
        random_state=RANDOM_SEED,
        solver="lbfgs",
    )
    classifier.fit(prepared.x_train_transformed, prepared.y_train)
    return classifier


def _positive_predictions(
    classifier: LogisticRegression,
    features: np.ndarray,
    threshold: float,
) -> np.ndarray:
    """Apply an explicit positive-class probability threshold."""

    if not 0.0 <= threshold <= 1.0:
        raise ValueError("Decision threshold must be between 0 and 1 inclusive")
    positive_indices = np.flatnonzero(classifier.classes_ == POSITIVE_LABEL)
    if len(positive_indices) != 1:
        raise ValueError("Classifier must be fitted with both 'no' and 'yes' labels")

    positive_probabilities = classifier.predict_proba(features)[:, positive_indices[0]]
    return np.where(positive_probabilities >= threshold, POSITIVE_LABEL, "no")


def evaluate_classifier(
    classifier: LogisticRegression,
    prepared: PreparedData,
    threshold: float = DECISION_THRESHOLD,
) -> EvaluationReport:
    """Evaluate once on the held-out partition and return aggregate metrics only."""

    predictions = _positive_predictions(
        classifier, prepared.x_evaluation_transformed, threshold
    )
    matrix = confusion_matrix(
        prepared.y_evaluation,
        predictions,
        labels=list(LABEL_ORDER),
    )
    precision, recall, f1, _ = precision_recall_fscore_support(
        prepared.y_evaluation,
        predictions,
        labels=[POSITIVE_LABEL],
        average=None,
        zero_division=0,
    )
    return EvaluationReport(
        model="LogisticRegression",
        class_weight="balanced",
        positive_label=POSITIVE_LABEL,
        decision_rule=f"predict 'yes' when P(yes) >= {threshold:g}; otherwise 'no'",
        decision_threshold=threshold,
        label_order=LABEL_ORDER,
        train_rows=len(prepared.y_train),
        evaluation_rows=len(prepared.y_evaluation),
        train_class_distribution={
            label: int(count)
            for label, count in prepared.y_train.value_counts().sort_index().items()
        },
        evaluation_class_distribution={
            label: int(count)
            for label, count in prepared.y_evaluation.value_counts().sort_index().items()
        },
        accuracy=float(accuracy_score(prepared.y_evaluation, predictions)),
        confusion_matrix=(
            (int(matrix[0, 0]), int(matrix[0, 1])),
            (int(matrix[1, 0]), int(matrix[1, 1])),
        ),
        precision_yes=float(precision[0]),
        recall_yes=float(recall[0]),
        f1_yes=float(f1[0]),
        converged_iterations=int(classifier.n_iter_[0]),
    )


def run_training_evaluation(frame: pd.DataFrame) -> EvaluationReport:
    """Reuse US-03's single stratified split and training-fitted preprocessor."""

    prepared = prepare_data(frame)
    classifier = train_baseline(prepared)
    return evaluate_classifier(classifier, prepared)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Train and evaluate the CampaignIQ US-04 baseline without saving an artifact."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=default_input_path(),
        help="Permitted semicolon-delimited CSV; defaults to data/raw/bank-full.csv",
    )
    args = parser.parse_args(argv)
    try:
        frame = load_dataset(args.input)
        report = run_training_evaluation(frame)
    except (FileNotFoundError, ValueError) as exc:
        parser.error(str(exc))

    print(json.dumps(asdict(report), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
