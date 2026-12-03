import "@testing-library/jest-dom/vitest";
import { render, screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { App } from "../../frontend/src/App";
import { API_BASE_PATH, apiPath } from "../../frontend/src/api";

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
  });

  it("keeps API paths relative to the application origin", () => {
    expect(API_BASE_PATH).toBe("/api");
    expect(apiPath("health")).toBe("/api/health");
    expect(apiPath("/predict")).toBe("/api/predict");
  });
});
