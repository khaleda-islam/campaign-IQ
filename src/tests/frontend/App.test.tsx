import "@testing-library/jest-dom/vitest";
import {
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
  within,
} from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { App } from "../../frontend/src/App";
import { API_BASE_PATH, apiPath } from "../../frontend/src/api";

const fetchMock = vi.fn<typeof fetch>();

const validForm: Record<string, string> = {
  Age: "42",
  Job: "admin.",
  "Marital status": "married",
  Education: "secondary",
  "Credit default status": "no",
  "Account balance (euros)": "1200",
  "Housing loan status": "no",
  "Personal loan status": "no",
  "Planned contact type": "cellular",
  "Days since previous contact": "-1",
  "Number of previous contacts": "0",
  "Previous campaign outcome": "unknown",
};

function fillValidForm() {
  for (const [label, value] of Object.entries(validForm)) {
    fireEvent.change(screen.getByLabelText(label), { target: { value } });
  }
}

function submitForm() {
  fireEvent.submit(document.getElementById("prediction-form")!);
}

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

beforeEach(() => {
  fetchMock.mockReset();
  vi.stubGlobal("fetch", fetchMock);
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe("CampaignIQ application shell", () => {
  it("renders a navigable responsive page structure", () => {
    render(<App />);

    const navigation = screen.getByRole("navigation", {
      name: "Main navigation",
    });
    expect(
      within(navigation).getByRole("link", { name: "Overview" }),
    ).toHaveAttribute("href", "#overview");
    expect(
      within(navigation).getByRole("link", { name: "Prediction" }),
    ).toHaveAttribute("href", "#prediction");
    expect(
      within(navigation).getByRole("link", { name: "How it works" }),
    ).toHaveAttribute("href", "#how-it-works");
    expect(
      within(navigation).getByRole("link", { name: "About" }),
    ).toHaveAttribute("href", "#about");

    expect(
      screen.getByRole("heading", {
        name: "Make every campaign decision more informed.",
      }),
    ).toBeVisible();
    expect(screen.getByRole("main")).toBeInTheDocument();
    expect(screen.getByRole("contentinfo")).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "Explore a campaign estimate" }))
      .toBeVisible();
  });

  it("keeps API paths relative to the application origin", () => {
    expect(API_BASE_PATH).toBe("/api");
    expect(apiPath("health")).toBe("/api/health");
    expect(apiPath("/predict")).toBe("/api/predict");
  });
});

describe("prediction form", () => {
  it("renders all 12 required contract fields with usable labels and controls", () => {
    render(<App />);

    for (const label of Object.keys(validForm)) {
      const control = screen.getByLabelText(label);
      expect(control).toBeRequired();
      expect(control).toHaveAttribute("aria-describedby");
    }

    expect(screen.getByLabelText("Age")).toHaveAttribute("type", "number");
    expect(screen.getByLabelText("Job")).toHaveDisplayValue("Select an option");
    expect(
      within(screen.getByLabelText("Job")).getByRole("option", {
        name: "unknown",
      }),
    ).toBeInTheDocument();
    expect(
      within(screen.getByLabelText("Previous campaign outcome")).getByRole(
        "option",
        { name: "success" },
      ),
    ).toBeInTheDocument();
    expect(screen.getByText(/synthetic or non-identifying/i)).toBeVisible();
  });

  it("blocks missing, out-of-range, non-integer, and inconsistent prior-history values", () => {
    render(<App />);
    submitForm();

    expect(screen.getByRole("alert")).toHaveTextContent(
      "Please correct the marked fields",
    );
    expect(screen.getAllByText("This field is required.")).toHaveLength(12);
    expect(fetchMock).not.toHaveBeenCalled();

    fillValidForm();
    fireEvent.change(screen.getByLabelText("Age"), {
      target: { value: "17" },
    });
    fireEvent.change(screen.getByLabelText("Account balance (euros)"), {
      target: { value: "102128" },
    });
    fireEvent.change(screen.getByLabelText("Days since previous contact"), {
      target: { value: "0" },
    });
    fireEvent.change(screen.getByLabelText("Number of previous contacts"), {
      target: { value: "2.5" },
    });
    submitForm();

    expect(screen.getByText("Enter a value from 18 to 95.")).toBeVisible();
    expect(screen.getByText("Enter a value from -8019 to 102127.")).toBeVisible();
    expect(
      screen.getByText("Enter -1 or a whole number from 1 to 871."),
    ).toBeVisible();
    expect(screen.getByText("Enter a whole number.")).toBeVisible();
    expect(fetchMock).not.toHaveBeenCalled();

    fireEvent.change(screen.getByLabelText("Age"), {
      target: { value: "42" },
    });
    fireEvent.change(screen.getByLabelText("Account balance (euros)"), {
      target: { value: "1200" },
    });
    fireEvent.change(screen.getByLabelText("Days since previous contact"), {
      target: { value: "-1" },
    });
    fireEvent.change(screen.getByLabelText("Number of previous contacts"), {
      target: { value: "1" },
    });
    fireEvent.change(screen.getByLabelText("Previous campaign outcome"), {
      target: { value: "failure" },
    });
    submitForm();

    expect(
      screen.getByText(
        "When days since contact is -1, previous contacts must be 0.",
      ),
    ).toBeVisible();
    expect(
      screen.getByText(
        "When days since contact is -1, previous campaign outcome must be unknown.",
      ),
    ).toBeVisible();
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("submits the exact supported JSON request and shows the returned result", async () => {
    fetchMock.mockResolvedValue(
      jsonResponse({ prediction: "yes", probability: 0.5434 }),
    );
    render(<App />);
    fillValidForm();
    submitForm();

    await waitFor(() => {
      expect(fetchMock).toHaveBeenCalledWith(
        "/api/predict",
        expect.objectContaining({
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            age: 42,
            job: "admin.",
            marital: "married",
            education: "secondary",
            default: "no",
            balance: 1200,
            housing: "no",
            loan: "no",
            contact: "cellular",
            pdays: -1,
            previous: 0,
            poutcome: "unknown",
          }),
        }),
      );
    });
    expect(await screen.findByText("Subscribe")).toBeVisible();
    expect(screen.getByText("54.3%")).toBeVisible();
    expect(
      screen.getByText(/uncalibrated model estimate, not a guaranteed outcome/i),
    ).toBeVisible();
    expect(fetchMock.mock.calls[0][0]).toBe("/api/predict");

    fireEvent.click(
      screen.getByRole("button", { name: "Start another prediction" }),
    );
    expect(screen.getByLabelText("Age")).toHaveValue(null);
    expect(screen.queryByRole("heading", { name: "Prediction result" })).toBeNull();
  });

  it("shows a loading state, prevents duplicate submission, then displays the result", async () => {
    let resolveResponse: (response: Response) => void = () => undefined;
    fetchMock.mockReturnValue(
      new Promise<Response>((resolve) => {
        resolveResponse = resolve;
      }),
    );
    render(<App />);
    fillValidForm();
    submitForm();

    expect(screen.getByRole("status")).toHaveTextContent("Submitting");
    expect(screen.getByRole("button", { name: "Submitting…" })).toBeDisabled();
    submitForm();
    expect(fetchMock).toHaveBeenCalledTimes(1);

    resolveResponse(jsonResponse({ prediction: "no", probability: 0.12 }));
    expect(await screen.findByText("Does not subscribe")).toBeVisible();
  });

  it("maps API validation failures to fields and offers retry", async () => {
    fetchMock.mockResolvedValue(
      jsonResponse(
        {
          detail: [
            {
              loc: ["body", "age"],
              msg: "Input should be less than or equal to 95",
              type: "less_than_equal",
            },
          ],
        },
        422,
      ),
    );
    render(<App />);
    fillValidForm();
    submitForm();

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "The API rejected one or more values",
    );
    expect(
      screen.getByText(
        "The API rejected this value. Check its allowed type, range, or option.",
      ),
    ).toBeVisible();
    expect(screen.getByRole("button", { name: "Retry prediction" })).toBeEnabled();
    expect(screen.queryByRole("heading", { name: "Prediction result" })).toBeNull();
  });

  it("preserves entered values when retrying a failed request", async () => {
    fetchMock
      .mockRejectedValueOnce(new TypeError("network unavailable"))
      .mockResolvedValueOnce(
        jsonResponse({ prediction: "yes", probability: 0.62 }),
      );
    render(<App />);
    fillValidForm();
    submitForm();

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "We couldn't connect to the prediction service",
    );
    fireEvent.click(screen.getByRole("button", { name: "Retry prediction" }));

    expect(await screen.findByText("Subscribe")).toBeVisible();
    expect(fetchMock).toHaveBeenCalledTimes(2);
    expect(fetchMock.mock.calls[1][1]).toEqual(
      expect.objectContaining({
        body: JSON.stringify({
          age: 42,
          job: "admin.",
          marital: "married",
          education: "secondary",
          default: "no",
          balance: 1200,
          housing: "no",
          loan: "no",
          contact: "cellular",
          pdays: -1,
          previous: 0,
          poutcome: "unknown",
        }),
      }),
    );
  });

  it("shows retryable network and server errors without fabricating a result", async () => {
    fetchMock.mockRejectedValueOnce(new TypeError("network unavailable"));
    render(<App />);
    fillValidForm();
    submitForm();

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "We couldn't connect to the prediction service",
    );
    expect(screen.getByRole("button", { name: "Retry prediction" })).toBeEnabled();
    expect(screen.queryByRole("heading", { name: "Prediction result" })).toBeNull();

    fetchMock.mockResolvedValueOnce(
      jsonResponse({ detail: "internal error" }, 500),
    );
    submitForm();
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "The prediction service couldn't complete this request",
    );
    expect(screen.queryByRole("heading", { name: "Prediction result" })).toBeNull();
  });
});
