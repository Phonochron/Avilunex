"use client";

import { ScanSearch } from "lucide-react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useCallback, useEffect, useRef, useState } from "react";
import { GridExplorer } from "@/components/analytics/grid";
import { useConnection } from "@/components/layout/shell";
import { FileInput } from "@/components/upload/file-input";
import {
  Metric,
  Notice,
  number,
  PageIntro,
  percent,
  Section,
} from "@/components/ui/primitives";
import { Downloads, Viewer } from "@/components/visualization/viewer";
import { remember, useObjectUrl } from "@/hooks/session";
import { useResource } from "@/hooks/useResource";
import { api, uploadIssue } from "@/lib/api/endpoints";
import { errorMessage } from "@/lib/api/errors";
import type { ImageResult } from "@/types/analysis";

export function ImageWorkspace() {
  const { backend } = useConnection();
  const id = useSearchParams().get("job");
  const [file, setFile] = useState<File | null>(null);
  const [replaced, setReplaced] = useState(false);
  const [latest, setLatest] = useState<ImageResult | null>(null);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const current = useRef<AbortController | null>(null);
  useEffect(() => () => current.current?.abort(), []);
  const preview = useObjectUrl(file);
  const load = useCallback(
    (signal: AbortSignal) => api.imageResult(id!, signal),
    [id],
  );
  const saved = useResource(load, Boolean(id && !replaced));
  const result = latest ?? saved?.data;
  const limit = backend.model?.limits?.max_image_bytes ?? 10_000_000;

  function select(value: File | null) {
    current.current?.abort();
    current.current = null;
    setBusy(false);
    setReplaced(true);
    setLatest(null);
    const invalid = value ? uploadIssue(value, "image", limit) : null;
    setMessage(invalid ?? "");
    setFile(invalid ? null : value);
  }
  async function analyze() {
    if (!file || current.current) return;
    const request = new AbortController();
    current.current = request;
    setMessage("");
    setBusy(true);
    try {
      const value = await api.image(file, request.signal);
      if (!request.signal.aborted) {
        setLatest(value);
        remember(value.job_id, "image");
      }
    } catch (error) {
      if (!request.signal.aborted) setMessage(errorMessage(error));
    } finally {
      if (current.current === request) {
        current.current = null;
        setBusy(false);
      }
    }
  }
  return (
    <>
      <PageIntro eyebrow="Still image analysis" title="Image Intelligence">
        Inspect visible detections, confidence, and the distribution of birds
        within one frame.
      </PageIntro>
      <div className="analysis-layout">
        <section className="panel analysis-main">
          <div className="section-head">
            <h2>Image input</h2>
            {result && <span className="tag">Analysis complete</span>}
          </div>
          <FileInput mode="image" file={file} select={select} limit={limit} />
          <div className="tool-row actions">
            <button
              className="primary"
              disabled={!file || busy || backend.status !== "ready"}
              onClick={() => void analyze()}
            >
              <ScanSearch size={17} />
              {busy ? "Analyzing…" : "Analyze image"}
            </button>
            {busy && (
              <button
                onClick={() => {
                  current.current?.abort();
                  current.current = null;
                  setBusy(false);
                  setMessage("Request cancelled.");
                }}
              >
                Cancel request
              </button>
            )}
          </div>
          {busy && (
            <Notice>
              Uploading and analyzing the image. The API does not report a
              percentage for image inference.
            </Notice>
          )}
          {message && <Notice tone="error">{message}</Notice>}
          {saved?.error && <Notice tone="error">{saved.error}</Notice>}
          <Viewer
            key={file ? `${file.name}-${file.lastModified}` : (id ?? "empty")}
            original={preview}
            artifacts={result?.artifact_urls}
            detections={
              result?.exif_orientation === 1
                ? result.detections
                : undefined
            }
          />
          {result && (
            <Downloads
              files={{
                "Analysis JSON": `/api/v1/jobs/${result.job_id}/artifacts/analysis.json`,
                ...Object.fromEntries(
                  Object.entries(result.artifact_urls).map(([name, ref]) => [
                    name.replace(".jpg", "").replaceAll("_", " "),
                    ref,
                  ]),
                ),
              }}
            />
          )}
        </section>
        <Section title="Detection summary">
          {result ? (
            <>
              <div className="metric">
                <span>Visible detections</span>
                <strong>{result.counting.visible_count}</strong>
              </div>
              <dl className="definition">
                <div>
                  <dt>Mean confidence</dt>
                  <dd>{percent(result.counting.mean_confidence)}</dd>
                </div>
                <div>
                  <dt>Confidence range</dt>
                  <dd>
                    {percent(result.counting.min_confidence)} –{" "}
                    {percent(result.counting.max_confidence)}
                  </dd>
                </div>
                <div>
                  <dt>Original dimensions</dt>
                  <dd>
                    {result.image.width} × {result.image.height}
                  </dd>
                </div>
                <div>
                  <dt>Runtime</dt>
                  <dd>
                    {result.backend ?? "—"} · {result.device}
                  </dd>
                </div>
                <div>
                  <dt>Model</dt>
                  <dd>{result.model_id}</dd>
                </div>
                <div>
                  <dt>Inference / total</dt>
                  <dd>
                    {number(result.durations_ms.inference)} /{" "}
                    {number(result.durations_ms.total)} ms
                  </dd>
                </div>
                <div>
                  <dt>Density peak / mass</dt>
                  <dd>
                    {number(result.density.peak, 4)} /{" "}
                    {number(result.density.mass)}
                  </dd>
                </div>
              </dl>
              {(result.counting.possible_truncation ||
                result.warnings.length > 0) && (
                <Notice tone="warning">
                  {result.warnings.join(" · ") ||
                    "The detection cap was reached; counts may be truncated."}
                </Notice>
              )}
              <Link
                className="button"
                href={`/workspace/spatial?job=${result.job_id}&kind=image`}
              >
                Explore spatial result
              </Link>
            </>
          ) : (
            <p className="muted">Run an analysis to see model output here.</p>
          )}
        </Section>
      </div>
      {result && (
        <>
          <Section title="Spatial grid">
            <GridExplorer
              grid={result.grid}
              concentration={result.concentration}
            />
          </Section>
          <Section title="Detection records">
            <details>
              <summary>
                Inspect {result.detections.length} detection records
              </summary>
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Class</th>
                      <th>Confidence</th>
                      <th>Original bounds (px)</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.detections.map((box, index) => (
                      <tr key={index}>
                        <td>{box.class_name}</td>
                        <td>{percent(box.confidence)}</td>
                        <td>
                          {box.xyxy.map((value) => number(value, 1)).join(", ")}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </details>
            <Metric
              label="Interpretation"
              note="Image-space detections reflect visible birds."
            >
              Visible flock only
            </Metric>
          </Section>
        </>
      )}
    </>
  );
}
