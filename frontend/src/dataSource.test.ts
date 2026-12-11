import { describe, expect, it } from "vitest";

import { resolveDataSourceMode } from "./dataSource";

describe("resolveDataSourceMode", () => {
  it("defaults to API mode when unset", () => {
    expect(resolveDataSourceMode(undefined)).toBe("api");
  });

  it("accepts explicit API mode", () => {
    expect(resolveDataSourceMode("api")).toBe("api");
  });

  it("accepts explicit demo mode", () => {
    expect(resolveDataSourceMode("demo")).toBe("demo");
  });

  it("rejects unknown modes", () => {
    expect(() => resolveDataSourceMode("automatic")).toThrow(
      'VITE_DATA_SOURCE must be either "api" or "demo".',
    );
  });
});