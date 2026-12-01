"use client";

import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { number } from "@/components/ui/primitives";
import type { Frame } from "@/types/analysis";

export function chartRows(frames: Frame[]) {
  return frames.map((frame) => ({
    seconds: frame.timestamp_seconds,
    observed: frame.status === "OK" ? frame.visible_count : null,
    rolling: frame.status === "OK" ? (frame.rolling_count ?? null) : null,
    concentration:
      frame.concentration?.status === "OK"
        ? (frame.concentration_index ?? null)
        : null,
    change: frame.status === "OK" ? (frame.distribution_change ?? null) : null,
  }));
}

export function Timeline({
  frames,
  spatial = false,
}: {
  frames: Frame[];
  spatial?: boolean;
}) {
  const rows = chartRows(frames);
  return (
    <>
      <div
        className="chart"
        aria-label={
          spatial
            ? "Spatial change and concentration over source time"
            : "Visible count over source time"
        }
      >
        <ResponsiveContainer
          width="100%"
          height="100%"
          minWidth={1}
          minHeight={1}
        >
          <LineChart data={rows} margin={{ left: -12, right: 14 }}>
            <CartesianGrid vertical={false} stroke="var(--border)" />
            <XAxis
              dataKey="seconds"
              type="number"
              domain={["dataMin", "dataMax"]}
              tickFormatter={(value) => `${number(value, 1)}s`}
              tick={{ fill: "var(--muted)", fontSize: 11 }}
            />
            <YAxis
              domain={spatial ? [0, 1] : [0, "auto"]}
              tick={{ fill: "var(--muted)", fontSize: 11 }}
            />
            <Tooltip
              labelFormatter={(value) => `Source time ${number(value, 2)}s`}
              contentStyle={{
                background: "var(--surface)",
                border: "1px solid var(--border)",
              }}
            />
            <Legend />
            <Line
              type="linear"
              dataKey={spatial ? "concentration" : "observed"}
              name={spatial ? "Concentration" : "Visible count"}
              stroke="var(--accent)"
              strokeWidth={2}
              dot={false}
              isAnimationActive={false}
            />
            <Line
              type="linear"
              dataKey={spatial ? "change" : "rolling"}
              name={spatial ? "Distribution change" : "Rolling mean"}
              stroke="var(--blue)"
              strokeDasharray="5 3"
              strokeWidth={2}
              dot={false}
              isAnimationActive={false}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
      <details>
        <summary>View data table</summary>
        <div className="table-wrap bounded">
          <table>
            <thead>
              <tr>
                <th>Source time</th>
                {spatial ? (
                  <>
                    <th>Concentration</th>
                    <th>Distribution change</th>
                  </>
                ) : (
                  <>
                    <th>Visible count</th>
                    <th>Rolling mean</th>
                  </>
                )}
              </tr>
            </thead>
            <tbody>
              {rows.map((row, i) => (
                <tr key={i}>
                  <td>{number(row.seconds, 3)} s</td>
                  <td>
                    {number(spatial ? row.concentration : row.observed, 3)}
                  </td>
                  <td>{number(spatial ? row.change : row.rolling, 3)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </details>
    </>
  );
}
