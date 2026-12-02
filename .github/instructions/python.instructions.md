---
applyTo: "**/*.py"
---

# Python Instructions

- Use the project's declared Python version, dependency manager, formatting, and testing conventions when present. Do not introduce new tooling without a need.
- Use clear type annotations and small, cohesive functions for API, data-preparation, and inference code.
- Validate external input with the project's Pydantic schemas or established validation helpers.
- Reuse the fitted preprocessing/model pipeline at inference time; never fit preprocessing on prediction input or retrain as part of a request.
- Raise or translate errors at the appropriate boundary. Do not swallow exceptions or return success-shaped fallbacks.
- Keep model loading explicit and fail clearly if an expected trusted artifact is missing or incompatible.
- Keep tests deterministic and use synthetic fixtures rather than real customer data.
- Run the narrowest relevant test and type/lint checks available after changes; state any checks that could not be run.
