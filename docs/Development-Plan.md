# CampaignIQ Development Plan

**Version:** 1.0  
**Status:** Draft  
**Related Document:** [Software Requirements Specification](Software-Requirements-Specification.md)

---

## 1. Project Goal

Build and demonstrate CampaignIQ as a complete full-stack application that predicts whether a bank customer is likely to subscribe to a term-deposit plan.

The final system shall include:

- A responsive frontend
- A Python backend API
- A trained and evaluated machine-learning classification model
- A repeatable setup and quick-start guide
- A demonstration video
- Project documentation

---

## 2. Development Strategy

The project will be developed in incremental phases:

1. Confirm dataset and project scope.
2. Develop and evaluate the machine-learning model.
3. Build the backend API around the finalized model.
4. Build the frontend prediction interface.
5. Integrate and test the complete workflow.
6. Prepare the quick-start guide and demonstration.
7. Review and package the final submission.

Model development will take place before backend implementation so that the API contract matches the real data inputs and preprocessing requirements.

---

## 3. Technology Selection

The final stack will be selected and recorded before implementation. Candidate areas include:

| Area | Requirement |
|---|---|
| Frontend | A modern framework or library for a responsive prediction interface |
| Backend | A Python-based web API framework |
| Machine learning | A Python machine-learning library |
| Integration | JSON-based HTTP communication |
| Development environment | Python virtual environment and package management |
| Version control | Git and GitHub |

The selected frontend, backend, machine-learning, and integration libraries shall be listed with official documentation links in the Quick Start User Guide.

---

## 4. Work Breakdown

### Phase 1: Project and Dataset Setup

**Duration:** 2-3 days

**Tasks:**

- Select a suitable public bank marketing or term-deposit dataset.
- Review the dataset fields and target variable.
- Document feature meanings and expected values.
- Define the exact input fields for the application.
- Create the Python environment and project folders.
- Establish a reproducible dependency strategy.

**Deliverables:**

- Dataset documentation
- Confirmed input fields
- Initial project structure
- Dependency configuration

**Exit criteria:**

- The team can identify each frontend input from a dataset feature.
- The target outcome is binary and documented.
- The project environment can start successfully.

---

### Phase 2: Data Preparation and Model Development

**Duration:** 4-6 days

**Tasks:**

- Inspect missing values and invalid records.
- Perform exploratory data analysis.
- Define a documented preprocessing strategy.
- Split data into training and testing sets.
- Encode categorical features.
- Scale numeric features when required.
- Train at least one baseline classification model.
- Optionally compare multiple suitable algorithms.
- Evaluate the model with a held-out test set or cross-validation.
- Select the final model using measurable performance criteria.
- Save the model and preprocessing pipeline.

**Recommended metrics:**

- Accuracy
- Precision
- Recall
- F1-score
- Confusion matrix

**Deliverables:**

- Training notebook or script
- Preprocessing pipeline
- Saved trained model
- Model evaluation report
- Feature documentation

**Exit criteria:**

- The model can make predictions from unseen input records.
- Preprocessing is reproducible.
- Evaluation results are recorded.
- The model artifact can be loaded outside the training environment.

---

### Phase 3: Backend API Development

**Duration:** 3-5 days

**Tasks:**

- Create the Python API project.
- Load the model and preprocessing pipeline at startup.
- Implement a health or status endpoint.
- Implement the prediction endpoint.
- Add JSON request validation.
- Apply trained preprocessing consistently.
- Add clear HTTP success and error responses.
- Document the endpoint request and response schemas.
- Handle model and service failures without crashing.

**Deliverables:**

- Working backend API
- API documentation or schema
- Request validation
- Error handling

**Exit criteria:**

- A valid prediction request returns a JSON result.
- Invalid requests return an appropriate error response.
- The API uses the saved model and preprocessing pipeline.
- API startup instructions are documented.

---

### Phase 4: Frontend Development

**Duration:** 4-6 days

**Tasks:**

- Design the application layout.
- Create the prediction form.
- Match form labels to backend feature names.
- Add required-field and data-type validation.
- Add loading and submission states.
- Send valid requests to the prediction endpoint.
- Display subscription outcome and probability when available.
- Display backend and network errors.
- Add a reset or predict-again workflow.

**Deliverables:**

- Responsive web interface
- Prediction form
- Result display
- Frontend validation
- Error and loading states

**Exit criteria:**

- The UI accepts valid user input.
- Invalid fields are clearly identified.
- Prediction results are understandable.
- The UI can recover from backend errors.

---

### Phase 5: Integration and Testing

**Duration:** 3-5 days

**Tasks:**

- Connect the frontend to the backend.
- Test frontend-to-backend data mapping.
- Verify preprocessing consistency.
- Run valid and invalid prediction scenarios.
- Test backend startup and frontend startup together.
- Test common desktop browser sizes.
- Fix integration defects.
- Record reproducible test cases.

**Test categories:**

| Category | Examples |
|---|---|
| Form validation | Missing fields, incorrect types, invalid ranges |
| API requests | Valid payload, empty payload, malformed JSON |
| Model output | Both subscription outcome classes, probability return |
| Error handling | Backend unavailable, model loading failure |
| Integration | Frontend field names and backend feature names |
| Usability | Loading state, reset action, clear result text |

**Deliverables:**

- Completed test records
- Integrated application
- Defect fixes

**Exit criteria:**

- All acceptance scenarios from the SRS pass.
- The application runs locally from documented commands.
- No known blocker prevents the demonstration.

---

### Phase 6: Documentation and Presentation

**Duration:** 2-4 days

**Tasks:**

- Write the Quick Start User Guide.
- List frontend, backend, machine-learning, and integration libraries with links.
- Include installation and startup instructions.
- Add screenshots of the application.
- Explain each screenshot in about 1-3 lines.
- Prepare a 5-minute demonstration script.
- Record the project demonstration video.
- Review model terminology and evaluation results.

**Deliverables:**

- Quick Start User Guide
- Application screenshots
- Demonstration video
- Project summary

**Exit criteria:**

- A new user can install and run the application from the guide.
- The screenshots show a complete use case.
- The demonstration fits the required time limit.

---

### Phase 7: Final Review and Submission

**Duration:** 1-2 days

**Tasks:**

- Review source code and remove temporary files.
- Verify dependency and environment instructions.
- Confirm all links and filenames.
- Validate the final README and documentation.
- Test the application after a clean setup.
- Package the project with the required folder structure.
- Prepare the required ZIP file.

**Final package name:**

```text
<StudentName>COMP377Project.zip
```

**Final package contents:**

- Application source code
- Trained model and preprocessing artifacts
- Quick Start User Guide
- Screenshots
- Demonstration video
- Project documentation

**Exit criteria:**

- The submission archive opens correctly.
- Required files are present.
- Setup and demonstration steps have been verified.

---

## 5. Suggested Timeline

| Week | Main Work | Milestone |
|---|---|---|
| 1 | Project setup, dataset analysis, requirements confirmation | Dataset and model inputs confirmed |
| 2 | Data preprocessing and model development | Initial model and evaluation complete |
| 3 | Backend API and frontend development | Standalone API and UI ready |
| 4 | Integration and testing | Complete working workflow |
| 5 | Documentation and demonstration | Quick-start guide and video complete |
| 6 | Final review and submission | Project packaged and submitted |

These durations are planning estimates and should be adjusted according to the actual course deadline and project progress.

---

## 6. Milestones and Checkpoints

| Milestone | Verification |
|---|---|
| M1: Dataset approved | Target, features, and sample size are documented |
| M2: Model ready | Reproducible training and evaluation complete |
| M3: API ready | Health and prediction endpoints work |
| M4: Frontend ready | Prediction form is complete and usable |
| M5: Integration complete | Frontend communicates correctly with backend |
| M6: Documentation complete | Setup guide and screenshots are included |
| M7: Submission ready | Application and package pass final verification |

---

## 7. Responsibilities

For an individual project, one developer will normally perform all roles. For a team implementation, assign ownership explicitly:

| Responsibility | Typical Owner |
|---|---|
| Dataset and model analysis | Data/model engineer |
| Backend API | Backend developer |
| Frontend UI | Frontend developer |
| Integration | Full-stack developer |
| Testing | Developer and peer reviewer |
| Documentation | Project lead or assigned writer |
| Demonstration | Project team |

---

## 8. Risk Register

| Risk | Impact | Mitigation |
|---|---|---|
| Dataset fields do not map cleanly to the UI | High | Limit the UI to relevant, well-documented features |
| Class imbalance produces misleading accuracy | Medium | Use precision, recall, F1-score, and confusion matrix |
| Preprocessing differs between training and prediction | High | Use one serialized preprocessing pipeline |
| Model artifact cannot load in the API | High | Test loading as soon as the model is saved |
| Frontend and backend run on mismatched field names | Medium | Document and test the JSON schema |
| Dependency or environment setup fails | Medium | Test setup in a clean environment |
| Insufficient time for UI refinement | Medium | Prioritize core prediction workflow before visual polish |
| Demonstration fails during presentation | High | Prepare a tested local setup and backup screenshots |

---

## 9. Quality Checklist

- [ ] Frontend supports all required user interactions.
- [ ] Backend exposes documented prediction functionality.
- [ ] Model uses documented preprocessing.
- [ ] Invalid input is rejected clearly.
- [ ] Both prediction outcomes are testable.
- [ ] Evaluation metrics and model behavior are explained.
- [ ] Setup instructions are reproducible.
- [ ] Quick-start guide links to all relevant libraries.
- [ ] Screenshots show the application in use.
- [ ] Demonstration video is complete.
- [ ] Project folder is named correctly.
- [ ] Final ZIP file is ready before the deadline.
