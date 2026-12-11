import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import App from "./App";

vi.mock("./dataSource", () => ({
  dataSourceMode: "demo",
  recordingUrl: "/demo/recording.json",
}));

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

describe("bundled demo dashboard", () => {
  it("loads the bundled recording and labels it as a demo", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => recording,
    });

    vi.stubGlobal("fetch", fetchMock);

    render(<App />);

    expect(await screen.findByText("NORMAL")).toBeInTheDocument();

    expect(
      screen.getByText("BUNDLED DEMO RECORDING — NOT LIVE"),
    ).toBeInTheDocument();

    expect(screen.getByText("Bundled sample")).toBeInTheDocument();

    expect(fetchMock).toHaveBeenCalledWith(
      "/demo/recording.json",
      expect.objectContaining({
        cache: "no-store",
      }),
    );
  });

  it("reports a missing sample without falling back to the API", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: false,
      status: 404,
      json: async () => ({}),
    });

    vi.stubGlobal("fetch", fetchMock);

    render(<App />);

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "The bundled demo recording is missing.",
    );

    expect(fetchMock).toHaveBeenCalledTimes(1);

    expect(fetchMock).toHaveBeenCalledWith(
      "/demo/recording.json",
      expect.any(Object),
    );
  });
});