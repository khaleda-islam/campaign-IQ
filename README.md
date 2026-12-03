# CampaignIQ

CampaignIQ is a full-stack machine-learning application that predicts customer
responses to bank term-deposit campaigns through a web interface and Python API.

## Project layout

```text
src/
├── backend/   # FastAPI application
├── frontend/  # React and TypeScript application
├── model/     # Model development code and artifacts
└── tests/     # Backend and frontend tests
docs/          # Project documentation
```

The root `README.md` is the GitHub project landing page; project design and
planning documents are kept in `docs/`.

## Local setup

Install Node.js 24.x with npm, Python 3.12–3.14, and
[uv](https://docs.astral.sh/uv/getting-started/installation/).

From the repository root, install the locked dependencies:

```powershell
npm ci
uv sync --locked --group dev
```

Start the frontend development server:

```powershell
npm run dev
```

The Vite server runs at <http://localhost:5173>. During development, requests
under `/api` are proxied to the local FastAPI server at
<http://127.0.0.1:8000>; start the backend in a second terminal using the
command below. The frontend uses relative `/api` paths, so production requests
remain same-origin without a build-time API host setting.

Build and type-check the frontend:

```powershell
npm run typecheck
npm run build
```

Start the FastAPI development server from the repository root:

```powershell
uv run --locked uvicorn app.main:app --app-dir src/backend --reload
```

The API health check is at <http://127.0.0.1:8000/api/health>, and the
interactive OpenAPI documentation is at <http://127.0.0.1:8000/docs>. The
health check reports API service readiness only; it does not check model
availability.

`POST /api/predict` accepts the approved US-02 feature fields and returns:

```json
{
  "prediction": "yes",
  "probability": 0.5434407461
}
```

`prediction` is either `no` or `yes`. `probability` is the model's estimated
`P(yes)`; it is not established as calibrated and is not a guarantee. Invalid
fields return HTTP 422 with field-level validation details. Inference failures
return HTTP 500 without exposing internal stack traces.

Run backend tests:

```powershell
uv run --locked pytest src/tests/backend
```

Expected result: pytest completes with all backend tests passing and exits with
status 0.

`package-lock.json` and `uv.lock` pin the resolved frontend and Python
dependencies. The Python environment is created in the ignored `.venv/` folder.

## Project documentation

See [`docs/`](docs/) for the requirements, architecture, development plan, user
stories, and selected technology stack.
