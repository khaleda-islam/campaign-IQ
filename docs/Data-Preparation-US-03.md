# CampaignIQ US-03 — Data Preparation

**Status:** Implemented  
**Dataset contract:** US-02 approved

## Source and repeatability

The workflow is implemented in `src/model/data_preparation.py`. It uses:

- `data/raw/bank-full.csv` by default;
- an explicit semicolon-delimited CSV override through `--input`;
- UCI Bank Marketing source Dataset 222:
  https://archive.ics.uci.edu/dataset/222/bank+marketing
- stable seed `42` and a 20% held-out evaluation partition.

Run:

```powershell
uv run python -m model.data_preparation
```

Override:

```powershell
uv run python -m model.data_preparation --input path/to/permitted.csv
```

The command prints aggregate counts and ranges only. It does not print, save, or
serialize real customer rows. It does not train a classifier or save an artifact.

## Approved schema

Only these US-02 features are loaded for preparation:
`age`, `job`, `marital`, `education`, `default`, `balance`, `housing`, `loan`,
`contact`, `pdays`, `previous`, `poutcome`, plus target `y`.

The workflow does not use or validate `duration`, `campaign`, `day`, or `month`
as selected features. Economic indicators are unavailable in the selected CSV
and are not used.

## Observed inspection

From `data/raw/bank-full.csv`:

- shape: 45,211 rows, 17 source columns;
- approved-schema: 12 selected features plus target `y`;
- null count: 0 in all 17 source columns;
- source target: `no` 39,922 (88.30%), `yes` 5,289 (11.70%);
- numeric features are reported with count, min, quartiles, median, max, and mean;
- `age`: integer, observed 18–95;
- `balance`: integer, observed -8,019–102,127;
- `pdays`: integer, observed -1–871, with 36,954 rows equal to `-1`;
- `previous`: integer, observed 0–275;
- categorical values are the exact US-02 allowed sets.

The class distribution is heavily imbalanced, so accuracy alone is not an
appropriate later model-selection metric. US-04 will handle model evaluation.

The `pdays=-1` value means no previous contact and is retained as a valid
numeric sentinel. The source has no `pdays=0`. The observed no-history rows also
have `previous=0` and `poutcome='unknown'`; `poutcome='unknown'` by itself does
not prove no prior contact because five source rows have a positive `pdays`.

## Missing and invalid values

The primary source has no null, NA, or blank values. Every source cell is
complete.

For selected features and target, missing values are **contract errors**:
future input or local-CSV missing values fail clearly rather than being silently
inferred or filled. This is a deliberately strict US-03 policy. The inspector
also reports null counts for every source column, including excluded columns.

Invalid values are also contract errors:

- numeric values must be integers and must remain within their provisional
  US-02 observed bounds;
- categorical values must match the exact approved labels;
- target `y` must contain both `yes` and `no` and no other labels;
- synthetic fixtures must follow the same rules.

The numeric ranges are provisional contract bounds derived from the source,
not universal domain claims.

No imputation is applied because the selected source has no missing values and
the explicit policy is to reject missing contract fields. Numeric features use
standard scaling. Categorical features use one-hot encoding with
`handle_unknown="ignore"` so a contract-valid category absent from a training
partition can still be transformed. Existing `unknown` labels remain explicit
categories; values outside the approved category sets fail validation before
preprocessing.

## Split and leakage prevention

`prepare_data` creates an 80/20 train/evaluation split before constructing or
fitting a transformer. It uses `random_state=42` and stratification on `y`.
The training partition alone fits standard scaling and one-hot categories. The
evaluation partition is transformed only with that fitted transformer.

No classifier is trained, no evaluation metric is computed, and no model
artifact is saved in US-03.

## Attribution

Moro, S., Rita, P., & Cortez, P. (2014). *Bank Marketing* [Dataset].
UCI Machine Learning Repository. DOI: 10.24432/C5K306.

The source is licensed CC BY 4.0. The repository does not publish real customer
records and uses aggregate profiling plus synthetic test fixtures.
