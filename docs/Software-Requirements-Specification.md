# Software Requirements Specification

## CampaignIQ

**Version:** 1.0  
**Status:** Draft  
**Document Type:** Software Requirements Specification (SRS)

---

## 1. Introduction

### 1.1 Purpose

This document describes the functional and non-functional requirements for CampaignIQ, a full-stack machine-learning application that predicts whether a bank customer will subscribe to a term-deposit plan.

### 1.2 Project Background

Banks use marketing campaigns to encourage customers to open term-deposit accounts. Campaigns can be made more efficient by identifying customers who are more likely to respond positively before outreach begins.

CampaignIQ provides an interface for entering customer and campaign information. A trained classification model processes the information and predicts whether the customer is likely to subscribe.

### 1.3 Intended Audience

- Students and developers implementing the application
- Project evaluators
- Users evaluating predictions
- Future maintainers

### 1.4 Scope

The application includes:

- A friendly web-based user interface
- A Python backend API
- A trained machine-learning classification model
- Prediction input and output workflows
- Model-performance information
- Quick-start documentation and project demonstration materials

The application does not include:

- Direct integration with a bank's production customer database
- Automated sending of marketing calls or messages
- Real-time campaign management
- Financial, legal, or banking decision authorization

The application is a decision-support tool and should not replace bank approval or customer-contact policies.

---

## 2. Overall Description

### 2.1 Product Perspective

CampaignIQ is a standalone academic web application. It consists of a frontend, backend API, and machine-learning model.

```text
User
  |
  v
Frontend web interface
  |
  v
Python backend API
  |
  v
Data preprocessing + trained classification model
  |
  v
Prediction response
```

### 2.2 User Classes

| User | Responsibilities |
|---|---|
| Campaign analyst | Enter customer and campaign information and view prediction results |
| Application administrator | Maintain application configuration and model assets |
| Project evaluator | Verify functionality, model understanding, UI, and API integration |

### 2.3 Operating Environment

- Modern desktop or mobile web browsers
- Python-based backend environment
- Trained model and serialized preprocessing assets stored locally or by the application

### 2.4 Design and Implementation Constraints

- The backend must be implemented in Python.
- The application must use an AI or machine-learning classification algorithm.
- The frontend and backend must communicate through an API.
- Required input fields must be validated.
- Sensitive or personally identifiable customer information must not be required.
- The application must provide clear feedback when an invalid request or prediction error occurs.

### 2.5 Assumptions and Dependencies

- A suitable bank term-deposit dataset is available for training.
- Dataset columns can be mapped to the application's prediction form.
- The trained model is reproducible from training code or is included as an application artifact.
- A web framework, Python API framework, machine-learning library, and frontend framework will be selected during implementation.

---

## 3. System Features

### 3.1 Prediction Form

**Priority:** High

**Description:** The system shall provide a web form for entering customer and campaign information.

**Input information may include:**

- Age
- Job
- Marital status
- Education
- Credit default status
- Account balance
- Housing loan status
- Personal loan status
- Contact type
- Previous campaign result
- Number of previous contacts
- Campaign duration
- Number of contacts during the campaign
- Days since the customer was previously contacted
- Economic indicators, if included by the selected dataset

The exact fields should correspond to the dataset and model used.

**Functional requirements:**

- FR-1: The system shall display an organized prediction form.
- FR-2: The system shall identify required fields.
- FR-3: The system shall validate field types and value ranges.
- FR-4: The system shall prevent submission when required inputs are missing or invalid.
- FR-5: The system shall display a useful validation message beside or near invalid fields.

### 3.2 Prediction API

**Priority:** High

**Description:** The system shall provide a backend API endpoint that accepts customer and campaign information and returns a prediction.

**Functional requirements:**

- FR-6: The system shall accept prediction requests from the frontend.
- FR-7: The system shall apply the same preprocessing used during model training.
- FR-8: The system shall generate a class prediction.
- FR-9: The system shall return a confidence or probability value when supported by the model.
- FR-10: The system shall return a clear error response for malformed or invalid requests.
- FR-11: The system shall expose API documentation or a documented endpoint contract.

**Example successful response:**

```json
{
  "prediction": "Subscribe",
  "probability": 0.78
}
```

**Example response categories:**

- `Subscribe`
- `Does not subscribe`

The final labels must match the dataset's encoded target variable.

### 3.3 Prediction Result

**Priority:** High

**Description:** The system shall present the model output in a clear and understandable form.

**Functional requirements:**

- FR-12: The system shall display whether the customer is predicted to subscribe or not subscribe.
- FR-13: The system shall display the prediction probability or confidence when available.
- FR-14: The system shall clearly state that the result is a prediction and not a guaranteed outcome.
- FR-15: The system shall allow the user to submit another prediction.

### 3.4 Model Training

**Priority:** High

**Description:** The development workflow shall include loading, cleaning, encoding, training, evaluating, and saving the classification model.

**Functional requirements:**

- FR-16: The system shall load the selected bank term-deposit dataset.
- FR-17: The system shall handle missing or invalid values using a documented preprocessing strategy.
- FR-18: The system shall encode categorical features appropriately.
- FR-19: The system shall train at least one supervised machine-learning classification algorithm.
- FR-20: The system shall use a held-out test set or cross-validation for evaluation.
- FR-21: The system shall save the trained model and required preprocessing artifacts.
- FR-22: The system shall document the final model, features, preprocessing steps, and evaluation metrics.

### 3.5 Model Evaluation

**Priority:** Medium

**Description:** The project shall record model performance and expose enough information to explain the model to project evaluators.

**Functional requirements:**

- FR-23: The system shall calculate appropriate classification metrics.
- FR-24: The system shall report at least accuracy and a confusion matrix.
- FR-25: The system shall report additional metrics such as precision, recall, and F1-score where suitable.
- FR-26: The system shall identify which dataset features have the greatest importance or contribution if the selected model supports explainability.

---

## 4. External Interface Requirements

### 4.1 User Interface

- The interface shall be responsive.
- The interface shall use a consistent layout and clear labels.
- Prediction controls shall be easy to locate.
- Loading, success, validation, and error states shall be visually distinguishable.
- The interface shall provide a clear explanation of prediction labels.

### 4.2 Backend API Interface

At minimum, the system shall provide:

- A health or status endpoint
- A prediction endpoint
- JSON request and response formats
- HTTP status codes for successful requests and invalid requests

### 4.3 Hardware Interface

No specialized hardware is required. The application shall run on standard desktop or mobile devices with a web browser.

### 4.4 Software Interface

The frontend and backend shall communicate over HTTP. The backend may use an API framework and the frontend may use either a web framework or a server-rendered interface.

---

## 5. Non-Functional Requirements

| ID | Requirement |
|---|---|
| NFR-1 | The application shall complete a normal prediction request within a reasonable response time. |
| NFR-2 | The UI shall remain usable on common desktop browser sizes. |
| NFR-3 | The API shall validate requests before invoking the model. |
| NFR-4 | The application shall handle invalid input without crashing. |
| NFR-5 | Configuration, dataset paths, and model paths shall be maintained in a clear and replaceable manner. |
| NFR-6 | Training and prediction code shall use consistent preprocessing logic. |
| NFR-7 | Source files shall follow consistent naming and organization conventions. |
| NFR-8 | Setup instructions shall allow a user to install and run the application locally. |
| NFR-9 | The application shall not collect or transmit personally identifying information unless specifically required and documented. |
| NFR-10 | The project shall include a 5-minute demonstration video and quick-start guide. |

---

## 6. Data Requirements

### 6.1 Dataset

The system should use a bank marketing or term-deposit subscription dataset containing customer attributes, campaign attributes, and a binary subscription outcome.

### 6.2 Data Preprocessing

- Categorical variables shall be encoded consistently.
- Numeric variables shall be validated and scaled if required by the model.
- Missing values shall be treated using an explicitly selected and documented strategy.
- Train and test data shall be divided before training or as part of a reproducible pipeline.

### 6.3 Model Artifacts

The application should retain or include:

- The trained model
- Feature encoders or preprocessing pipeline
- Feature names and accepted value ranges
- Model metadata
- Training and evaluation results

---

## 7. Testing and Acceptance Criteria

| Test Area | Acceptance Criterion |
|---|---|
| Frontend | The user can enter valid values and view a prediction |
| Validation | Missing and invalid fields are rejected with clear messages |
| API | A valid request returns an HTTP success response and prediction |
| API errors | An invalid or malformed request returns a clear error response |
| Model | The model predicts one of the documented outcome classes |
| Preprocessing | The API produces the same feature representation used during training |
| Model evaluation | Accuracy, confusion matrix, and relevant additional metrics are reported |
| Documentation | Setup and use instructions are complete and reproducible |
| Presentation | A short demonstration shows the UI, API, model, and use case |

### 7.1 Example Test Cases

| ID | Scenario | Expected Result |
|---|---|---|
| TC-1 | Submit all valid fields | Prediction and optional probability are returned |
| TC-2 | Leave a required field empty | Validation error identifies the missing field |
| TC-3 | Enter a text value in a numeric field | Validation error identifies the invalid field |
| TC-4 | Send an empty API request | API returns a clear JSON error |
| TC-5 | Send an unknown categorical value | API rejects the value or applies a documented fallback |
| TC-6 | Submit a second prediction | Previous result is replaced with the new result |
| TC-7 | Stop the backend before using the frontend | Frontend displays a connection or service error |

---

## 8. Deliverables

The project package shall include:

- Frontend source code
- Python backend source code
- Machine-learning training and evaluation code
- Trained model and preprocessing artifacts
- Quick-start user guide
- Application screenshots with short explanations
- A short project demonstration video
- This software requirements specification

The Quick Start User Guide shall identify:

- Frontend framework and its official documentation
- Python backend library
- Machine-learning library
- API or integration library
- Installation and startup steps
- A basic usage example

---

## 9. Success Criteria

The project is successful when it:

- Demonstrates a complete frontend-to-backend prediction workflow
- Uses a trained machine-learning classification model
- Produces validated and understandable prediction output
- Presents model behavior and performance clearly
- Runs from documented setup instructions
- Is suitable for demonstration within the academic project time limit
