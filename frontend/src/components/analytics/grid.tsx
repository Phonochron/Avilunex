"use client";

import { useState } from "react";
import { number, percent } from "@/components/ui/primitives";
import type { Concentration, Grid } from "@/types/analysis";

export function GridExplorer({
  grid,
  concentration,
}: {
  grid: Grid;
  concentration?: Concentration;
}) {
  const [selection, setSelection] = useState<[number, number]>([0, 0]);
  const [row, column] = selection;
  const count = grid.counts[row]?.[column] ?? 0;
  return (
    <div className="grid-explorer">
      <div
        className="cells"
        aria-label="Detection grid"
        style={{
          gridTemplateColumns: `repeat(${grid.columns}, minmax(0, 1fr))`,
        }}
      >
        {grid.counts.flatMap((values, y) =>
          values.map((n, x) => (
            <button
              type="button"
              key={`${y}-${x}`}
              aria-label={`Row ${y + 1}, column ${x + 1}: ${n} detections`}
              aria-pressed={row === y && column === x}
              onClick={() => setSelection([y, x])}
              style={{
                background: `color-mix(in srgb, var(--accent) ${grid.peak_count ? 12 + (36 * n) / grid.peak_count : 0}%, var(--surface))`,
              }}
            >
              <strong>{n}</strong>
              <small>
                R{y + 1} C{x + 1}
              </small>
            </button>
          )),
        )}
      </div>
      <dl className="definition">
        <div>
          <dt>Selected cell</dt>
          <dd>
            R{row + 1} C{column + 1} · {count} ·{" "}
            {percent(grid.total ? count / grid.total : null)}
          </dd>
        </div>
        <div>
          <dt>Peak zones</dt>
          <dd>
            {grid.peak_zones
              .map(([y, x]) => `R${y + 1} C${x + 1}`)
              .join(", ") || "None"}
          </dd>
        </div>
        <div>
          <dt>Occupied zones</dt>
          <dd>{percent(grid.occupied_ratio)}</dd>
        </div>
        <div>
          <dt>Peak share</dt>
          <dd>{percent(grid.peak_share)}</dd>
        </div>
        <div>
          <dt>Concentration index</dt>
          <dd>
            {concentration?.status === "OK"
              ? number(concentration.index, 3)
              : "Insufficient data"}
          </dd>
        </div>
      </dl>
    </div>
  );
}
