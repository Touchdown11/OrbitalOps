import { useId } from "react";

type Sample = {
  time: number;
  value: number;
};

type TelemetryChartProps = {
  title: string;
  unit: string;
  samples: Sample[];
};

export default function TelemetryChart({
  title,
  unit,
  samples,
}: TelemetryChartProps) {
  const descriptionId = useId();

  if (samples.length === 0) {
    return (
      <section className="chart-card">
        <h2>{title}</h2>
        <p>No samples available.</p>
      </section>
    );
  }

  const width = 640;
  const height = 260;

  const left = 72;
  const right = 24;
  const top = 24;
  const bottom = 52;

  const plotWidth = width - left - right;
  const plotHeight = height - top - bottom;

  const firstTime = samples[0]!.time;
  const lastTime = samples[samples.length - 1]!.time;

  // A single timestamp still needs a nonzero plotting range.
  const timeSpan = Math.max(lastTime - firstTime, 1);

  let minimum = samples[0]!.value;
  let maximum = minimum;

  for (const sample of samples) {
    minimum = Math.min(minimum, sample.value);
    maximum = Math.max(maximum, sample.value);
  }

  // Padding also handles constant-value recordings.
  const padding = Math.max((maximum - minimum) * 0.1, 0.1);
  const lowerBound = minimum - padding;
  const upperBound = maximum + padding;

  function x(time: number) {
    return left + ((time - firstTime) / timeSpan) * plotWidth;
  }

  function y(value: number) {
    return (
      top +
      ((upperBound - value) / (upperBound - lowerBound)) * plotHeight
    );
  }

  const points = samples
    .map((sample) => `${x(sample.time)},${y(sample.value)}`)
    .join(" ");

  const ticks = [
    upperBound,
    (upperBound + lowerBound) / 2,
    lowerBound,
  ];

  const description =
    `${samples.length} recorded samples. ` +
    `Simulated time ${firstTime} to ${lastTime} seconds. ` +
    `Minimum ${minimum.toFixed(1)} ${unit}; ` +
    `maximum ${maximum.toFixed(1)} ${unit}. ` +
    "The vertical axis is automatically scaled.";

  return (
    <section className="chart-card">
      <h2>{title}</h2>

      <svg
        viewBox={`0 0 ${width} ${height}`}
        role="img"
        aria-label={title}
        aria-describedby={descriptionId}
      >
        <desc id={descriptionId}>{description}</desc>

        {ticks.map((tick, index) => (
          <g key={index}>
            <line
              x1={left}
              y1={y(tick)}
              x2={width - right}
              y2={y(tick)}
              className="chart-grid"
            />
            <text
              x={left - 10}
              y={y(tick) + 4}
              textAnchor="end"
              className="chart-label"
            >
              {tick.toFixed(1)}
            </text>
          </g>
        ))}

        <polyline points={points} className="chart-line" />

        {samples.length === 1 && (
          <circle
            cx={x(firstTime)}
            cy={y(samples[0]!.value)}
            r={4}
            className="chart-point"
          />
        )}

        <text
          x={left}
          y={height - 25}
          className="chart-label"
        >
          {firstTime}s
        </text>

        {lastTime !== firstTime && (
          <text
            x={width - right}
            y={height - 25}
            textAnchor="end"
            className="chart-label"
          >
            {lastTime}s
          </text>
        )}

        <text
          x={left + plotWidth / 2}
          y={height - 5}
          textAnchor="middle"
          className="chart-label"
        >
          Simulated time (seconds)
        </text>

        <text x={left} y={14} className="chart-label">
          {unit}
        </text>
      </svg>

      <p className="metric-note">
        Recorded samples · Automatically scaled vertical axis
      </p>
    </section>
  );
}