# CampaignIQ Architecture Design

**Version:** 1.0  
**Status:** Proposed  
**Related documents:** [Software Requirements Specification](Software-Requirements-Specification.md) · [Development Plan](Development-Plan.md) · [Tools and Technology Stack](Tools-and-Technology-Stack.md)

---

## 1. Purpose

This document describes the planned structure and runtime behavior of CampaignIQ. The design supports a public portfolio application that accepts bank-campaign attributes, applies a trained classification pipeline, and displays a prediction through a web interface.

The design uses one Render Docker Web Service to host the React frontend and FastAPI backend. GitHub Actions verifies changes; Render deploys from GitHub after CI checks pass.

---

## 2. Architectural Goals

- Provide one public URL for the complete application.
- Keep presentation, API validation, and model inference responsibilities distinct.
- Reuse the same preprocessing logic for model training and inference.
- Make the deployment reproducible through Docker.
- Validate inputs and return understandable errors.
- Avoid collecting real customer information in the public demo.
- Keep deployment credentials out of source code and public workflows.

---

## 3. System Context

CampaignIQ is used by a visitor through a web browser. The browser sends prediction requests to the API served by the same deployed application. Developers maintain source code in GitHub; GitHub Actions verifies changes and Render deploys passing changes from the configured branch.

```mermaid
flowchart LR
    Visitor[Portfolio visitor]
    Browser[Web browser]
    GitHub[GitHub source repository]
    Actions[GitHub Actions]
    Render[Render Docker Web Service]

    Visitor --> Browser
    Browser <-->|HTTPS| Render
    GitHub --> Actions
    Actions -->|tests and image build| Repo
    Repo -->|CI-passing branch commit| Render
```

---

## 4. Runtime Architecture

The Docker container runs the FastAPI application and contains the production-built React assets and the trained scikit-learn pipeline.

```mermaid
flowchart TB
    subgraph Render[Render Docker Web Service]
        subgraph Container[CampaignIQ Docker container]
            React[React + TypeScript static bundle]
            API[FastAPI application]
            Schemas[Pydantic request and response schemas]
            Inference[Prediction service]
            Pipeline[scikit-learn preprocessing and classifier pipeline]
            ModelFile[(Versioned joblib model artifact)]

            React -->|same-origin JSON /api request| API
            API --> Schemas
            Schemas --> Inference
            Inference --> Pipeline
            Pipeline --> ModelFile
            API -->|JSON prediction or error| React
        end
    end

    User[Visitor browser] <-->|HTTPS| React
    User -->|POST /api/predict| API
```

The diagram represents logical components; the model artifact is loaded by the application and may reside in memory during inference. It is not necessarily read from disk on every request.

---

## 5. Component Responsibilities

| Component | Responsibility |
|---|---|
| React frontend | Collect supported inputs, provide form feedback, call the API, and show results |
| FastAPI application | Serve API endpoints and production frontend assets; coordinate request handling |
| Pydantic schemas | Define accepted fields, data types, constraints, and response shape |
| Prediction service | Convert validated request data into the model's expected input and format the result |
| Model pipeline | Apply saved preprocessing and produce the classification and supported probability |
| Model artifact | Persist the fitted preprocessing and classifier pipeline for deployment |
| Docker image | Package the API, static frontend, runtime dependencies, and model artifact |
| GitHub Actions | Run tests and container checks on pull requests and the deployment branch |
| Render Web Service | Build/run the Docker application and provide the public endpoint |

---

## 6. Prediction Request Flow

```mermaid
sequenceDiagram
    actor Visitor
    participant UI as React frontend
    participant API as FastAPI
    participant Schema as Pydantic validation
    participant Service as Prediction service
    participant Model as scikit-learn pipeline

    Visitor->>UI: Enter campaign/customer attributes
    UI->>UI: Validate required fields
    UI->>API: POST /api/predict (JSON)
    API->>Schema: Validate request
    alt Invalid request
        Schema-->>API: Validation errors
        API-->>UI: 422 response with field details
        UI-->>Visitor: Show actionable input errors
    else Valid request
        Schema-->>API: Validated values
        API->>Service: Request prediction
        Service->>Model: Predict using saved pipeline
        Model-->>Service: Class and optional probability
        Service-->>API: Normalized result
        API-->>UI: 200 JSON response
        UI-->>Visitor: Display prediction and caveat
    end
```

### 6.1 API endpoints

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/api/health` | Report API readiness |
| `POST` | `/api/predict` | Validate input and return a prediction |

The exact request fields depend on the selected dataset and trained model. The frontend and Pydantic request schema must use the same documented field names and allowed values.

Illustrative response:

```json
{
  "prediction": "Subscribe",
  "probability": 0.78
}
```

The labels and probability semantics must be defined by the trained model. The response should not imply certainty or financial advice.

---

## 7. Model Training and Inference

Model training is an offline development activity and is not part of the public prediction request path.

```mermaid
flowchart LR
    Dataset[Approved bank marketing dataset]
    Analysis[Data inspection and preparation]
    Training[Training and evaluation]
    Pipeline[Complete fitted preprocessing/model pipeline]
    Artifact[Versioned joblib artifact]
    Image[Docker image]
    Runtime[FastAPI inference service]

    Dataset --> Analysis --> Training --> Pipeline --> Artifact --> Image --> Runtime
```

Design requirements:

- Split training and evaluation data before fitting the model.
- Fit categorical and numeric preprocessing using training data only.
- Bundle the preprocessing and classifier in one reusable pipeline where practical.
- Evaluate the model with a confusion matrix and suitable classification metrics.
- Load the saved pipeline during application startup and report startup errors explicitly.
- Do not retrain the model during normal API startup or per prediction.

---

## 8. CI/CD and Deployment Architecture

```mermaid
flowchart LR
    Developer[Developer]
    Repo[GitHub repository]
    PR[Pull request workflow]
    Main[Merge/push to deployment branch]
    Checks[Tests and Docker build]
    Render[Render Web Service]
    Visitor[Public visitor]

    Developer --> Repo
    Repo --> PR
    PR --> Checks
    Repo --> Main
    Main --> Checks
    Checks -->|all checks pass| Render
    Visitor --> Render
```

Workflow behavior:

1. Pull requests run frontend/backend tests and build the Docker image.
2. Pull-request workflows do not deploy and do not receive deployment credentials.
3. A push or merge to the designated deployment branch runs the same checks.
4. Render's GitHub integration auto-deploys only after the configured CI checks pass.
5. Render deployment authorization is managed through the connected GitHub account, not a repository token.
6. The public Render service is checked after deployment.

The CI job runs tests and builds the image without deployment credentials. Pin supported action versions and avoid printing secrets in logs.

---

## 9. Deployment and Network Boundaries

- Browser-to-Render traffic uses HTTPS.
- Frontend-to-API requests use same-origin relative paths such as `/api/predict`.
- Production CORS configuration should not be needed when the UI and API share the same origin.
- The container web server must bind to `0.0.0.0` and use Render's `PORT` environment variable; the local default is `7860`.
- Render's GitHub integration handles deployment authorization. No deployment credential is embedded in the container, frontend bundle, or GitHub Actions workflow.
- The public application should use synthetic or non-identifying inputs and should not persist submitted prediction data unless a separately reviewed requirement is introduced.

---

## 10. Error Handling and Operational Behavior

| Condition | Expected behavior |
|---|---|
| Invalid form values | Prevent submission or display field-level feedback |
| Invalid API payload | Return a client error with a useful validation response |
| Model artifact missing or incompatible | Fail startup clearly and surface details in server logs |
| Prediction processing error | Return a server error without exposing secrets or internal stack traces to the visitor |
| Backend unavailable | Show a connection error and allow the visitor to retry |
| Render free service waking from inactivity | The UI should provide loading feedback while a cold-start request is pending |
| CI test or image build fails | Do not deploy the failing revision |
| Deployment failure | Inspect Render deployment events and build/runtime logs |

Free hosting may sleep after inactivity and may have changing resource limits. The application is a portfolio demonstration, not a production banking service.

---

## 11. Security and Privacy Considerations

- Do not include real customer records in demonstrations, screenshots, logs, or repository fixtures.
- Validate and constrain all request fields on the backend, even if the UI also validates them.
- Limit the public API to the fields needed for prediction.
- Do not log full request payloads if they might contain sensitive values.
- Use Render's GitHub integration for deployment authorization; do not add a Render credential to the repository.
- Do not expose deployment credentials to untrusted pull-request workflows.
- Review dataset licensing and model artifact redistribution before publishing.
- Clearly label predictions as estimates rather than guaranteed outcomes.

---

## 12. Proposed Source Layout

```text
campaign-IQ/
├── src/
│   ├── backend/
│   │   └── app/
│   ├── frontend/
│   │   ├── index.html
│   │   └── src/
│   ├── model/
│   └── tests/
├── .github/
│   └── workflows/
│       └── ci-cd.yml
├── docs/
├── Dockerfile
├── .dockerignore
├── render.yaml
├── package.json
├── package-lock.json
├── pyproject.toml
├── uv.lock
└── README.md
```

This is a target design, not a claim that every path or workflow file already exists. Adjust names to match the implementation while preserving the responsibilities and interfaces described above.

---

## 13. Key Architecture Decisions

| Decision | Rationale |
|---|---|
| Host frontend and API in one Render Docker Web Service | Gives portfolio visitors one URL and avoids separate production CORS setup |
| Keep model training offline | Makes startup predictable and keeps inference independent of training data |
| Use FastAPI and Pydantic | Provides explicit API schemas and validation for Python model-serving code |
| Bundle preprocessing with the classifier | Reduces training/inference mismatch risk |
| Use GitHub Actions for CI/CD | Automates checks and reduces risk of publishing an untested change |
| Use a free Render Web Service for the portfolio demo | Provides a simple public showcase while accepting cold starts and resource limits |

---

## 14. Architecture Acceptance Checks

- [ ] A browser can load the frontend from the public Render URL.
- [ ] The frontend can call the same-origin health and prediction endpoints.
- [ ] Invalid requests are rejected by the backend with clear errors.
- [ ] The API loads and uses the saved preprocessing/model pipeline.
- [ ] A Docker image can be built and tested locally.
- [ ] Pull-request workflows run checks without exposing deployment credentials.
- [ ] Passing changes on the deployment branch can update the Render service after CI passes.
- [ ] The public demo communicates prediction uncertainty and does not use real customer data.
