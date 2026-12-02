# CampaignIQ Copilot Instructions

## Project context

CampaignIQ is planned as a public portfolio application that predicts whether a bank-marketing contact will subscribe to a term deposit. The intended stack is React, TypeScript, Vite, FastAPI, Pydantic, scikit-learn, Docker, GitHub Actions, and a Hugging Face Docker Space.

The current repository may contain planning documents without an implemented application. Treat the architecture and stack documents as the approved direction, not evidence that code, workflows, model artifacts, or deployment already exist. Inspect the repository before making implementation assumptions.

## Source of truth

- Follow the requirements in [`docs/Software-Requirements-Specification.md`](../docs/Software-Requirements-Specification.md).
- Follow architecture decisions in [`docs/Architecture-Design.md`](../docs/Architecture-Design.md).
- Follow technology decisions in [`docs/Tools-and-Technology-Stack.md`](../docs/Tools-and-Technology-Stack.md).
- Implement user stories and their dependencies from [`docs/User-Stories.md`](../docs/User-Stories.md). Do not begin a story while a required dependency is incomplete.
- Use [`docs/Development-Plan.md`](../docs/Development-Plan.md) for phase context.
- When documents conflict, surface the conflict and prefer the more specific accepted requirement; do not silently invent a new product decision.

## Engineering practices

- Make small, focused changes that satisfy the requested story or task.
- Read relevant code, tests, and documentation before editing; follow existing repository conventions.
- Keep types and API contracts explicit. Keep frontend fields, Pydantic schemas, and model feature names consistent.
- Keep model preprocessing and prediction in the same fitted pipeline where practical. Do not fit transformations on evaluation data or retrain during API startup.
- Validate all inputs on the backend, even when the frontend also validates them. Return actionable errors; do not hide failures behind silent defaults or broad exception handling.
- Add or update focused tests for changed behavior and run the narrowest relevant test, build, or type-check command. Report commands that were not available or could not be run.
- Update directly affected documentation. Do not claim a feature, test, workflow, or deployment exists unless verified in the repository or by an actual run.
- Use synthetic or non-identifying examples. Do not add real customer records, credentials, or personally identifying information.
- Treat joblib model artifacts as trusted executable input: only load artifacts produced by the project or another verified trusted source.
- Do not commit secrets. Deployment credentials such as `HF_TOKEN` belong in GitHub Actions secrets and must never be embedded in frontend assets, Docker image layers, logs, or pull-request workflows.
- Do not deploy, provision external services, or make other external changes unless explicitly requested and the necessary authorization is available.

## Collaboration

- Use specialist agents only for work within their defined scope; keep each task bounded and provide the relevant user story and acceptance criteria.
- Do not split a single continuous implementation across agents without a clear handoff.
- The quality reviewer is read-only: report findings and evidence, do not edit files.
- Summarize changed files, verification results, known limitations, and any unmet acceptance criteria.
