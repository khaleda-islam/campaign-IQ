/**
 * Same-origin API paths work with the Vite development proxy and production host.
 */
export const API_BASE_PATH = "/api";

export function apiPath(endpoint: string): string {
  const normalizedEndpoint = endpoint.replace(/^\/+/, "");
  return normalizedEndpoint
    ? `${API_BASE_PATH}/${normalizedEndpoint}`
    : API_BASE_PATH;
}

export type Job =
  | "admin."
  | "blue-collar"
  | "entrepreneur"
  | "housemaid"
  | "management"
  | "retired"
  | "self-employed"
  | "services"
  | "student"
  | "technician"
  | "unemployed"
  | "unknown";

export type PredictionRequest = {
  age: number;
  job: Job;
  marital: "divorced" | "married" | "single";
  education: "primary" | "secondary" | "tertiary" | "unknown";
  default: "yes" | "no";
  balance: number;
  housing: "yes" | "no";
  loan: "yes" | "no";
  contact: "cellular" | "telephone" | "unknown";
  pdays: number;
  previous: number;
  poutcome: "unknown" | "failure" | "other" | "success";
};

export type PredictionResponse = {
  prediction: "no" | "yes";
  /** Model output P(yes); calibration has not been established. */
  probability: number;
};

export type PredictionApiErrorKind = "network" | "validation" | "server";

export class PredictionApiError extends Error {
  constructor(
    readonly kind: PredictionApiErrorKind,
    message: string,
    readonly details?: unknown,
  ) {
    super(message);
    this.name = "PredictionApiError";
  }
}

function isPredictionResponse(value: unknown): value is PredictionResponse {
  if (typeof value !== "object" || value === null) {
    return false;
  }

  const body = value as Record<string, unknown>;
  return (
    (body.prediction === "no" || body.prediction === "yes") &&
    typeof body.probability === "number" &&
    Number.isFinite(body.probability) &&
    body.probability >= 0 &&
    body.probability <= 1
  );
}

export async function requestPrediction(
  request: PredictionRequest,
): Promise<PredictionResponse> {
  let response: Response;
  try {
    response = await fetch(apiPath("predict"), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    });
  } catch {
    throw new PredictionApiError(
      "network",
      "We couldn't connect to the prediction service. Check your connection and try again.",
    );
  }

  let body: unknown;
  try {
    body = await response.json();
  } catch {
    body = undefined;
  }

  if (!response.ok) {
    if (response.status === 422) {
      throw new PredictionApiError(
        "validation",
        "The API rejected one or more values. Review the marked fields and try again.",
        body,
      );
    }

    const message =
      response.status === 503
        ? "The prediction service is temporarily unavailable. Please try again."
        : "The prediction service couldn't complete this request. Please try again.";
    throw new PredictionApiError("server", message);
  }

  if (!isPredictionResponse(body)) {
    throw new PredictionApiError(
      "server",
      "The prediction service returned an unexpected response. Please try again.",
    );
  }

  return body;
}
