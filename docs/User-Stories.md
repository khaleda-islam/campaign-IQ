# CampaignIQ User Stories

**Version:** 1.0  
**Status:** Proposed  
**Related documents:** [Software Requirements Specification](Software-Requirements-Specification.md) · [Development Plan](Development-Plan.md) · [Tools and Technology Stack](Tools-and-Technology-Stack.md) · [Architecture Design](Architecture-Design.md)

---

## 1. Purpose and Scope

This backlog translates the project requirements and architecture into implementable user stories. It covers the CampaignIQ application, its public deployment, documentation, demonstration, and final packaging. The completed Quiz-on-ML course deliverable is excluded.

The stories are listed in **dependency order**. Complete a story's listed dependencies before starting it. Every dependency appears earlier in this document, so a developer can work through the backlog from top to bottom without encountering an unmet prerequisite.

The dependencies below are necessary implementation prerequisites, not merely suggested sequencing. Stories with no dependency are explicitly marked `None`.

The previously listed US-19 Quiz-on-ML story is omitted because that deliverable is already complete. The remaining story IDs are preserved to avoid changing existing references.

---

## 2. Roles

| Role | Description |
|---|---|
| Developer | Builds, tests, deploys, and documents the application |
| Campaign analyst / demo user | Enters non-identifying customer and campaign attributes and reviews a prediction |
| Project evaluator | Reviews the application, model, documentation, and demonstration |
| Project submitter | Prepares the complete course submission package |

---

## 3. Dependency-Ordered Backlog

### US-01 — Establish the project foundation

**As a** developer, **I want** a reproducible repository and local development setup, **so that** the application can be built and tested consistently.

**Dependencies:** None

**Acceptance criteria:**

- The repository has an agreed project structure for frontend, backend, model work, tests, and documentation.
- Frontend and Python dependency manifests are present and use reproducible version management.
- Local setup instructions identify the required runtimes and how to install dependencies.
- Generated environments, caches, secrets, and unrelated temporary files are excluded from version control.

---

### US-02 — Select the dataset and define the feature contract

**As a** developer, **I want** a suitable bank term-deposit dataset and a documented feature definition, **so that** model inputs and user-facing fields are based on the actual data.

**Dependencies:** US-01

**Acceptance criteria:**

- The dataset source, target column, license, and attribution requirements are recorded.
- The target classes and their meaning are documented.
- The selected input features, types, allowed values, and any constraints are documented.
- Each planned form field maps to a model feature, or is explicitly excluded with a reason.
- Real or personally identifying customer data is not used in the public demonstration.

---

### US-03 — Inspect and prepare the training data

**As a** model developer, **I want** a documented data inspection and preprocessing workflow, **so that** the training data is suitable for classification.

**Dependencies:** US-02

**Acceptance criteria:**

- The workflow checks data types, missing values, invalid values, target distribution, and relevant feature distributions.
- The selected strategies for missing values and categorical and numeric features are documented.
- Training and evaluation data are separated before fitting transformations or the model.
- The workflow can be repeated from the documented dataset source or permitted local data.

---

### US-04 — Train and evaluate the classification model

**As a** project evaluator, **I want** a trained model with recorded evaluation results, **so that** I can understand whether the application performs its intended classification task.

**Dependencies:** US-03

**Acceptance criteria:**

- At least one supervised binary classification model is trained.
- The evaluation uses a held-out test set or an explicitly documented cross-validation approach.
- Accuracy and a confusion matrix are reported.
- Precision, recall, and F1-score are reported where appropriate, with class imbalance considered.
- The selected model and the rationale for its selection are documented.
- The limitations of the evaluation and the model are stated; metrics are not presented as a guarantee of real-world campaign outcomes.

---

### US-05 — Save and verify the inference pipeline

**As a** backend developer, **I want** the fitted preprocessing and classifier saved as a reusable artifact, **so that** the API can apply the same transformations used during training.

**Dependencies:** US-04

**Acceptance criteria:**

- The saved artifact includes the fitted preprocessing and classifier pipeline, or all required artifacts are versioned and loaded together.
- The artifact can be loaded in a clean Python runtime with the declared dependencies.
- A known test input can be passed through the saved artifact to produce a documented class and, if supported, probability.
- Model version, feature order/schema, and relevant runtime dependency information are recorded.
- The public runtime does not retrain the model during startup or for each prediction.

---

### US-06 — Create the FastAPI service foundation

**As a** developer, **I want** a FastAPI application with a health endpoint and explicit schemas, **so that** the service can be checked and its API contract is clear.

**Dependencies:** US-01, US-02

**Acceptance criteria:**

- The API starts using the documented local development instructions.
- `GET /api/health` returns a clear success response when the service is ready.
- Pydantic schemas define the documented request and response shapes.
- The API exposes its interactive documentation in the development environment.
- Startup failures, including unavailable required configuration, are surfaced rather than hidden.

---

### US-07 — Implement the prediction API

**As a** campaign analyst, **I want** to submit valid customer and campaign attributes to an API, **so that** the trained model can return a prediction.

**Dependencies:** US-05, US-06

**Acceptance criteria:**

- `POST /api/predict` accepts the feature contract defined in US-02.
- The API validates required fields, types, and documented constraints before inference.
- The API loads and uses the saved pipeline from US-05.
- A valid request returns the documented prediction label and probability when supported.
- Invalid input returns an appropriate client error with useful validation details.
- Unexpected inference errors are reported as server errors without returning internal stack traces to the client.

---

### US-08 — Verify the backend behavior

**As a** developer, **I want** automated tests for the health and prediction endpoints, **so that** API regressions are found before integration or deployment.

**Dependencies:** US-07

**Acceptance criteria:**

- pytest covers a valid prediction request and expected response structure.
- Tests cover missing, invalid, and malformed input.
- Tests verify the health endpoint.
- Tests use controlled test inputs and do not require real customer data or deployment secrets.
- The backend test command and expected result are documented.

---

### US-09 — Create the React frontend foundation

**As a** developer, **I want** a React, TypeScript, and Vite application, **so that** the prediction experience can be built as a responsive web interface.

**Dependencies:** US-01

**Acceptance criteria:**

- The frontend installs and runs using documented local commands.
- A base application layout and navigation or page structure are present.
- The frontend supports a Vite development proxy for `/api` requests to the local backend.
- Production API calls use a relative same-origin `/api` path.
- TypeScript and production build checks complete successfully.

---

### US-10 — Build and validate the prediction form

**As a** campaign analyst, **I want** a clear form containing the supported model inputs, **so that** I can enter a case for prediction.

**Dependencies:** US-02, US-09

**Acceptance criteria:**

- The form contains the features approved in US-02 and does not request unsupported or unnecessary personal information.
- Labels, control types, and allowed options are understandable and correspond to the feature contract.
- Required fields, data types, and documented value constraints are validated before submission.
- Invalid fields receive clear and actionable feedback.
- The interface is usable at common desktop viewport sizes.

---

### US-11 — Connect the frontend and display prediction results

**As a** campaign analyst, **I want** to submit the form and see the returned prediction, **so that** I can use the application end to end.

**Dependencies:** US-07, US-08, US-10

**Acceptance criteria:**

- Submitting valid inputs sends a JSON request to `POST /api/predict`.
- The interface displays the predicted subscription outcome and probability when returned.
- Loading, success, validation, network, and server-error states are distinguishable.
- The result is described as a model estimate, not a guarantee or financial decision.
- The user can clear the form or submit another prediction.
- Vitest and React Testing Library cover the important form, result, and error states.

---

### US-12 — Package the application in Docker

**As a** developer, **I want** one Docker image containing the production frontend, FastAPI service, and model artifact, **so that** the application can run consistently as a single deployment.

**Dependencies:** US-05, US-07, US-09, US-11

**Acceptance criteria:**

- The Docker build creates the frontend production bundle and includes it in the runtime image.
- FastAPI serves the frontend and API from the same origin.
- The server binds to `0.0.0.0` and uses the hosting platform's `PORT` environment variable, defaulting to `7860` locally.
- The runtime image excludes development-only dependencies, local environments, caches, and unnecessary training data.
- The image builds successfully using only repository files and documented build inputs.

---

### US-13 — Test the complete application locally

**As a** developer, **I want** to run and test the Dockerized frontend and API together, **so that** integration problems are found before publishing.

**Dependencies:** US-08, US-11, US-12

**Acceptance criteria:**

- The container serves the frontend at its root route and the health endpoint at `/api/health`.
- A valid prediction can be completed through the browser and containerized API.
- Invalid input and unavailable-service states are handled as documented.
- The production build does not depend on files outside the container.
- Local Docker run and smoke-test steps are recorded.

---

### US-14 — Automate checks with GitHub Actions

**As a** developer, **I want** GitHub Actions to run automated tests and build the Docker image, **so that** code changes are checked consistently before deployment.

**Dependencies:** US-08, US-11, US-12

**Acceptance criteria:**

- A workflow under `.github/workflows/` runs backend and frontend checks on pull requests.
- The workflow builds the Docker image.
- Failed tests or image builds fail the workflow.
- Pull-request workflows do not deploy and do not receive deployment credentials.
- Workflow actions and dependency versions are maintained intentionally and no secrets are printed in logs.

---

### US-15 — Deploy passing changes to Render

**As a** project submitter, **I want** successful changes on the deployment branch published to a Render Docker Web Service, **so that** visitors can access the application through one public URL.

**Dependencies:** US-13, US-14

**Acceptance criteria:**

- A Render Docker Web Service is configured to build the repository Dockerfile and use the service-provided `PORT`.
- Render auto-deploys from the designated branch only after GitHub Actions checks pass.
- Render deployment authorization is managed through its GitHub integration; no Render credential is stored in source or passed to pull-request workflows.
- Render build and runtime failures can be diagnosed using the service's deployment events and logs.
- The resulting public URL is recorded in the project README.

---

### US-16 — Verify and present the public demo safely

**As a** portfolio visitor, **I want** the public Render demo to load and clearly explain its predictions, **so that** I can try the application and understand its limitations.

**Dependencies:** US-15

**Acceptance criteria:**

- The public URL is tested in a browser after deployment.
- The UI and API work at the same origin and a valid prediction can be completed.
- The UI handles Render cold starts or delayed responses with useful feedback.
- The public demo uses synthetic or non-identifying example inputs.
- The site does not promise continuous availability or guaranteed prediction accuracy.
- The public README explains the project, links to the Render demo and source repository, and notes the free-plan cold-start behavior.

---

### US-17 — Create the Quick Start User Guide

**As a** project evaluator, **I want** a concise guide to setup and use CampaignIQ, **so that** I can run the project and verify a use case.

**Dependencies:** US-13, US-16

**Acceptance criteria:**

- The guide lists the frontend, backend, machine-learning, and integration libraries with official documentation links.
- The guide provides tested installation and startup steps for the local application.
- The guide explains how to submit a prediction and interpret the result.
- The guide identifies the public demo URL and describes deployment cold-start behavior.
- The guide includes application screenshots, each with approximately 1-3 lines of explanation.

---

### US-18 — Prepare the project demonstration

**As a** project evaluator, **I want** a short demonstration of the working application and model, **so that** I can assess the full-stack implementation and the developer's understanding.

**Dependencies:** US-04, US-11, US-16

**Acceptance criteria:**

- The video is approximately five minutes.
- It demonstrates the UI, one complete prediction, the API/model workflow, and relevant model evaluation.
- The presenter explains the model at a level appropriate to the course and acknowledges limitations.
- The demonstration is tested before submission and has a backup plan, such as screenshots, if the free Render service is waking or unavailable.

---

### US-19 — Package and verify the final submission

**As a** project submitter, **I want** the application and required course deliverables packaged in the required folder and ZIP, **so that** the submission is complete and can be evaluated.

**Dependencies:** US-17, US-18

**Acceptance criteria:**

- The application package and Quick Start User Guide are placed in a folder named `<StudentName>COMP377Project`.
- The folder is zipped as `<StudentName>COMP377Project.zip`.
- The package contains source code, model/preprocessing artifacts permitted for distribution, user guide, screenshots, and required project documentation.
- The demonstration video is included or submitted through the course's required method.
- The ZIP is opened and checked to confirm required files are present and readable.
- The final project can be started using the documented clean-setup instructions.

---

## 4. Dependency and Execution Rules

1. Work through the listed stories in order for a strictly serial implementation.
2. A story may begin only when every ID in its **Dependencies** field is accepted as complete.
3. If an acceptance criterion fails, keep that story open and fix it before starting dependent stories.
4. Stories marked with multiple dependencies require all of them, not just the immediately preceding story.
5. A developer may parallelize independent stories in a team, but the serial order above is the safe default for an individual developer.
6. User stories describe the intended target implementation; they do not imply that the application or CI/CD workflow already exists.

---

## 5. Suggested Definition of Done

A story is done when:

- All of its acceptance criteria are met.
- Related automated tests pass, where applicable.
- User-facing errors and failure cases are handled.
- Related documentation is updated.
- The change is reviewed for data privacy and secret handling.
- The completed result does not break previously accepted stories.
