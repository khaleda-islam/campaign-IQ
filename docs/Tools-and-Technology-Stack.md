# CampaignIQ Tools and Technology Stack

**Version:** 1.1  
**Status:** Proposed  
**Related documents:** [Software Requirements Specification](Software-Requirements-Specification.md) · [Development Plan](Development-Plan.md)

---

## 1. Purpose

This document records the recommended tools and technology for developing and publicly demonstrating CampaignIQ. The selected deployment approach is one **Hugging Face Docker Space** serving the React frontend and FastAPI backend from the same application.

The design is intended for a student portfolio project with a tabular classification model. It favors a clear architecture, simple deployment, and a single public URL.

---

## 2. Selected Stack

| Area | Selected technology | Purpose |
|---|---|---|
| Frontend | React, TypeScript, and Vite | Build and bundle the interactive web interface |
| Backend API | Python and FastAPI | Validate requests and provide prediction and health endpoints |
| API schemas | Pydantic | Validate and document request and response data |
| Machine learning | scikit-learn | Preprocess tabular data, train, evaluate, and run the classifier |
| Data handling | Pandas and NumPy | Inspect, clean, and prepare training data |
| Model persistence | joblib | Save and load the trained scikit-learn pipeline |
| Frontend-to-API requests | Browser `fetch` using JSON | Send prediction requests to the same-origin API |
| Containerization | Docker, using a multi-stage build | Build the frontend and package it with the Python service |
| Public hosting | Hugging Face Spaces with the Docker SDK | Host the complete application behind one public URL |
| Version control | Git and GitHub | Maintain source code and project history |
| CI/CD | GitHub Actions | Run automated checks and deploy successful changes to the Hugging Face Space |
| Python tests | pytest | Test API validation and prediction behavior |
| Frontend tests | Vitest and React Testing Library | Test important UI behavior |
| Development environment | Visual Studio Code | Edit, run, debug, and test the project |

Use the official documentation for installation details and version-specific behavior. Record the versions actually used in the project dependency files.

---

## 3. Application Architecture

```text
Visitor's browser
       |
       | HTTPS, HTML/CSS/JavaScript
       v
Hugging Face Docker Space
       |
       +-- React static frontend
       |
       +-- FastAPI application
              |
              +-- Pydantic request validation
              +-- saved scikit-learn preprocessing/model pipeline
              +-- JSON prediction response
```

The browser loads the React application from the Space. The frontend calls FastAPI endpoints on the same origin, for example `/api/predict`. FastAPI serves the built frontend files as well as the API. This avoids a separate frontend host, a second public URL, and production cross-origin configuration.

The prediction response should show the predicted outcome and, when supported, the estimated probability. It must explain that this is a model estimate and not a guaranteed result.

---

## 4. Machine-Learning Approach

Use a scikit-learn `Pipeline` to keep preprocessing and prediction consistent:

1. Split the dataset into training and evaluation data.
2. Define numeric and categorical preprocessing based on the actual dataset.
3. Use a `ColumnTransformer` to apply the appropriate transformations.
4. Train a baseline binary classifier, such as Logistic Regression.
5. Compare other suitable classifiers only if time and evaluation justify it.
6. Evaluate with a confusion matrix, accuracy, precision, recall, and F1-score.
7. Save the complete fitted preprocessing-and-model pipeline as one artifact.
8. Load that same artifact in the API to make predictions.

The frontend input fields, API schema, and model features must agree. Avoid manually duplicating or changing preprocessing logic between training and serving.

### Model artifact

Prefer one versioned artifact, such as:

```text
src/model/campaigniq_pipeline.joblib
```

Only include the model artifact in the public repository if its size and dataset licensing permit it. The application should not depend on private credentials or undisclosed customer information.

---

## 5. Suggested Repository Layout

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
├── README.md
├── package.json
├── package-lock.json
├── pyproject.toml
└── uv.lock
```

Frontend, backend, model-work, and test source belongs under `src/`. Keep
project documentation in `docs/`; the root README is the GitHub landing page.
Python dependencies are declared in `pyproject.toml` and pinned in `uv.lock`.
Keep training code and exploratory notebooks separate from the API runtime
where practical.

---

## 6. API Contract

The backend should provide at least:

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/api/health` | Report that the API is ready |
| `POST` | `/api/predict` | Validate input and return a model prediction |

The request model should define the exact supported fields, types, and constraints based on the selected dataset. Do not accept arbitrary dictionaries in the final API contract.

Example response shape:

```json
{
  "prediction": "Subscribe",
  "probability": 0.78
}
```

The final response labels and probability definition must match the model's target encoding and calibration behavior. Return clear client errors for invalid input and appropriate server errors for unexpected failures.

---

## 7. Local Development

Use separate frontend and backend development servers while building the application:

- Start FastAPI locally, for example on port `8000`.
- Start Vite locally, for example on port `5173`.
- Configure Vite's development proxy to forward `/api` requests to FastAPI.
- Use a relative `/api` base path in frontend code so the same frontend works in development and the deployed same-origin setup.

Keep exact setup commands in the repository README and Quick Start User Guide once the dependencies and scripts are established. Pin or lock dependency versions so local runs and container builds are reproducible.

---

## 8. Hugging Face Docker Space Deployment

### 8.1 Build and runtime

Use a multi-stage Docker build:

1. A Node build stage installs frontend dependencies and creates the Vite production bundle.
2. A Python runtime stage installs backend dependencies and copies in the API, model artifact, and frontend bundle.
3. FastAPI serves API routes under `/api` and serves the built frontend for other browser routes.

Keep the final image small by excluding notebooks, raw datasets that are not needed at runtime, local environments, caches, and development dependencies.

### 8.2 Space configuration

Create a Hugging Face Space using the **Docker** SDK. Configure the Space to use the port expected by the container (commonly `7860` for Spaces). The web server must bind to `0.0.0.0`, not just `127.0.0.1`.

The Space README metadata should declare the Docker SDK and application port according to Hugging Face's current documentation. Check the current platform instructions before deploying, since hosting configuration and free-tier limits can change.

### 8.3 Automated CI/CD with GitHub Actions

GitHub Actions will automate verification and deployment:

- On pull requests, install dependencies, run backend and frontend tests, and build the Docker image. Pull requests should not deploy to the public Space.
- On a push or merge to the designated deployment branch (for example, `main`), repeat the checks and deploy only if they pass.
- The deployment job publishes the application files to the configured Hugging Face Docker Space.
- Store the Hugging Face access token as a GitHub Actions repository or environment secret named `HF_TOKEN`. Give the token only the permissions required to write to the target Space.
- Store the Space repository identifier as a non-secret GitHub Actions variable if the workflow needs it.
- Never print, commit, or expose the token in workflow logs, source files, or pull-request builds. Do not make deployment credentials available to workflows running on untrusted fork pull requests.

The workflow should be kept in `.github/workflows/ci-cd.yml`. Use supported, pinned GitHub Actions versions and keep the deployment job dependent on successful tests and the Docker build.

### 8.4 Deployment flow

1. Verify frontend and backend locally.
2. Build and run the Docker image locally.
3. Test the health and prediction endpoints through the container.
4. Create or configure the Hugging Face Docker Space and configure the GitHub Actions deployment secret and variable.
5. Push the project to GitHub or merge a pull request to the deployment branch.
6. Confirm the GitHub Actions tests and Docker build pass, then review the deployment result and Space build logs.
7. Test the public URL in a private browser window.
8. Add the public demo URL and clear startup expectations to the project README.

The Space is the deployed application. GitHub remains the source repository and portfolio landing page.

---

## 9. Testing and Quality Tools

### Backend

- Use pytest for request validation, health endpoint, prediction response, and error scenarios.
- Test that the saved pipeline loads in the runtime environment.
- Test that invalid and missing feature values produce clear client errors.

### Frontend

- Use Vitest and React Testing Library for form validation, loading states, result display, and API error states.
- Verify that the frontend uses the documented API request and response schema.

### Container and deployment

- Build the Docker image before publishing.
- Test both the root frontend route and API routes within the container.
- Confirm that the production image does not rely on files available only on the developer's machine.
- Configure GitHub Actions to run tests and build the Docker image on pull requests.
- Configure deployment to run only after successful checks on the designated branch.
- Check the public deployment after each release.

---

## 10. Configuration and Data Safety

- Do not commit access tokens, passwords, private keys, or other secrets.
- No secret should be required for a public demo that uses a bundled public model artifact.
- Do not collect real personal or banking customer information for portfolio demonstrations.
- Use synthetic or non-identifying example inputs.
- Exclude training data from the runtime image unless the application needs it and redistribution is allowed.
- Review the dataset license and attribution requirements before publishing data or derived artifacts.

---

## 11. Hosting Limitations

The Hugging Face free hosting tier is suitable for a lightweight demonstration, but it is not a guaranteed always-on production service. Free resources, limits, and policies may change. The Space may sleep after inactivity, leading to a cold start for the next visitor.

Before publishing:

- Check the current Hugging Face free-tier resource limits.
- Confirm the model and Docker image fit within those limits.
- Test the expected startup time and memory use.
- Explain any cold-start delay on the portfolio page.

Do not promise uninterrupted availability or production-grade service from a free-tier deployment.

---

## 12. Decision Summary

The selected implementation is:

**React + TypeScript + Vite + FastAPI + Pydantic + scikit-learn + Pandas + NumPy + joblib + Docker + GitHub Actions + Hugging Face Spaces.**

This stack keeps the machine-learning work in Python, provides a distinct API layer, supports an interactive frontend, and deploys as one publicly accessible application.
