import { fireEvent, render, screen, waitFor, within} from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import App from "./App";

const recording = {
  source: "recorded_csv",
  is_live: false,
  record_count: 1,
  states: [
    {
      elapsed_seconds: 0,
      battery_percent: 100,
      temperature_c: 20,
      mode: "NORMAL",
    },
  ],
};

function jsonResponse(body: unknown, status = 200) {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => body,
  };
}

vi.mock("./dataSource", () => ({
  dataSourceMode: "api",
  recordingUrl: "/api/recordings/latest",
}));

describe("recorded telemetry dashboard", () => {
  it("shows a loading message while the request is pending", () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(() => new Promise<Response>(() => {})),
    );

    render(<App />);

    expect(screen.getByRole("status")).toHaveTextContent(
      "Loading recorded telemetry",
    );

    expect(
      screen.getByRole("button", { name: /loading/i }),
    ).toBeDisabled();
  });

  it("displays a valid recording and labels it as not live", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(jsonResponse(recording)),
    );

    render(<App />);

    const metrics = await screen.findByRole("region", {
      name: "Final recorded state",
    });

    expect(within(metrics).getByText("NORMAL")).toBeInTheDocument();
    expect(within(metrics).getByText("100.0")).toBeInTheDocument();
    expect(within(metrics).getByText("20.0")).toBeInTheDocument();

    expect(
      screen.getByText("RECORDED DATA — NOT LIVE"),
    ).toBeInTheDocument();

    expect(
      screen.getByRole("progressbar", {
        name: "Final recorded battery percentage",
      }),
    ).toHaveAttribute("value", "100");
  });

  it("explains when no recording exists", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(jsonResponse({}, 404)),
    );

    render(<App />);

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "No recording is available. Run the simulator first.",
    );
  });

  it("rejects an unexpected response format", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        jsonResponse({
          source: "recorded_csv",
          is_live: true,
          record_count: 0,
          states: [],
        }),
      ),
    );

    render(<App />);

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "unexpected recording format",
    );
  });

  it("can recover from a failed request after refreshing", async () => {
    const fetchMock = vi
      .fn()
      .mockRejectedValueOnce(new Error("Network unavailable"))
      .mockResolvedValue(jsonResponse(recording));

    vi.stubGlobal("fetch", fetchMock);

    render(<App />);

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Network unavailable",
    );

    fireEvent.click(
      screen.getByRole("button", { name: "Refresh recording" }),
    );

    expect(await screen.findByText("NORMAL")).toBeInTheDocument();

    await waitFor(() => {
      expect(screen.queryByRole("alert")).not.toBeInTheDocument();
    });
  });
});