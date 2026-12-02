"use client";

import { useState } from "react";
import {
  CartesianGrid,
  Bar,
  BarChart,
  ResponsiveContainer,
  XAxis,
  YAxis,
  Tooltip,
} from "recharts";
import {
  Metric,
  Notice,
  number,
  PageIntro,
  Section,
  percent,
} from "@/components/ui/primitives";
import { useResource } from "@/hooks/useResource";
import { api } from "@/lib/api/endpoints";
import type { Row } from "@/types/analysis";
import { showcase } from "@/lib/evidence/mode";
import snapshot from "@/lib/evidence/snapshot.json";

const names: Record<string, string> = {
  original_baseline: "YOLO11n original",
  calibrated_baseline: "YOLO11n calibrated",
  higher_resolution_baseline: "YOLO11n high-res",
  yolo11s_validation: "YOLO11s",
  original: "YOLO11n original",
  selected: "YOLO11n calibrated",
  brightness: "Reduced brightness",
  clean: "Clean",
  blur: "Blur",
};
const display = (value: unknown) =>
  names[String(value)] ?? String(value ?? "—");
const tabs = [
  "Architecture",
  "Calibration",
  "Generalization",
  "Robustness",
  "Runtime",
] as const;
type Column = [string, string, ((value: Row[string]) => string)?];

function Table({
  rows,
  columns,
}: {
  rows: Row[] | null | undefined;
  columns: Column[];
}) {
  if (!rows?.length)
    return <Notice>These measurements are unavailable.</Notice>;
  return (
    <div className="table-wrap" role="region" aria-label="Benchmark results" tabIndex={0}>
      <table>
        <thead>
          <tr>
            {columns.map(([label]) => (
              <th scope="col" key={label}>
                {label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, index) => (
            <tr key={index}>
              {columns.map(([label, key, format]) => (
                <td key={label}>
                  {(format ?? ((value) => number(value, 4)))(row[key])}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
const mib = (value: Row[string]) =>
  value == null || value === ""
    ? "—"
    : `${number(Number(value) / 1048576, 1)} MiB`;

export function LabWorkspace() {
  const [tab, setTab] = useState<(typeof tabs)[number]>("Architecture");
  const [latency, setLatency] = useState<"total_p50_ms" | "total_p95_ms">(
    "total_p50_ms",
  );
  const [retry, setRetry] = useState(0);
  return (
    <>
      <PageIntro eyebrow="Historical evaluation" title="Model Performance Lab">
        Inspect model selection, calibration, and runtime experiments recorded
        during development.
      </PageIntro>
      {showcase && <p>Recorded benchmarks · Evidence schema {snapshot.schema_version} · {snapshot.generated_on}. <a href={`https://github.com/Phonochron/Avilunex/tree/${snapshot.source_commit}/reports`}>Source reports</a></p>}
      <div className="lab-nav tabs" aria-label="Benchmark view">
        {tabs.map((value) => (
          <button
            key={value}
            aria-pressed={tab === value}
            onClick={() => setTab(value)}
          >
            {value}
          </button>
        ))}
      </div>
      <Evidence
        key={retry}
        tab={tab}
        latency={latency}
        setLatency={setLatency}
        retry={() => setRetry((value) => value + 1)}
      />
    </>
  );
}

function Evidence({
  tab,
  latency,
  setLatency,
  retry,
}: {
  tab: (typeof tabs)[number];
  latency: "total_p50_ms" | "total_p95_ms";
  setLatency: (value: "total_p50_ms" | "total_p95_ms") => void;
  retry: () => void;
}) {
  const live = useResource(api.benchmarks, !showcase);
  const evidence = showcase ? { data: snapshot.benchmarks, error: undefined } : live;
  if (!evidence) return <Notice>Loading historical benchmark reports…</Notice>;
  if (!evidence.data)
    return (
      <Notice tone="error">
        {evidence.error} <button onClick={retry}>Retry</button>
      </Notice>
    );
  const { phase2, phase3, phase6 } = evidence.data;
  const thresholds = phase3.thresholds;
  const operating = [
    thresholds?.find(
      (row) => Number(row.confidence) === 0.25 && Number(row.nms_iou) === 0.7,
    ),
    thresholds?.find(
      (row) => Number(row.confidence) === 0.45 && Number(row.nms_iou) === 0.5,
    ),
  ];
  const comparison = phase3.comparison?.map<Row>((row) => {
    const settings =
      row.model === "original_baseline"
        ? operating[0]
        : row.model === "calibrated_baseline"
          ? operating[1]
          : undefined;
    const clean = phase3.robustness?.find(
      (measurement) => measurement.model === row.model && measurement.perturbation === "clean",
    );
    return {
      ...row,
      precision: settings?.precision ?? null,
      recall: settings?.recall ?? null,
      rmse: clean?.rmse ?? settings?.rmse ?? null,
      bias: clean?.bias ?? settings?.bias ?? null,
    };
  });
  const chosen = comparison?.find((row) => row.model === "calibrated_baseline");
  const larger = comparison?.find((row) => row.model === "yolo11s_validation");
  const performance = phase6.runtime?.map<Row>((row) => ({
    ...row,
    profile: `${row.backend === "pytorch" ? "PyTorch" : "ONNX"} ${row.device === "cpu" ? "CPU" : "CUDA"}`,
  }));
  return (
    <>
      {tab === "Architecture" && (
        <Section title="Architecture comparison · validation">
          <Table
            rows={comparison}
            columns={[
              ["Candidate", "model", display],
              ["AP50", "map50"],
              ["AP50–95", "map50_95"],
              ["Precision", "precision"],
              ["Recall", "recall"],
              ["Fixed F1", "fixed_point_f1"],
              ["Count MAE", "mae"],
              ["RMSE", "rmse"],
              ["Signed bias", "bias"],
              ["CPU P95 ms", "cpu_pipeline_p95_ms"],
              ["GPU P95 ms", "gpu_pipeline_p95_ms"],
              ["Artifact size", "checkpoint_bytes", mib],
              ["Weighted score", "weighted_score"],
            ]}
          />
          <p className="muted">
            Phase 3 weighted score: calibrated YOLO11n{" "}
            {number(chosen?.weighted_score, 4)}, YOLO11s{" "}
            {number(larger?.weighted_score, 4)}. The selected model balances
            counting error, accuracy, latency, robustness, and size. YOLO11s
            recorded the higher AP.
          </p>
          <p className="muted">
            Phase 2 used a different evaluation protocol. Its earlier validation
            AP50–95 was {number(phase2.detection?.map50_95, 4)}. Phase 3
            comparisons used one training seed.
          </p>
        </Section>
      )}
      {tab === "Calibration" && (
        <Section title="Threshold sweep · validation">
          <p className="muted">
            The original confidence/NMS pair was 0.25 / 0.70. The frozen
            calibrated operating point is 0.45 / 0.50.
          </p>
          <Table
            rows={thresholds}
            columns={[
              ["Confidence", "confidence"],
              ["NMS IoU", "nms_iou"],
              ["Count MAE", "mae"],
              ["RMSE", "rmse"],
              ["Signed bias", "bias"],
              ["Precision", "precision"],
              ["Recall", "recall"],
              ["Fixed F1", "f1"],
            ]}
          />
        </Section>
      )}
      {tab === "Generalization" && (
        <Section title="Validation and held-out test">
          <Table
            rows={phase3.generalization}
            columns={[
              ["Split", "split", display],
              ["Operating point", "model", display],
              ["AP50", "map50"],
              ["AP50–95", "map50_95"],
              ["Fixed precision", "precision"],
              ["Fixed recall", "recall"],
              ["Fixed F1", "f1"],
              ["Count MAE", "mae"],
              ["RMSE", "rmse"],
              ["Signed bias", "bias"],
            ]}
          />
          <p className="muted">
            AP uses the standard detection protocol. Fixed precision, recall and
            F1 use the operating point. Held-out test AP falls and count MAE
            rises relative to validation.
          </p>
        </Section>
      )}
      {tab === "Robustness" && (
        <Section title="Controlled perturbations · validation">
          <Table
            rows={phase3.robustness}
            columns={[
              ["Candidate", "model", display],
              ["Condition", "perturbation", display],
              ["Images", "images"],
              ["Count MAE", "mae"],
              ["MAE change", "mae_delta"],
              ["Fixed F1", "fixed_point_f1"],
            ]}
          />
          <p className="muted">
            Reduced brightness and blur are controlled image perturbations.
            Field video counting accuracy is unevaluated.
          </p>
        </Section>
      )}
      {tab === "Runtime" && (
        <>
          <div className="metric-strip">
            <Metric
              label="Exact-count parity"
              note="ONNX CPU against the PyTorch reference"
            >
              {percent(phase6.parity?.count_difference.exact_accuracy, 2)}
            </Metric>
            <Metric label="Mean absolute count delta">
              {number(phase6.parity?.count_difference.mae, 4)}
            </Metric>
            <Metric label="Approved profiles">
              {phase6.selection
                ? `${phase6.selection.profiles.cpu.toUpperCase()} CPU · ${phase6.selection.profiles.cuda === "pytorch" ? "PyTorch" : phase6.selection.profiles.cuda} CUDA`
                : "—"}
            </Metric>
          </div>
          <Section title="End-to-end image latency">
            <div className="tabs">
              <button
                aria-pressed={latency === "total_p50_ms"}
                onClick={() => setLatency("total_p50_ms")}
              >
                Median
              </button>
              <button
                aria-pressed={latency === "total_p95_ms"}
                onClick={() => setLatency("total_p95_ms")}
              >
                P95
              </button>
            </div>
            {performance && (
              <div className="chart">
                <ResponsiveContainer
                  width="100%"
                  height="100%"
                  minWidth={1}
                  minHeight={1}
                >
                  <BarChart
                    data={performance.map((row) => ({
                      ...row,
                      value: Number(row[latency]),
                    }))}
                    layout="vertical"
                    margin={{ right: 20 }}
                  >
                    <CartesianGrid horizontal={false} stroke="var(--border)" />
                    <XAxis type="number" unit=" ms" stroke="var(--muted)" />
                    <YAxis
                      type="category"
                      dataKey="profile"
                      width={105}
                      stroke="var(--muted)"
                      tick={{ fontSize: 11 }}
                    />
                    <Tooltip
                      formatter={(value) => `${number(value)} ms`}
                      contentStyle={{
                        background: "var(--surface)",
                        border: "1px solid var(--border)",
                      }}
                    />
                    <Bar
                      dataKey="value"
                      name={latency === "total_p50_ms" ? "Median" : "P95"}
                      fill="var(--accent)"
                      isAnimationActive={false}
                    />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            )}
            <Table
              rows={performance}
              columns={[
                ["Runtime", "profile", display],
                ["Median ms", "total_p50_ms"],
                ["P95 ms", "total_p95_ms"],
                ["Peak RSS", "rss_peak_sampled_bytes", mib],
                ["Peak allocated VRAM", "gpu_peak_allocated_bytes", mib],
              ]}
            />
            <p className="muted">
              Measurements use a local batch-one workload. ONNX CUDA is a
              benchmarked candidate. Runtime count parity measures agreement
              between backends.
            </p>
          </Section>
        </>
      )}
      <Notice>
        Historical experiments only. mAP evaluates detection quality. Count MAE
        is the mean absolute error in visible detections.
      </Notice>
    </>
  );
}
