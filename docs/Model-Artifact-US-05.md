# CampaignIQ US-05 — Inference Pipeline Artifact

**Status:** Implemented  
**Model version:** 1.0.0  
**Prerequisite evaluation:** [US-04](Model-Evaluation-US-04.md)

## Reproducible build

The final inference artifact is `src/model/campaigniq_pipeline.joblib`; its
generated metadata sidecar is `src/model/campaigniq_pipeline.metadata.json`.
From the repository root, build it offline with the locked Python dependencies:

```powershell
$env:PYTHONPATH = "src"
uv run --locked python -m model.build_artifact
```

The builder accepts `--input`, `--output`, and `--metadata` overrides. The
default source is the permitted, local `data/raw/bank-full.csv`. This CSV is
git-ignored and is not included in the repository or serialized into the
artifact. The builder validates source data against US-02/US-03 and writes only
aggregate row/class counts to the metadata. It fails on invalid or incomplete
input rather than silently changing the contract.

The US-04 stratified held-out evaluation was recorded before this artifact was
trained. This version then refits the same approved preprocessing and
class-weighted `LogisticRegression` on all 45,211 validated rows for inference.
The evaluation partition was not used for tuning. The US-04 held-out results
remain the evaluation of that training workflow; they are not results measured
on this refitted artifact.

## Artifact contents and contract

The joblib file contains a single fitted scikit-learn `Pipeline` with steps
`preprocessor` and `classifier`. The `ColumnTransformer` applies `StandardScaler`
to the four numeric inputs and `OneHotEncoder(handle_unknown="ignore")` to the
eight categorical inputs; there is no imputation because the approved workflow
rejects missing input. The estimator exactly matches US-04:

- `LogisticRegression(class_weight="balanced", max_iter=1000,
  random_state=42, solver="lbfgs")`
- Target labels: `no` and `yes`; positive label: `yes`
- Predict `yes` when `P(yes) >= 0.50`; otherwise predict `no`
- Input feature order: `age`, `job`, `marital`, `education`, `default`,
  `balance`, `housing`, `loan`, `contact`, `pdays`, `previous`, `poutcome`

The sidecar records the exact feature order; integer types and provisional
inclusive ranges (`age` 18–95, `balance` -8,019–102,127, `pdays` -1 or 1–871,
`previous` 0–275); categorical types and allowed values; target labels; model
parameters/version; source attribution and CC BY 4.0 license; runtime versions;
and SHA-256 of the artifact. Bounds are the provisional US-02 observed bounds,
not universal domain limits.

Dataset attribution: Moro, S., Rita, P., & Cortez, P. (2014). *Bank Marketing*
[Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5K306.
The local source documentation also requests citation of Moro, S., Laureano, R.,
& Cortez, P. (2011), “Using Data Mining for Bank Direct Marketing: An
Application of the CRISP-DM Methodology,” ESM’2011, pp. 117–121.

## Synthetic inference check

In an isolated Python process using the project environment, this synthetic
input in exact approved order:

```text
age=42, job=admin., marital=married, education=secondary, default=no,
balance=1200, housing=no, loan=no, contact=cellular, pdays=-1,
previous=0, poutcome=unknown
```

produces class **`yes`** and `P(yes) = 0.5434407461` (approximately). This is a
model output for a synthetic example, not a held-out evaluation result.
`predict_proba` values are **not established as calibrated**; calibration was
not tested.

Only load this joblib file when it is the trusted artifact built by this
project. Joblib/pickle artifacts can execute code when loaded. Model creation
is an offline command; neither API startup nor prediction retrains the model.
This story does not add or modify API/startup code.

## Focused validation

The artifact tests use the checked-in trusted artifact and synthetic inputs, so
they do not require the ignored raw dataset:

```powershell
$env:PYTHONPATH = "src"
uv run --locked pytest src/tests/model/test_artifact.py
```

The tests verify artifact loading, pipeline steps, exact feature schema,
classifier labels/weight, decision threshold, probability behavior, and the
sidecar's artifact hash.
