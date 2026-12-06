import { useRef, useState, type FormEvent, type ReactNode } from "react";

import {
  PredictionApiError,
  requestPrediction,
  type Job,
  type PredictionRequest,
  type PredictionResponse,
} from "./api";
import "./App.css";

type FormValues = {
  age: string;
  job: string;
  marital: string;
  education: string;
  default: string;
  balance: string;
  housing: string;
  loan: string;
  contact: string;
  pdays: string;
  previous: string;
  poutcome: string;
};

type FieldName = keyof FormValues;
type FieldErrors = Partial<Record<FieldName, string>>;
type RequestError = {
  kind: "network" | "validation" | "server";
  message: string;
};

const initialValues: FormValues = {
  age: "",
  job: "",
  marital: "",
  education: "",
  default: "",
  balance: "",
  housing: "",
  loan: "",
  contact: "",
  pdays: "",
  previous: "",
  poutcome: "",
};

const fieldNames: FieldName[] = [
  "age",
  "job",
  "marital",
  "education",
  "default",
  "balance",
  "housing",
  "loan",
  "contact",
  "pdays",
  "previous",
  "poutcome",
];

const numericFields = {
  age: { min: 18, max: 95 },
  balance: { min: -8019, max: 102127 },
  pdays: { min: -1, max: 871 },
  previous: { min: 0, max: 275 },
} as const;

const categoricalOptions = {
  job: [
    "admin.",
    "blue-collar",
    "entrepreneur",
    "housemaid",
    "management",
    "retired",
    "self-employed",
    "services",
    "student",
    "technician",
    "unemployed",
    "unknown",
  ],
  marital: ["divorced", "married", "single"],
  education: ["primary", "secondary", "tertiary", "unknown"],
  default: ["no", "yes"],
  housing: ["no", "yes"],
  loan: ["no", "yes"],
  contact: ["cellular", "telephone", "unknown"],
  poutcome: ["unknown", "failure", "other", "success"],
} as const;

type CategoricalField = keyof typeof categoricalOptions;

function validateForm(values: FormValues): FieldErrors {
  const errors: FieldErrors = {};

  for (const name of fieldNames) {
    if (values[name].trim() === "") {
      errors[name] = "This field is required.";
    }
  }

  for (const [name, bounds] of Object.entries(numericFields)) {
    const field = name as keyof typeof numericFields;
    const rawValue = values[field];
    if (rawValue.trim() === "") {
      continue;
    }

    const value = Number(rawValue);
    if (!Number.isSafeInteger(value)) {
      errors[field] = "Enter a whole number.";
    } else if (value < bounds.min || value > bounds.max) {
      errors[field] = `Enter a value from ${bounds.min} to ${bounds.max}.`;
    } else if (field === "pdays" && value === 0) {
      errors.pdays = "Enter -1 or a whole number from 1 to 871.";
    }
  }

  for (const name of Object.keys(categoricalOptions) as CategoricalField[]) {
    const value = values[name];
    if (
      value !== "" &&
      !(categoricalOptions[name] as readonly string[]).includes(value)
    ) {
      errors[name] = "Choose one of the listed options.";
    }
  }

  const daysSincePriorContact = Number(values.pdays);
  if (
    values.pdays !== "" &&
    Number.isSafeInteger(daysSincePriorContact) &&
    daysSincePriorContact === -1
  ) {
    const previousContacts = Number(values.previous);
    if (
      values.previous !== "" &&
      Number.isSafeInteger(previousContacts) &&
      previousContacts !== 0
    ) {
      errors.previous =
        "When days since contact is -1, previous contacts must be 0.";
    }
    if (values.poutcome !== "" && values.poutcome !== "unknown") {
      errors.poutcome =
        "When days since contact is -1, previous campaign outcome must be unknown.";
    }
  }

  return errors;
}

function toRequest(values: FormValues): PredictionRequest {
  return {
    age: Number(values.age),
    job: values.job as Job,
    marital: values.marital as PredictionRequest["marital"],
    education: values.education as PredictionRequest["education"],
    default: values.default as PredictionRequest["default"],
    balance: Number(values.balance),
    housing: values.housing as PredictionRequest["housing"],
    loan: values.loan as PredictionRequest["loan"],
    contact: values.contact as PredictionRequest["contact"],
    pdays: Number(values.pdays),
    previous: Number(values.previous),
    poutcome: values.poutcome as PredictionRequest["poutcome"],
  };
}

function apiValidationErrors(details: unknown): FieldErrors {
  if (typeof details !== "object" || details === null || !("detail" in details)) {
    return {};
  }

  const detail = (details as { detail?: unknown }).detail;
  if (!Array.isArray(detail)) {
    return {};
  }

  const errors: FieldErrors = {};
  for (const issue of detail) {
    if (typeof issue !== "object" || issue === null || !("loc" in issue)) {
      continue;
    }

    const location = (issue as { loc?: unknown }).loc;
    if (!Array.isArray(location)) {
      continue;
    }
    const field = location.find(
      (part): part is FieldName =>
        typeof part === "string" && fieldNames.includes(part as FieldName),
    );
    if (field) {
      errors[field] =
        "The API rejected this value. Check its allowed type, range, or option.";
    }
  }
  return errors;
}

type FormFieldProps = {
  id: FieldName;
  label: string;
  hint: string;
  error?: string;
  children: ReactNode;
};

function FormField({ id, label, hint, error, children }: FormFieldProps) {
  return (
    <div className="form-field">
      <label htmlFor={id}>
        {label}
      </label>
      {children}
      <p className="field-hint" id={`${id}-hint`}>
        {hint}
      </p>
      {error && (
        <p className="field-error" id={`${id}-error`}>
          {error}
        </p>
      )}
    </div>
  );
}

function describedBy(id: FieldName, error?: string): string {
  return error ? `${id}-hint ${id}-error` : `${id}-hint`;
}

function SelectOptions({ options }: { options: readonly string[] }) {
  return (
    <>
      <option value="">Select an option</option>
      {options.map((option) => (
        <option key={option} value={option}>
          {option}
        </option>
      ))}
    </>
  );
}

export function App() {
  const [values, setValues] = useState<FormValues>(initialValues);
  const [fieldErrors, setFieldErrors] = useState<FieldErrors>({});
  const [requestError, setRequestError] = useState<RequestError | null>(null);
  const [prediction, setPrediction] = useState<PredictionResponse | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const submissionInProgress = useRef(false);

  function updateField(name: FieldName, value: string) {
    setValues((current) => ({ ...current, [name]: value }));
    setFieldErrors((current) => {
      const next = { ...current };
      delete next[name];
      if (name === "pdays" || name === "previous" || name === "poutcome") {
        delete next.pdays;
        delete next.previous;
        delete next.poutcome;
      }
      return next;
    });
    setRequestError(null);
    setPrediction(null);
  }

  function clearForm() {
    setValues({ ...initialValues });
    setFieldErrors({});
    setRequestError(null);
    setPrediction(null);
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (submissionInProgress.current) {
      return;
    }

    const validationErrors = validateForm(values);
    setFieldErrors(validationErrors);
    setRequestError(null);
    setPrediction(null);
    if (Object.keys(validationErrors).length > 0) {
      return;
    }

    submissionInProgress.current = true;
    setIsSubmitting(true);
    try {
      const result = await requestPrediction(toRequest(values));
      setPrediction(result);
    } catch (error) {
      if (error instanceof PredictionApiError) {
        if (error.kind === "validation") {
          setFieldErrors(apiValidationErrors(error.details));
        }
        setRequestError({ kind: error.kind, message: error.message });
      } else {
        setRequestError({
          kind: "server",
          message:
            "The prediction service couldn't complete this request. Please try again.",
        });
      }
    } finally {
      submissionInProgress.current = false;
      setIsSubmitting(false);
    }
  }

  return (
    <div className="app-shell">
      <header className="site-header">
        <a className="brand" href="#overview" aria-label="CampaignIQ home">
          <span className="brand-mark" aria-hidden="true">
            C
          </span>
          <span>CampaignIQ</span>
        </a>

        <nav className="site-nav" aria-label="Main navigation">
          <a href="#overview">Overview</a>
          <a href="#prediction">Prediction</a>
          <a href="#how-it-works">How it works</a>
          <a href="#about">About</a>
        </nav>
      </header>

      <main>
        <section className="hero page-section" id="overview">
          <p className="eyebrow">Campaign response insights</p>
          <h1>Make every campaign decision more informed.</h1>
          <p className="hero-copy">
            CampaignIQ is a decision-support experience for exploring likely
            responses to bank term-deposit campaigns.
          </p>
          <a className="primary-link" href="#prediction">
            Open the prediction form <span aria-hidden="true">→</span>
          </a>
          <p className="hero-note">
            Use synthetic or non-identifying values. Form entries are not saved
            by the frontend.
          </p>
        </section>

        <section className="prediction-section page-section" id="prediction">
          <div className="section-heading">
            <p className="eyebrow">Supported model inputs</p>
            <h2>Explore a campaign estimate</h2>
          </div>
          <p className="prediction-intro">
            Enter the supported customer and prior-campaign attributes. Every
            field is required; choose “unknown” when that is the supported
            category for an unspecified value.
          </p>

          {Object.keys(fieldErrors).length > 0 &&
            requestError?.kind !== "validation" && (
            <p className="form-alert validation-alert" role="alert">
              Please correct the marked fields before requesting a prediction.
            </p>
            )}
          {requestError && (
            <div
              className={`form-alert ${requestError.kind}-alert`}
              role="alert"
            >
              <p>{requestError.message}</p>
              {requestError.kind === "network" && (
                <p>Check that the service is available, then retry.</p>
              )}
            </div>
          )}
          {isSubmitting && (
            <p className="form-status" role="status" aria-live="polite">
              Submitting your prediction request…
            </p>
          )}

          <form
            id="prediction-form"
            className="prediction-form"
            noValidate
            onSubmit={handleSubmit}
          >
            <fieldset className="form-fieldset" disabled={isSubmitting}>
              <div className="form-grid">
              <FormField
                id="age"
                label="Age"
                hint="Whole years, from 18 to 95."
                error={fieldErrors.age}
              >
                <input
                  id="age"
                  name="age"
                  type="number"
                  inputMode="numeric"
                  min={18}
                  max={95}
                  step={1}
                  required
                  value={values.age}
                  aria-invalid={Boolean(fieldErrors.age)}
                  aria-describedby={describedBy("age", fieldErrors.age)}
                  onChange={(event) => updateField("age", event.target.value)}
                />
              </FormField>

              <FormField
                id="job"
                label="Job"
                hint="Choose an observed job category."
                error={fieldErrors.job}
              >
                <select
                  id="job"
                  name="job"
                  required
                  value={values.job}
                  aria-invalid={Boolean(fieldErrors.job)}
                  aria-describedby={describedBy("job", fieldErrors.job)}
                  onChange={(event) => updateField("job", event.target.value)}
                >
                  <SelectOptions options={categoricalOptions.job} />
                </select>
              </FormField>

              <FormField
                id="marital"
                label="Marital status"
                hint="Choose the supported category."
                error={fieldErrors.marital}
              >
                <select
                  id="marital"
                  name="marital"
                  required
                  value={values.marital}
                  aria-invalid={Boolean(fieldErrors.marital)}
                  aria-describedby={describedBy("marital", fieldErrors.marital)}
                  onChange={(event) =>
                    updateField("marital", event.target.value)
                  }
                >
                  <SelectOptions options={categoricalOptions.marital} />
                </select>
              </FormField>

              <FormField
                id="education"
                label="Education"
                hint="Choose an observed education category."
                error={fieldErrors.education}
              >
                <select
                  id="education"
                  name="education"
                  required
                  value={values.education}
                  aria-invalid={Boolean(fieldErrors.education)}
                  aria-describedby={describedBy(
                    "education",
                    fieldErrors.education,
                  )}
                  onChange={(event) =>
                    updateField("education", event.target.value)
                  }
                >
                  <SelectOptions options={categoricalOptions.education} />
                </select>
              </FormField>

              <FormField
                id="default"
                label="Credit default status"
                hint="Whether credit default is recorded."
                error={fieldErrors.default}
              >
                <select
                  id="default"
                  name="default"
                  required
                  value={values.default}
                  aria-invalid={Boolean(fieldErrors.default)}
                  aria-describedby={describedBy("default", fieldErrors.default)}
                  onChange={(event) =>
                    updateField("default", event.target.value)
                  }
                >
                  <SelectOptions options={categoricalOptions.default} />
                </select>
              </FormField>

              <FormField
                id="balance"
                label="Account balance (euros)"
                hint="Whole euros, from -8,019 to 102,127."
                error={fieldErrors.balance}
              >
                <input
                  id="balance"
                  name="balance"
                  type="number"
                  inputMode="numeric"
                  min={-8019}
                  max={102127}
                  step={1}
                  required
                  value={values.balance}
                  aria-invalid={Boolean(fieldErrors.balance)}
                  aria-describedby={describedBy("balance", fieldErrors.balance)}
                  onChange={(event) =>
                    updateField("balance", event.target.value)
                  }
                />
              </FormField>

              <FormField
                id="housing"
                label="Housing loan status"
                hint="Choose yes or no."
                error={fieldErrors.housing}
              >
                <select
                  id="housing"
                  name="housing"
                  required
                  value={values.housing}
                  aria-invalid={Boolean(fieldErrors.housing)}
                  aria-describedby={describedBy("housing", fieldErrors.housing)}
                  onChange={(event) =>
                    updateField("housing", event.target.value)
                  }
                >
                  <SelectOptions options={categoricalOptions.housing} />
                </select>
              </FormField>

              <FormField
                id="loan"
                label="Personal loan status"
                hint="Choose yes or no."
                error={fieldErrors.loan}
              >
                <select
                  id="loan"
                  name="loan"
                  required
                  value={values.loan}
                  aria-invalid={Boolean(fieldErrors.loan)}
                  aria-describedby={describedBy("loan", fieldErrors.loan)}
                  onChange={(event) => updateField("loan", event.target.value)}
                >
                  <SelectOptions options={categoricalOptions.loan} />
                </select>
              </FormField>

              <FormField
                id="contact"
                label="Planned contact type"
                hint="Choose cellular, telephone, or unknown."
                error={fieldErrors.contact}
              >
                <select
                  id="contact"
                  name="contact"
                  required
                  value={values.contact}
                  aria-invalid={Boolean(fieldErrors.contact)}
                  aria-describedby={describedBy("contact", fieldErrors.contact)}
                  onChange={(event) =>
                    updateField("contact", event.target.value)
                  }
                >
                  <SelectOptions options={categoricalOptions.contact} />
                </select>
              </FormField>

              <FormField
                id="pdays"
                label="Days since previous contact"
                hint="Enter -1 for no prior contact, or a whole number from 1 to 871."
                error={fieldErrors.pdays}
              >
                <input
                  id="pdays"
                  name="pdays"
                  type="number"
                  inputMode="numeric"
                  min={-1}
                  max={871}
                  step={1}
                  required
                  value={values.pdays}
                  aria-invalid={Boolean(fieldErrors.pdays)}
                  aria-describedby={describedBy("pdays", fieldErrors.pdays)}
                  onChange={(event) => updateField("pdays", event.target.value)}
                />
              </FormField>

              <FormField
                id="previous"
                label="Number of previous contacts"
                hint="Whole number from 0 to 275."
                error={fieldErrors.previous}
              >
                <input
                  id="previous"
                  name="previous"
                  type="number"
                  inputMode="numeric"
                  min={0}
                  max={275}
                  step={1}
                  required
                  value={values.previous}
                  aria-invalid={Boolean(fieldErrors.previous)}
                  aria-describedby={describedBy(
                    "previous",
                    fieldErrors.previous,
                  )}
                  onChange={(event) =>
                    updateField("previous", event.target.value)
                  }
                />
              </FormField>

              <FormField
                id="poutcome"
                label="Previous campaign outcome"
                hint="Choose an observed outcome; use unknown when unspecified."
                error={fieldErrors.poutcome}
              >
                <select
                  id="poutcome"
                  name="poutcome"
                  required
                  value={values.poutcome}
                  aria-invalid={Boolean(fieldErrors.poutcome)}
                  aria-describedby={describedBy(
                    "poutcome",
                    fieldErrors.poutcome,
                  )}
                  onChange={(event) =>
                    updateField("poutcome", event.target.value)
                  }
                >
                  <SelectOptions options={categoricalOptions.poutcome} />
                </select>
              </FormField>
              </div>

              <div className="form-actions">
                <button className="primary-button" type="submit">
                  {isSubmitting
                    ? "Submitting…"
                    : requestError
                      ? "Retry prediction"
                      : "Get prediction"}
                </button>
                <button
                  className="secondary-button"
                  type="button"
                  onClick={clearForm}
                >
                  Clear form
                </button>
                <span className="required-note">* Required</span>
              </div>
            </fieldset>
          </form>

          {prediction && (
            <section
              className="prediction-result"
              aria-labelledby="result-heading"
              role="status"
              aria-live="polite"
            >
              <p className="eyebrow">Model estimate</p>
              <h3 id="result-heading">Prediction result</h3>
              <p>
                Predicted outcome:{" "}
                <strong>
                  {prediction.prediction === "yes"
                    ? "Subscribe"
                    : "Does not subscribe"}
                </strong>
              </p>
              <p>
                Estimated probability of subscription:{" "}
                <strong>
                  {new Intl.NumberFormat(undefined, {
                    style: "percent",
                    maximumFractionDigits: 1,
                  }).format(prediction.probability)}
                </strong>
              </p>
              <p className="result-caveat">
                This is an uncalibrated model estimate, not a guaranteed
                outcome or financial advice.
              </p>
              <button
                className="secondary-button"
                type="button"
                onClick={clearForm}
              >
                Start another prediction
              </button>
            </section>
          )}
        </section>

        <section className="information-grid page-section" id="how-it-works">
          <div className="section-heading">
            <p className="eyebrow">A clear, focused workflow</p>
            <h2>How CampaignIQ works</h2>
          </div>
          <article className="information-card">
            <span className="card-number" aria-hidden="true">
              01
            </span>
            <h3>Campaign context</h3>
            <p>
              The application is designed around campaign attributes supported
              by its documented data and model contract.
            </p>
          </article>
          <article className="information-card">
            <span className="card-number" aria-hidden="true">
              02
            </span>
            <h3>Model estimate</h3>
            <p>
              A trained classification model will provide an estimate through
              the CampaignIQ API.
            </p>
          </article>
          <article className="information-card">
            <span className="card-number" aria-hidden="true">
              03
            </span>
            <h3>Responsible review</h3>
            <p>
              Any estimate should be considered alongside context, policy, and
              human judgment.
            </p>
          </article>
        </section>

        <section className="about-section page-section" id="about">
          <div>
            <p className="eyebrow">About the project</p>
            <h2>Decision support, not a promise.</h2>
          </div>
          <p>
            Model predictions are estimates, not guaranteed outcomes or
            financial advice. CampaignIQ is an academic project and does not
            replace appropriate customer-contact policies.
          </p>
        </section>
      </main>

      <footer className="site-footer">
        <span>CampaignIQ</span>
        <span>Built for thoughtful campaign analysis.</span>
      </footer>
    </div>
  );
}
