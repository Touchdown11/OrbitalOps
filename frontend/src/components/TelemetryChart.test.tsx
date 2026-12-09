import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import TelemetryChart from "./TelemetryChart";

describe("TelemetryChart", () => {
  it("shows a message for empty samples", () => {
    render(
      <TelemetryChart title="Battery history" unit="%" samples={[]} />,
    );

    expect(screen.getByText("No samples available.")).toBeInTheDocument();
    expect(screen.queryByRole("img")).not.toBeInTheDocument();
  });

  it("renders a single sample without invalid coordinates", () => {
    render(
      <TelemetryChart
        title="Battery history"
        unit="%"
        samples={[{ time: 0, value: 100 }]}
      />,
    );

    const chart = screen.getByRole("img", { name: "Battery history" });

    expect(chart).toHaveAccessibleDescription(/1 recorded samples/);
    expect(chart.querySelector("circle")).toBeInTheDocument();
    expect(chart.innerHTML).not.toMatch(/NaN|Infinity/);
  });

  it("describes the recorded time range and values", () => {
    render(
      <TelemetryChart
        title="Temperature history"
        unit="°C"
        samples={[
          { time: 0, value: 20 },
          { time: 20, value: 24 },
        ]}
      />,
    );

    const chart = screen.getByRole("img", {
      name: "Temperature history",
    });

    expect(chart).toHaveAccessibleDescription(
      /Simulated time 0 to 20 seconds/,
    );

    expect(chart).toHaveAccessibleDescription(
      /Minimum 20.0 °C; maximum 24.0 °C/,
    );

    expect(chart.querySelector("polyline")).toHaveAttribute("points");
    expect(chart.innerHTML).not.toMatch(/NaN|Infinity/);
  });
});