"use client";

import { Recorded } from "@/features/showcase/recorded";
import { showcase } from "@/lib/evidence/mode";

import { RefreshCw } from "lucide-react";
import { useConnection } from "@/components/layout/shell";
import {
  Metric,
  Notice,
  number,
  PageIntro,
  Section,
} from "@/components/ui/primitives";
import packageInfo from "../../../../package.json";

const limitNames: Record<string, string> = {
  max_image_bytes: "Image bytes",
  max_video_bytes: "Video bytes",
  max_pixels: "Decoded pixels",
  max_video_seconds: "Source seconds",
  max_frames: "Decoded frames",
  max_samples: "Analyzed samples",
  max_job_seconds: "Job seconds",
  queue_capacity: "Waiting video jobs",
};

export default function Page() {
  return showcase ? <Recorded page="system" /> : <LocalSystem />;
}

function LocalSystem() {
  const { backend, refresh } = useConnection();
  const model = backend.model;
  const health = backend.status === "ready" || backend.status === "waiting";
  return (
    <>
      <PageIntro eyebrow="Service diagnostics" title="System Status">
        Inspect the live local API, model readiness, and active inference
        configuration.
      </PageIntro>
      <button onClick={refresh}>
        <RefreshCw size={16} />
        Refresh status
      </button>
      <div className="metric-strip">
        <Metric label="API connection">
          {backend.status === "checking"
            ? "Checking…"
            : health
              ? "Connected"
              : "Offline"}
        </Metric>
        <Metric label="Model readiness">
          {backend.status === "ready" ? "Ready" : "Unavailable"}
        </Metric>
        <Metric label="Health round trip" note="Browser to API and back">
          {backend.latency != null ? `${number(backend.latency)} ms` : "—"}
        </Metric>
        <Metric label="Dashboard version">{packageInfo.version}</Metric>
      </div>
      {!model && (
        <Notice tone="warning">
          Model details are available when the local inference service is ready.
        </Notice>
      )}
      <div className="two-columns">
        <Section title="Inference service">
          <dl className="definition">
            <div>
              <dt>Runtime / device</dt>
              <dd>{model ? `${model.backend} · ${model.device}` : "—"}</dd>
            </div>
            <div>
              <dt>Execution provider</dt>
              <dd>{model?.provider ?? "—"}</dd>
            </div>
            <div>
              <dt>Model ID</dt>
              <dd>{model?.model_id ?? "—"}</dd>
            </div>
            <div>
              <dt>Input / precision</dt>
              <dd>
                {model
                  ? `${model.inference.imgsz} px · ${model.inference.half ? "FP16" : "FP32"}`
                  : "—"}
              </dd>
            </div>
            <div>
              <dt>Confidence / NMS / cap</dt>
              <dd>
                {model
                  ? `${model.inference.conf} / ${model.inference.iou} / ${model.inference.max_det}`
                  : "—"}
              </dd>
            </div>
            <div>
              <dt>Backend / API version</dt>
              <dd>
                {model?.app_version ?? "—"} / {model?.api_version ?? "—"}
              </dd>
            </div>
            <div>
              <dt>Browser playback encoder</dt>
              <dd>
                {model
                  ? model.browser_playback
                    ? "FFmpeg found"
                    : "Unavailable"
                  : "—"}
              </dd>
            </div>
          </dl>
          <p className="muted">Checkpoint SHA-256</p>
          <code className="hash">
            {model?.checkpoint_sha256 ?? "Unavailable"}
          </code>
        </Section>
        <Section title="Resource limits">
          {model?.limits ? (
            <dl className="definition">
              {Object.entries(model.limits).map(([key, value]) => (
                <div key={key}>
                  <dt>{limitNames[key] ?? key}</dt>
                  <dd>{number(value, 0)}</dd>
                </div>
              ))}
            </dl>
          ) : (
            <p className="muted">
              The service has not provided resource limits.
            </p>
          )}
          <p className="muted">
            Live resource utilization and queue depth are unavailable.
          </p>
        </Section>
      </div>
    </>
  );
}
