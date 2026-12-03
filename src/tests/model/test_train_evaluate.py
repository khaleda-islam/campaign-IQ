from __future__ import annotations

import numpy as np
import pytest

from model.data_preparation import prepare_data
from model.train_evaluate import (
    DECISION_THRESHOLD,
    LABEL_ORDER,
    evaluate_classifier,
    run_training_evaluation,
    train_baseline,
)
from test_data_preparation import synthetic_frame


def test_training_evaluation_uses_aggregate_results_and_fixed_label_order() -> None:
    report = run_training_evaluation(synthetic_frame(100))

    assert report.label_order == LABEL_ORDER == ("no", "yes")
    assert report.positive_label == "yes"
    assert report.decision_threshold == DECISION_THRESHOLD == 0.5
    assert report.train_rows == 80
    assert report.evaluation_rows == 20
    assert sum(map(sum, report.confusion_matrix)) == report.evaluation_rows
    assert 0.0 <= report.accuracy <= 1.0
    assert 0.0 <= report.precision_yes <= 1.0
    assert 0.0 <= report.recall_yes <= 1.0
    assert 0.0 <= report.f1_yes <= 1.0
    assert not hasattr(report, "predictions")
    assert not hasattr(report, "customer_rows")


def test_classifier_fits_only_training_partition_and_is_repeatable() -> None:
    prepared = prepare_data(synthetic_frame(100))
    first = train_baseline(prepared)
    second = train_baseline(prepared)

    np.testing.assert_allclose(first.coef_, second.coef_)
    np.testing.assert_allclose(first.intercept_, second.intercept_)
    assert first.class_weight == "balanced"
    assert prepared.x_evaluation_transformed.shape[0] == len(prepared.y_evaluation)


def test_evaluation_metrics_are_computed_from_held_out_labels() -> None:
    prepared = prepare_data(synthetic_frame(100))
    classifier = train_baseline(prepared)

    report = evaluate_classifier(classifier, prepared)

    assert report.evaluation_class_distribution == {
        label: int(count)
        for label, count in prepared.y_evaluation.value_counts().sort_index().items()
    }
    assert report.confusion_matrix[0][0] + report.confusion_matrix[0][1] == int(
        (prepared.y_evaluation == "no").sum()
    )
    assert report.confusion_matrix[1][0] + report.confusion_matrix[1][1] == int(
        (prepared.y_evaluation == "yes").sum()
    )


@pytest.mark.parametrize("threshold", [-0.01, 1.01])
def test_invalid_decision_threshold_is_rejected(threshold: float) -> None:
    prepared = prepare_data(synthetic_frame(100))
    classifier = train_baseline(prepared)

    with pytest.raises(ValueError, match="between 0 and 1"):
        evaluate_classifier(classifier, prepared, threshold=threshold)
