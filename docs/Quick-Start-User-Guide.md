# CampaignIQ Quick Start User Guide

**Audience:** Project evaluators and developers  
**Scope:** Local installation and use

CampaignIQ is a full-stack prediction application. It accepts twelve
synthetic or non-identifying campaign attributes, sends them to a FastAPI
endpoint, and displays a binary model estimate.

## Live demo

Open [CampaignIQ on Render](https://campaigniq-68pw.onrender.com/). The Render
Free service can spin down after inactivity; its first request afterward may
take about a minute while the service wakes. If it does not respond, wait and
retry. Only use synthetic or non-identifying values.

## 1. Prerequisites

Install:

- [Node.js 24.x](https://nodejs.org/en/download)
- [Python 3.12–3.14](https://www.python.org/downloads/)
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- [Docker Desktop](https://docs.docker.com/desktop/) if using the containerized setup
- PowerShell or another terminal

Node.js dependencies are locked in `package-lock.json`. Python dependencies
are declared in `pyproject.toml` and locked in `uv.lock`.

## 2. Libraries and tools

| Area | Technology | Documentation |
|---|---|---|
| Frontend | React | https://react.dev/ |
| Frontend language/build | TypeScript and Vite | https://www.typescriptlang.org/docs/ https://vite.dev/guide/ |
| Backend | FastAPI | https://fastapi.tiangolo.com/ |
| API validation | Pydantic | https://docs.pydantic.dev/latest/ |
| Machine learning | scikit-learn | https://scikit-learn.org/stable/documentation.html |
| Data handling | Pandas and NumPy | https://pandas.pydata.org/docs/ https://numpy.org/doc/ |
| Model artifact | joblib | https://joblib.readthedocs.io/en/latest/ |
| API development server | Uvicorn | https://www.uvicorn.org/ |
| Python dependency management | uv | https://docs.astral.sh/uv/ |
| Frontend testing | Vitest and React Testing Library | https://vitest.dev/guide/ https://testing-library.com/docs/react-testing-library/intro/ |
| Backend testing | pytest | https://docs.pytest.org/en/stable/ |
| Containerization | Docker | https://docs.docker.com/get-started/ |
| CI/CD | GitHub Actions | https://docs.github.com/en/actions |

## 3. Local application setup

Open a PowerShell terminal at the repository root.

### Install dependencies

```powershell
npm ci
uv sync --locked --group dev
```

### Run as two development servers

Start the backend in one terminal:

```powershell
$env:PYTHONPATH = (Resolve-Path .\src).Path
uv run --locked uvicorn app.main:app --app-dir src/backend --reload
```

Start the frontend in a second terminal:

```powershell
npm run dev
```

Open <http://localhost:5173>. The Vite development server forwards `/api`
requests to FastAPI on port `8000`.

Check the backend directly:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/health
```

### Run with Docker

Build the production image:

```powershell
docker build -t campaigniq:local .
```

Run it:

```powershell
docker run --rm -p 7860:7860 --name campaigniq-local campaigniq:local
```

Open <http://localhost:7860>. The container serves the React application and
FastAPI routes from the same origin.

Stop the container with:

```powershell
docker rm -f campaigniq-local
```

### Repeatable Docker smoke test

With Docker Desktop running:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\smoke-docker.ps1 `
  -Image campaigniq:local `
  -Port 7860
```

The script verifies:

1. The frontend root returns HTTP 200.
2. `/api/health` reports the API as ready.
3. A synthetic valid payload returns a prediction.
4. An invalid age returns HTTP 422.

If port `7860` is already occupied, pass another host port:

```powershell
... -Port 17860
```

## 4. Submit a synthetic prediction

Open the prediction page and enter a synthetic or non-identifying example.
For example:

| Field | Example |
|---|---|
| Age | 42 |
| Job | admin. |
| Marital status | married |
| Education | secondary |
| Credit default | no |
| Account balance | 1200 |
| Housing loan | no |
| Personal loan | no |
| Planned contact | cellular |
| Days since previous contact | -1 |
| Number previous contacts | 0 |
| Previous campaign outcome | unknown |

Use `pdays=-1`, `previous=0`, and `poutcome=unknown` together to represent no
prior contact. Click **Get prediction**.

The API response uses these labels:

```json
{
  "prediction": "yes",
  "probability": 0.5434407461
}
```

`yes` means the model predicts subscription; `no` means it predicts no
subscription. The probability is `P(yes)` from the model. It is not a
calibrated probability and is not a guarantee or financial decision.

The interface distinguishes loading, successful, validation, network, and
server-error states. Invalid values are shown beside the relevant fields. Use
**Clear form** or submit a new prediction after reviewing the result.

## 5. Direct API example

From PowerShell while the container is running:

```powershell
$payload = @{
  age = 42
  job = "admin."
  marital = "married"
  education = "secondary"
  default = "no"
  balance = 1200
  housing = "no"
  loan = "no"
  contact = "cellular"
  pdays = -1
  previous = 0
  poutcome = "unknown"
}

$response = Invoke-RestMethod `
  -Uri "http://localhost:7860/api/predict" `
  -Method Post `
  -ContentType "application/json" `
  -Body ($payload | ConvertTo-Json -Compress)

$response
```

Interactive API documentation is available at
<http://localhost:7860/docs> in the Docker setup.

## 6. Verified tests

Run backend and model tests:

```powershell
uv run --locked pytest src/tests/backend src/tests/model
```

Run frontend tests and build:

```powershell
npm test -- --testTimeout=15000
npm run typecheck
npm run build
```

The following verification was completed locally:

- 46 backend/model tests passed.
- 9 frontend tests passed.
- The Docker image built successfully.
- The container root returned HTTP 200.
- `/api/health` returned the ready response.
- A valid synthetic prediction returned `yes` with `0.5434407460648496`.
- An invalid age of `17` returned HTTP 422.

## 7. Screenshots

The screenshots below show the locally tested application.

### Application overview

![CampaignIQ application overview](screenshots/CampainIQ-HomePage.png)

The overview introduces the decision-support purpose and links to the prediction
form. It also warns users to enter synthetic or non-identifying values.

### Prediction form

![CampaignIQ prediction form](screenshots/CampainIQ-Prediction-Form.png)

The form contains all twelve supported fields and required validation.
The screenshot shows a synthetic example that can be edited before submission.

### Prediction result

![CampaignIQ prediction result](screenshots/CampainIQ-Prediction-Result.png)

After clicking **Get prediction**, the result panel shows the predicted
outcome and estimated probability. It clearly identifies the result as an
uncalibrated model estimate rather than a guaranteed outcome or financial advice.

## 8. Model and data limitations

- The model uses a held-out random split of the UCI Bank Marketing data.
- Test metrics include accuracy `0.6865`, precision `0.2189`, recall `0.6541`,
  and F1-score `0.3280` for the `yes` class.
- The source data is historical and may not represent current campaign
  populations or practices.
- No calibration, cross-validation, fairness assessment, or real-world outcome
  validation was completed.
- Predictions must not be treated as financial advice or an automated decision.

## 9. Project documentation

- [Requirements](Software-Requirements-Specification.md)
- [Architecture](Architecture-Design.md)
- [Dataset and feature contract](Dataset-and-Feature-Contract.md)
- [Model evaluation](Model-Evaluation-US-04.md)
- [Five-minute video demo script](US-18-Video-Demo-Script.md)
- [Docker local testing](../README.md)
- [Render deployment](Render-Deployment.md)
