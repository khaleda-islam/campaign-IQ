# CampaignIQ

CampaignIQ is a full-stack machine-learning application that predicts customer
responses to bank term-deposit campaigns through a web interface and Python API.

**Live demo:** [https://campaigniq-68pw.onrender.com/](https://campaigniq-68pw.onrender.com/)

The free Render service may sleep when idle; allow time for it to wake. Use
synthetic or non-identifying values only.

**Source repository:** [khaleda-islam/campaign-IQ](https://github.com/khaleda-islam/campaign-IQ)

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

### 1. Start the backend

```powershell
$env:PYTHONPATH = (Resolve-Path .\src).Path
uv run --locked uvicorn app.main:app --app-dir src/backend --reload
```

Keep this terminal running. The `PYTHONPATH` setting makes the model package in
`src/` importable by the backend.

If `uv` is not available but the project virtual environment already exists,
run the backend with:

```powershell
$env:PYTHONPATH = (Resolve-Path .\src).Path
& .\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir src/backend --reload
```

The API health check is at <http://127.0.0.1:8000/api/health>, and the
interactive OpenAPI documentation is at <http://127.0.0.1:8000/docs>. The
health check reports API service readiness only; it does not check model
availability.

### 2. Start the frontend

Open a second terminal at the repository root and run:

```powershell
npm run dev
```

Open <http://localhost:5173>. During development, Vite proxies requests under
`/api` to the FastAPI server at <http://127.0.0.1:8000>. The frontend uses
relative `/api` paths, so production requests remain same-origin without a
build-time API host setting.

Stop each development server with `Ctrl+C` in its terminal.

Build and type-check the frontend:

```powershell
npm run typecheck
npm run build
```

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

## Docker production image

The multi-stage Docker build creates the React production bundle, installs only
the locked Python runtime dependencies, and packages FastAPI and the verified
model artifact in a non-root runtime image. The server binds to `0.0.0.0` and
uses the `PORT` environment variable when provided (Render supplies it for web
services), with local default port `7860`.

Build and run the image from the repository root:

```powershell
docker build -t campaigniq:local .
docker run --rm -p 7860:7860 campaigniq:local
```

Open <http://localhost:7860>. In another terminal, check the API with:

```powershell
Invoke-RestMethod http://localhost:7860/api/health
```

For a repeatable container smoke test, run:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\smoke-docker.ps1 -Port 7860
```

The script verifies the frontend root, `/api/health`, a valid synthetic
prediction, and an invalid request that must return HTTP 422. It starts and
removes a temporary container. If port `7860` is already in use, stop the
existing container or pass another host port, for example `-Port 17860`.

To try a synthetic prediction, send the following JSON to
`http://localhost:7860/api/predict`:

```json
{
  "age": 42,
  "job": "admin.",
  "marital": "married",
  "education": "secondary",
  "default": "no",
  "balance": 1200,
  "housing": "no",
  "loan": "no",
  "contact": "cellular",
  "pdays": -1,
  "previous": 0,
  "poutcome": "unknown"
}
```

For PowerShell, submit it and then verify an invalid request returns HTTP 422:

```powershell
$payload = @{
  age = 42; job = "admin."; marital = "married"; education = "secondary"
  default = "no"; balance = 1200; housing = "no"; loan = "no"
  contact = "cellular"; pdays = -1; previous = 0; poutcome = "unknown"
}
Invoke-RestMethod http://localhost:7860/api/predict -Method Post `
  -ContentType "application/json" -Body ($payload | ConvertTo-Json -Compress)

$invalidPayload = $payload.Clone()
$invalidPayload.age = 17
try {
  Invoke-RestMethod http://localhost:7860/api/predict -Method Post `
    -ContentType "application/json" -Body ($invalidPayload | ConvertTo-Json -Compress)
} catch {
  [int]$_.Exception.Response.StatusCode
}
```

The invalid request should return `422`. The image includes no training dataset
or deployment token.

## Deploy to Render

The Docker image can run as one Render Web Service, keeping the React frontend
and FastAPI API on the same origin. See the [Render deployment guide](docs/Render-Deployment.md)
for service setup, CI-gated automatic deployment, local Render-port smoke tests,
and free-tier limitations.

## Continuous integration

GitHub Actions runs backend and model tests, frontend type-checking and tests,
the frontend production build, and the Docker image build for pull requests and
pushes to `main`. A failed test or build fails the workflow. Pull-request jobs
do not deploy or receive deployment credentials. The [Render Blueprint](render.yaml)
configures automatic deployment from `main` only after CI checks pass.

## Project documentation

See the [Quick Start User Guide](docs/Quick-Start-User-Guide.md) for local
installation, Docker usage, a prediction example, verification steps, and
application screenshots.

See the [Render deployment guide](docs/Render-Deployment.md) for account setup,
service verification, and free-tier limitations.

See [`docs/`](docs/) for the requirements, architecture, development plan, user
stories, and selected technology stack.
