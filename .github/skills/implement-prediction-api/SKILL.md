---
name: implement-prediction-api
description: Use when implementing or changing CampaignIQ FastAPI routes, Pydantic request/response contracts, health checks, model inference, validation, or backend tests.
---

# Implement the CampaignIQ Prediction API

## Workflow

1. Read the SRS, architecture, technology stack, relevant user story, and dependencies. Inspect actual code and test conventions first.
2. Confirm feature names, types, allowed values, target labels, and probability meaning against the model and approved feature contract.
3. Define explicit Pydantic schemas. Validate types and constraints before inference.
4. Implement or update `GET /api/health` and `POST /api/predict` using established routing patterns.
5. Load the trusted fitted preprocessing/classifier pipeline once using the repository's lifecycle convention. Do not independently transform features or retrain the model in the request path.
6. Return documented JSON and appropriate HTTP status codes. Keep internal exception details out of user responses; surface server errors using repository-standard logging.
7. Add tests for a valid synthetic request, missing/invalid data, health behavior, and relevant artifact or inference errors.
8. Run the narrowest relevant backend tests and checks. Update API documentation and report results.

## Guardrails

- Do not silently drop fields, coerce unknown categories into arbitrary defaults, or return placeholder predictions.
- Do not catch broad exceptions without logging and proper error propagation.
- Do not log complete user payloads or include real customer examples in fixtures.
- Coordinate feature-contract changes with the frontend and ML work.
