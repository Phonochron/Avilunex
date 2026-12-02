"use client";

import Link from "next/link";
import { ArrowUpRight, Aperture, Video } from "lucide-react";
import { useConnection } from "@/components/layout/shell";
import {
  Metric,
  Notice,
  number,
  PageIntro,
  percent,
  Section,
} from "@/components/ui/primitives";
import { useRecent } from "@/hooks/session";
import { useResource } from "@/hooks/useResource";
import { api } from "@/lib/api/endpoints";
import { Recorded } from "@/features/showcase/recorded";
import { showcase } from "@/lib/evidence/mode";

export default function Page() {
  return showcase ? <Recorded page="overview" /> : <LocalOverview />;
}

function LocalOverview() {
  const { backend } = useConnection();
  const evidence = useResource(api.benchmarks);
  const recent = useRecent();
  const runtime = backend.model;
  const phase6 = evidence?.data?.phase6;
  const cpu = phase6?.runtime?.find(
    (v) => v.backend === "onnx" && v.device === "cpu",
  );
  return (
    <>
      <PageIntro eyebrow="Poultry intelligence workspace" title="Overview">
        Analyze local media, inspect where detections occur, and review the
        evidence behind the selected model.
      </PageIntro>
      {backend.status === "offline" && (
        <Notice tone="warning">
          The API is offline. Start the local service to run analysis or load
          historical reports.
        </Notice>
      )}
      <div className="metric-strip">
        <Metric label="Backend status">
          {backend.status === "ready"
            ? "Ready"
            : backend.status === "waiting"
              ? "Model unavailable"
              : backend.status === "offline"
                ? "Offline"
                : "Checking…"}
        </Metric>
        <Metric label="Execution profile">
          {runtime
            ? `${runtime.backend.toUpperCase()} · ${runtime.device}`
            : "—"}
        </Metric>
        <Metric label="ONNX CPU median" note="Historical image benchmark">
          {cpu ? `${number(cpu.total_p50_ms)} ms` : "—"}
        </Metric>
        <Metric label="Count parity" note="Historical validation comparison">
          {percent(phase6?.parity?.count_difference.exact_accuracy, 2)}
        </Metric>
      </div>
      <div className="two-columns">
        <Link href="/workspace/image" className="entry-link">
          <Aperture size={26} />
          <div>
            <h2>Image Intelligence</h2>
            <p>Detect and count visible chickens in one frame.</p>
          </div>
          <ArrowUpRight size={19} />
        </Link>
        <Link href="/workspace/video" className="entry-link">
          <Video size={26} />
          <div>
            <h2>Video Intelligence</h2>
            <p>Analyze a recording and inspect changes over time.</p>
          </div>
          <ArrowUpRight size={19} />
        </Link>
      </div>
      <div className="two-columns">
        <Section title="Current model">
          <dl className="definition">
            <div>
              <dt>Model</dt>
              <dd>{runtime?.model_id ?? "Unavailable"}</dd>
            </div>
            <div>
              <dt>Provider</dt>
              <dd>{runtime?.provider ?? "Unavailable"}</dd>
            </div>
            <div>
              <dt>API round trip</dt>
              <dd>
                {backend.latency == null
                  ? "—"
                  : `${number(backend.latency)} ms`}
              </dd>
            </div>
          </dl>
          <Link className="button" href="/workspace/system">
            Inspect system
          </Link>
        </Section>
        <Section title="Recent references">
          {recent.length ? (
            <ul className="results-list">
              {recent.map((item) => (
                <li key={item.id}>
                  <Link href={`/workspace/${item.kind}?job=${item.id}`}>
                    {item.kind === "image" ? "Image" : "Video"} ·{" "}
                    {item.id.slice(0, 8)} <ArrowUpRight size={14} />
                  </Link>
                </li>
              ))}
            </ul>
          ) : (
            <p className="muted">
              Your browser will keep a small list of job references after you
              submit media.
            </p>
          )}
          <p className="muted">
            References are local to this browser. The service can expire the
            artifacts.
          </p>
        </Section>
      </div>
    </>
  );
}
