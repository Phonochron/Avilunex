"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useCallback, useState } from "react";
import { GridExplorer } from "@/components/analytics/grid";
import { Timeline } from "@/components/charts/timeline";
import { Notice, number, PageIntro, Section } from "@/components/ui/primitives";
import { safeArtifact } from "@/components/visualization/viewer";
import { useRecent } from "@/hooks/session";
import { useResource } from "@/hooks/useResource";
import { api } from "@/lib/api/endpoints";
import type { ImageResult, VideoResult } from "@/types/analysis";

export function SpatialWorkspace() {
  const params = useSearchParams();
  const recent = useRecent();
  const [manual, setManual] = useState<string>();
  const [frameIndex, selectFrame] = useState<number>();
  const [missingImage, setMissingImage] = useState<string>();
  const selected =
    manual ??
    (params.get("job")
      ? `${params.get("kind") === "video" ? "video" : "image"}:${params.get("job")}`
      : "");
  const [kind, id] = selected.split(":");
  const load = useCallback(
    (signal: AbortSignal): Promise<ImageResult | VideoResult> =>
      kind === "video"
        ? api.videoResult(id, signal)
        : api.imageResult(id, signal),
    [id, kind],
  );
  const analysis = useResource(load, Boolean(id));
  const value = analysis?.data;
  const image = value && kind === "image" ? (value as ImageResult) : undefined;
  const video = value && kind === "video" ? (value as VideoResult) : undefined;
  const frameRef = video?.artifact_urls?.frame_analytics;
  const loadFrames = useCallback(
    (signal: AbortSignal) => api.frames(frameRef!, signal),
    [frameRef],
  );
  const frameState = useResource(loadFrames, Boolean(frameRef));
  const frames = frameState?.data?.filter((row) => row.status === "OK") ?? [];
  const frame =
    frames.find((row) => row.frame_index === frameIndex) ?? frames[0];
  const grid = image?.grid ?? frame?.grid;
  const density = safeArtifact(image?.artifact_urls?.["density_overlay.jpg"]);
  return (
    <>
      <PageIntro eyebrow="Image-space distributions" title="Spatial Analytics">
        Explore regions of an existing analysis. Select a result and inspect the
        distribution without running inference again.
      </PageIntro>
      <Section title="Analysis source">
        <label>
          Saved result{" "}
          <select
            value={selected}
            onChange={(event) => {
              setManual(event.target.value);
              selectFrame(undefined);
            }}
          >
            <option value="">Select an analysis</option>
            {selected &&
              !recent.some(
                (item) => `${item.kind}:${item.id}` === selected,
              ) && (
                <option value={selected}>
                  {kind} · {id?.slice(0, 8)}
                </option>
              )}
            {recent.map((item) => (
              <option key={item.id} value={`${item.kind}:${item.id}`}>
                {item.kind} · {item.id.slice(0, 8)} ·{" "}
                {new Date(item.time).toLocaleDateString()}
              </option>
            ))}
          </select>
        </label>
        {!selected && (
          <p className="muted">
            Choose a local reference, or run{" "}
            <Link href="/workspace/image">image analysis</Link> or{" "}
            <Link href="/workspace/video">video analysis</Link>.
          </p>
        )}
        {id && !analysis && <Notice>Retrieving the analysis…</Notice>}
        {analysis?.error && (
          <Notice tone="error">
            {analysis.error} Expired jobs can be replaced with a new analysis.
          </Notice>
        )}
        {frameState?.error && <Notice tone="error">{frameState.error}</Notice>}
        {video && frameRef && !frameState && (
          <Notice>Loading sampled spatial records…</Notice>
        )}
        {video && frames.length > 0 && (
          <label>
            Source timestamp{" "}
            <select
              value={frame?.frame_index}
              onChange={(event) => selectFrame(Number(event.target.value))}
            >
              {frames.map((row) => (
                <option key={row.frame_index} value={row.frame_index}>
                  {number(row.timestamp_seconds, 3)} s · frame {row.frame_index}
                </option>
              ))}
            </select>
          </label>
        )}
        {video && !frameRef && (
          <Notice>There are no frame analytics for this job.</Notice>
        )}
      </Section>
      {grid && (
        <div className="analysis-layout">
          <Section title="Spatial distribution">
            <GridExplorer
              key={selected}
              grid={grid}
              concentration={image?.concentration ?? frame?.concentration}
            />
            {frame && (
              <p className="muted">
                Distribution change since previous sample:{" "}
                {number(frame.distribution_change, 3)}
              </p>
            )}
          </Section>
          <Section title="Relative density">
            {density && missingImage !== density ? (
              // eslint-disable-next-line @next/next/no-img-element -- API image overlay is already generated.
              <img
                className="density-preview"
                src={density}
                alt="Relative density overlay"
                onError={() => setMissingImage(density)}
              />
            ) : (
              <p className="muted">
                {frame
                  ? "Video records provide density statistics. The grid shows counts per region."
                  : "No density overlay is available."}
              </p>
            )}
            {(image || frame?.density) && (
              <p>
                Map mass{" "}
                {number(image?.density.mass ?? frame?.density?.mass, 3)} · peak{" "}
                {number(image?.density.peak ?? frame?.density?.peak, 4)}
              </p>
            )}
          </Section>
        </div>
      )}
      {frames.length > 0 && (
        <Section title="Spatial change timeline">
          <Timeline frames={frames} spatial />
        </Section>
      )}
      <Notice>
        Counts cover visible detections. Camera perspective affects image-space
        density and concentration. These indicators have no physical area
        calibration or welfare classification.
      </Notice>
    </>
  );
}
