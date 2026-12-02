"use client";

import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import snapshot from "@/lib/evidence/snapshot.json";

const rows = snapshot.phase9a.map((record, index) => ({
  caseLabel: `Verification case ${index + 1}`,
  detections: record.detections,
  gridTotal: record.grid_total,
  samples: record.video_sample_frames,
}));

export function RecordedChart({ page }: { page: "image" | "video" | "spatial" }) {
  const video = page === "video";
  const spatial = page === "spatial";
  const metric = video ? "Sampled video frames" : "Visible detections";
  return (
    <>
      <div className="chart" aria-label={spatial ? "Recorded spatial grid count conservation" : metric}>
        <ResponsiveContainer width="100%" height="100%" minWidth={1} minHeight={1}>
          <BarChart data={rows}>
            <CartesianGrid vertical={false} stroke="var(--line)" />
            <XAxis dataKey="caseLabel" />
            <YAxis allowDecimals={false} />
            <Tooltip />
            <Legend />
            <Bar dataKey={video ? "samples" : "detections"} name={metric} fill="var(--accent)" isAnimationActive={false} />
            {spatial && <Bar dataKey="gridTotal" name="Sum across grid cells" fill="var(--blue)" isAnimationActive={false} />}
          </BarChart>
        </ResponsiveContainer>
      </div>
      {spatial && <p>Only grid totals are included in the published evidence. Cell-level density maps require recorded cell counts.</p>}
    </>
  );
}
