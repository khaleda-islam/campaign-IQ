# CampaignIQ

**An end-to-end machine-learning and AI application for estimating bank term-deposit campaign responses.**

CampaignIQ brings together a React web interface, a validated FastAPI endpoint, and a trained scikit-learn pipeline. Try the live demo or explore the source code:

| Live demo | Source code |
|---|---|
| [campaigniq-68pw.onrender.com](https://campaigniq-68pw.onrender.com/) | [khaleda-islam/campaign-IQ](https://github.com/khaleda-islam/campaign-IQ) |

> **Demo notice:** The Render free service may take about a minute to wake after inactivity. Use synthetic or non-identifying values only. CampaignIQ is a portfolio demonstration; its estimates are not financial advice, guaranteed outcomes, or suitable for automated decisions.

---

## Application Screenshots

### CampaignIQ home page

![CampaignIQ home page](docs/screenshots/CampainIQ-HomePage.png)

### Prediction form and result

<p align="center">
  <img src="docs/screenshots/CampainIQ-Prediction-Form.png" alt="CampaignIQ prediction form with synthetic example values" width="48%">
  <img src="docs/screenshots/CampainIQ-Prediction-Result.png" alt="CampaignIQ prediction result with estimate and probability" width="48%">
</p>

---

## Architecture

The production Docker image serves the React application and FastAPI API from one Render Web Service. The API validates each request and uses the trusted, saved model pipeline; preprocessing and model training happen offline.

![CampaignIQ runtime and delivery architecture](docs/campaigniq-architecture.svg)

### Main components

| Component | Technology | Responsibility |
|---|---|---|
| Web interface | React, TypeScript, Vite | Collect the 12 supported attributes, validate form input, and display results |
| API | FastAPI, Pydantic | Validate requests and return predictions or actionable errors |
| Model pipeline | scikit-learn | Apply fitted preprocessing and logistic-regression classification |
| Model artifact | joblib | Store the trained pipeline; the API verifies its integrity and feature order at startup |
| Production packaging | Docker | Package the API, frontend build, runtime dependencies, and model artifact |
| CI and hosting | GitHub Actions, Render | Run project checks and host the public application |

---

## Features

- **Interactive prediction form** with validation for 12 supported bank-marketing attributes.
- **Backend validation** with field constraints and clear HTTP 422 responses for invalid inputs.
- **Saved inference pipeline** so the fitted preprocessing used by the classifier is applied consistently at prediction time.
- **Prediction response** with a `yes` or `no` estimate and the model's `P(yes)` output.
- **Responsive application errors** for loading, validation, network, and server-failure states.
- **Single-origin deployment** serving the React frontend and API from one Docker Web Service.
- **Automated verification** for model, API, frontend, and container behavior.

## Technology Stack

| Area | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| Backend and API | Python, FastAPI, Pydantic, Uvicorn |
| Machine learning and data | scikit-learn, pandas, NumPy, joblib |
| Testing | pytest, Vitest, React Testing Library |
| Packaging and deployment | Docker, GitHub Actions, Render |
| Dependency management | npm, uv |

---

## Engineering Approach

I developed CampaignIQ with an AI-assisted workflow using GitHub Copilot, including multiple models, project-specific instructions, reusable skills, and specialist agents. I used Copilot to support focused work across the machine-learning, frontend, API, and deployment areas, while reviewing the implementation and verifying behavior with tests and builds.

The repository captures this workflow in:

- **Project guidance** in [Copilot instructions](.github/copilot-instructions.md), plus focused [Python](.github/instructions/python.instructions.md) and [frontend](.github/instructions/frontend.instructions.md) conventions.
- **Reusable skills** for [model training and evaluation](.github/skills/train-evaluate-model/SKILL.md), [prediction-form development](.github/skills/build-prediction-form/SKILL.md), [API implementation](.github/skills/implement-prediction-api/SKILL.md), [Docker build and testing](.github/skills/build-and-test-docker-app/SKILL.md), and [Render deployment](.github/skills/render-deployment/SKILL.md).
- **Specialist agents** with bounded responsibilities for [ML](.github/agents/campaigniq-ml-engineer.agent.md), [frontend](.github/agents/campaigniq-frontend-engineer.agent.md), [API](.github/agents/campaigniq-api-engineer.agent.md), [platform](.github/agents/campaigniq-platform-engineer.agent.md), and [quality review](.github/agents/campaigniq-quality-reviewer.agent.md).
- **Automated verification** through the [GitHub Actions workflow](.github/workflows/ci-cd.yml), which runs backend and model tests, frontend checks and tests, and a Docker image build.

This collaboration helped me practice end-to-end software and ML engineering: defining contracts, keeping preprocessing consistent between training and inference, building accessible UI and validated APIs, packaging the application, and documenting model limitations. Copilot supported development; the deployed prediction itself uses the project's saved scikit-learn pipeline, not a generative AI service.

---

## Model and Evaluation

CampaignIQ uses a class-weighted logistic-regression baseline trained on the UCI Bank Marketing dataset. The evaluation uses one stratified 80/20 split with seed 42. Preprocessing is fitted on the training partition only, then saved with the classifier as a single inference pipeline.

Held-out results for the `yes` class:

| Metric | Result |
|---|---:|
| Accuracy | 0.6865 |
| Precision | 0.2189 |
| Recall | 0.6541 |
| F1-score | 0.3280 |

These metrics describe a baseline trade-off, not production readiness. In particular, the accuracy is lower than the 88.3% an always-`no` prediction would achieve on this imbalanced test set. The model identifies more `yes` cases than that trivial baseline, but many of its `yes` predictions are false positives.

The returned probability is the model's `P(yes)` output; calibration has not been established. The dataset describes historical Portuguese bank phone campaigns from 2008–2010, and no prospective validation, fairness assessment, cross-validation, or real-world outcome validation has been completed. See [Model Evaluation](docs/Model-Evaluation-US-04.md) for methodology and limitations.

**Dataset attribution:** Moro, S., Rita, P., & Cortez, P. (2014). *Bank Marketing* [Dataset]. UCI Machine Learning Repository. [https://doi.org/10.24432/C5K306](https://doi.org/10.24432/C5K306). Licensed CC BY 4.0.

---

## Run Locally

### Prerequisites

- Node.js 24.x and npm
- Python 3.12–3.14
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- Docker Desktop, if you want to run the container

### Install dependencies

From the repository root:

```powershell
npm ci
uv sync --locked --group dev
```

### Start the backend

In one PowerShell terminal:

```powershell
$env:PYTHONPATH = (Resolve-Path .\src).Path
uv run --locked uvicorn app.main:app --app-dir src/backend --reload
```

The API is available at `http://127.0.0.1:8000`. Its interactive documentation is at `http://127.0.0.1:8000/docs`.

### Start the frontend

In a second terminal at the repository root:

```powershell
npm run dev
```

Open `http://localhost:5173`. During development, Vite proxies `/api` requests to the backend on port `8000`.

---

## API

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Reports API service readiness; it does not check model availability |
| `POST` | `/api/predict` | Validates the supplied attributes and returns a prediction |

Example request using synthetic values:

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

Example response shape:

```json
{
  "prediction": "yes",
  "probability": 0.5434
}
```

The probability above is illustrative. For no prior contact, use `pdays: -1`, `previous: 0`, and `poutcome: "unknown"` together. The API rejects extra fields and invalid combinations.

---

## Docker

Build and run the production image from the repository root:

```powershell
docker build -t campaigniq:local .
docker run --rm -p 7860:7860 campaigniq:local
```

Open `http://localhost:7860`. Check API readiness at `http://localhost:7860/api/health`.

Run the container smoke test with Docker Desktop running:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\smoke-docker.ps1 -Port 7860
```

The script checks the frontend, health endpoint, a valid synthetic prediction, and rejection of an invalid request.

---

## Tests and Build

Run the backend and model tests:

```powershell
uv run --locked pytest
```

Run frontend tests and the production build:

```powershell
npm test
npm run build
```

The build command also runs the TypeScript type-check. GitHub Actions runs the project checks and Docker build on pull requests and pushes to `main`. Render is configured to deploy from `main` after CI checks pass.

---

## Project Structure

```text
campaign-IQ/
├── data/
│   └── raw/                         # Source dataset used for model development
├── docs/
│   ├── screenshots/                 # Application screenshots
│   ├── Architecture-Design.md       # Architecture decisions and diagrams
│   ├── Model-Evaluation-US-04.md    # Evaluation results and limitations
│   ├── Quick-Start-User-Guide.md    # Detailed local usage guide
│   ├── Render-Deployment.md         # Render setup and deployment notes
│   └── campaigniq-architecture.svg  # Runtime and delivery architecture image
├── scripts/
│   └── smoke-docker.ps1             # Container smoke test
├── src/
│   ├── backend/app/                 # FastAPI application and schemas
│   ├── frontend/                    # React and TypeScript application
│   ├── model/                       # Data preparation, training, and artifact
│   └── tests/                       # Backend, frontend, and model tests
├── Dockerfile
├── package.json
└── pyproject.toml
```

## Further Documentation

- [Quick Start User Guide](docs/Quick-Start-User-Guide.md)
- [Architecture Design](docs/Architecture-Design.md)
- [Dataset and Feature Contract](docs/Dataset-and-Feature-Contract.md)
- [Model Evaluation](docs/Model-Evaluation-US-04.md)
- [Render Deployment](docs/Render-Deployment.md)
- [User Stories](docs/User-Stories.md)
