export type DataSourceMode = "api" | "demo";

export function resolveDataSourceMode(
  value: string | undefined,
): DataSourceMode {
  if (value === undefined || value === "api") {
    return "api";
  }

  if (value === "demo") {
    return "demo";
  }

  throw new Error(
    'VITE_DATA_SOURCE must be either "api" or "demo".',
  );
}

export const dataSourceMode = resolveDataSourceMode(
  import.meta.env.VITE_DATA_SOURCE,
);

export const recordingUrl =
  dataSourceMode === "demo"
    ? "/demo/recording.json"
    : "/api/recordings/latest";