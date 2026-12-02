---
name: build-prediction-form
description: Use when building CampaignIQ's React/TypeScript prediction form, API integration, accessible validation, prediction result display, loading states, or UI tests.
---

# Build the CampaignIQ Prediction Form

## Workflow

1. Inspect the existing frontend, design conventions, and test setup. Read the relevant story and verify its dependencies are complete.
2. Derive fields and allowed options from the approved model feature contract and backend schema; do not make up inputs.
3. Use explicit TypeScript request/response types and the same-origin `/api` endpoint in production.
4. Implement accessible labels, keyboard-operable controls, sensible input types, and clear required/range/type feedback.
5. Disable or guard duplicate submissions while a request is pending.
6. Handle validation responses, network failures, server errors, success results, and retry/reset flows distinctly. Never show a fabricated result after failure.
7. Present the predicted class and probability only as the API defines them. State that predictions are estimates, not guarantees or financial advice.
8. Add focused tests for form validation, submission payload, loading, result, and error states. Run frontend tests and production build when available.
9. Report files changed, checks run, and any mismatch in the API or feature contract.

## Guardrails

- Do not add model logic, preprocessing, API credentials, or hidden customer-data persistence to the browser.
- Do not use real or identifiable customer information in example inputs or test fixtures.
- Do not suppress failed API requests or conflate probability with calibrated confidence.
- Keep changes limited to the requested UI story.
