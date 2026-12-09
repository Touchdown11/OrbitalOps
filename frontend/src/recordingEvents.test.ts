import { describe, expect, it } from "vitest";

import { findModeTransitions } from "./recordingEvents";

describe("findModeTransitions", () => {
  it("returns no transitions for an empty recording", () => {
    expect(findModeTransitions([])).toEqual([]);
  });

  it("does not treat the initial mode as a transition", () => {
    expect(
      findModeTransitions([
        { elapsed_seconds: 0, mode: "NORMAL" },
      ]),
    ).toEqual([]);
  });

  it("returns no transitions when the mode stays unchanged", () => {
    expect(
      findModeTransitions([
        { elapsed_seconds: 0, mode: "NORMAL" },
        { elapsed_seconds: 1, mode: "NORMAL" },
      ]),
    ).toEqual([]);
  });

  it("records each mode change at the new state's timestamp", () => {
    expect(
      findModeTransitions([
        { elapsed_seconds: 9, mode: "NORMAL" },
        { elapsed_seconds: 10, mode: "LOW_POWER" },
        { elapsed_seconds: 11, mode: "LOW_POWER" },
      ]),
    ).toEqual([
      {
        elapsedSeconds: 10,
        previousMode: "NORMAL",
        nextMode: "LOW_POWER",
      },
    ]);
  });
});