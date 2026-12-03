# CampaignIQ US-04 — Model Training and Evaluation

**Status:** Implemented  
**Dataset/feature contract:** [US-02](Dataset-and-Feature-Contract.md)  
**Preparation workflow:** [US-03](Data-Preparation-US-03.md)

## Repeatable workflow

Run the training and held-out evaluation from the repository root. In
PowerShell, with the project environment installed:

```powershell
$env:PYTHONPATH = "src"
uv run python -m model.train_evaluate
```

The command accepts `--input path/to/permitted.csv` for a permitted
semicolon-delimited dataset. It reports aggregate class counts and metrics as
JSON; it never prints or saves customer rows, individual predictions, or a
fitted model. The default source is `data/raw/bank-full.csv`.

The workflow calls `model.data_preparation.prepare_data` exactly once. That
existing US-03 routine validates only the approved 12 features and target,
creates the stratified 80/20 split with seed 42, then fits scaling and one-hot
encoding on the training partition only. It transforms the held-out partition
with that same fitted preprocessor. US-04 does not create another split, fit or
refit preprocessing, or use evaluation labels to tune the model or threshold.

## Model and decision rule

The classifier is scikit-learn `LogisticRegression` with `class_weight="balanced"`
and `max_iter=1000`. This is a repeatable, transparent binary-classification
baseline. Balanced class weights compensate during fitting for the source
target's strong `no` majority; they do not make the underlying data balanced.
No alternative model or threshold was selected using the held-out set.

The positive class is `yes`. The rule is to predict `yes` when the classifier's
`P(yes)` output is at least **0.50**, and `no` otherwise. This default threshold
is explicit and reproducible, not an operating point optimized on evaluation
data. The reported `P(yes)` values are model outputs and **are not claimed to be
calibrated probabilities**; calibration was not tested.

## Held-out evaluation results

Source: `data/raw/bank-full.csv`, UCI Bank Marketing Dataset 222. The single
stratified split contains 36,168 training rows (31,937 `no`; 4,231 `yes`) and
9,043 evaluation rows (7,985 `no`; 1,058 `yes`). No row-level examples or
predictions are included here.

Confusion matrix uses **rows = actual**, **columns = predicted**, with explicit
label order **`no`, `yes`**:

| Actual \ Predicted | no | yes |
|---|---:|---:|
| no | 5,516 | 2,469 |
| yes | 366 | 692 |

| Metric | Held-out result |
|---|---:|
| Accuracy | 0.6865 |
| Precision (`yes`) | 0.2189 |
| Recall (`yes`) | 0.6541 |
| F1 (`yes`) | 0.3280 |

The held-out set is 88.30% `no` and 11.70% `yes`. Accuracy alone obscures
minority-class performance: this weighted baseline identifies about 65.4% of
the `yes` cases, but only 21.9% of its `yes` predictions are correct, with
2,469 false positives. Its accuracy is below the 88.3% that a trivial
always-`no` rule would achieve on this set, while that trivial rule would miss
all `yes` cases. The result is a baseline trade-off, not evidence that the
classifier is ready for operational decisions.

## Limitations

- The UCI data describes one Portuguese bank's historical phone campaigns
  (May 2008–November 2010); it may not represent current campaigns, other
  populations, or deployment conditions.
- The source is date-ordered, but the specified evaluation uses a random
  stratified split. A future-time evaluation could differ; the random holdout
  does not establish prospective performance.
- The source schema does not provide a customer identifier. The split cannot
  guarantee independence among repeated contacts to the same person.
- Feature bounds and categorical values are the approved, observed US-02
  contract, not universal domain limits. Some inputs (including demographic
  and financial attributes) are sensitive; this evaluation is not a fairness
  assessment.
- This is one baseline and one held-out evaluation. No cross-validation,
  threshold selection, calibration, causal analysis, or real-world outcome
  validation was performed. Results are not a guarantee of campaign outcomes.

## Data attribution

The source is licensed CC BY 4.0. Attribute as:

Moro, S., Rita, P., & Cortez, P. (2014). *Bank Marketing* [Dataset]. UCI
Machine Learning Repository. https://doi.org/10.24432/C5K306

The local `data/raw/bank-names.txt` also requests citation of Moro, S.,
Laureano, R., & Cortez, P. (2011), “Using Data Mining for Bank Direct
Marketing: An Application of the CRISP-DM Methodology,” ESM’2011, pp. 117–121.
