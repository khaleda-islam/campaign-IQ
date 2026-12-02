---
name: train-evaluate-model
description: Use when preparing CampaignIQ bank-marketing data, training or comparing a scikit-learn classifier, evaluating metrics, or producing a trusted inference pipeline artifact.
---

# Train and Evaluate the CampaignIQ Model

Follow this workflow for offline model development. Check the user-story dependencies and acceptance criteria before implementation.

## Workflow

1. Inspect the documented dataset source, license, target, feature contract, and current repository structure. Do not assume a dataset or notebook exists.
2. Profile schema, target distribution, missing values, invalid values, categorical levels, and potential target/data leakage.
3. Document feature inclusion/exclusion and the handling strategy for missing and categorical/numeric values.
4. Split training and evaluation data before fitting preprocessors. Use stratification where appropriate for the target distribution.
5. Use a scikit-learn `Pipeline` and `ColumnTransformer` where suitable so preprocessing and the estimator are fitted together and reused at inference.
6. Train a baseline appropriate to binary tabular classification. Compare alternatives only when useful; select using project goals and suitable metrics, not accuracy alone.
7. Report confusion matrix, accuracy, precision, recall, and F1-score as appropriate. Explain class imbalance, threshold choices, evaluation limitations, and whether probabilities are calibrated.
8. Save only the fitted pipeline/artifacts needed for inference. Record feature schema, model version, and compatible dependency versions.
9. In a clean declared runtime, load the trusted artifact and run synthetic known examples. Add focused repeatability or artifact-loading tests where appropriate.
10. Update model documentation and report commands, metrics, artifact path, limitations, and any unmet criteria.

## Guardrails

- Never fit preprocessing on held-out evaluation data.
- Never fabricate data, metrics, or results.
- Do not use or publish personally identifiable or real banking customer records.
- Check redistribution and attribution requirements before committing dataset-derived files.
- Treat joblib/pickle artifacts as executable; load only artifacts created by the project or another verified trusted source.
- Do not train during API startup or per prediction request.
