"use client";

import { Film, Play } from "lucide-react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useCallback, useEffect, useRef, useState } from "react";
import { Timeline } from "@/components/charts/timeline";
import { useConnection } from "@/components/layout/shell";
import { FileInput } from "@/components/upload/file-input";
import {
  Metric,
  Notice,
  number,
  PageIntro,
  Section,
} from "@/components/ui/primitives";
import { Downloads, safeArtifact } from "@/components/visualization/viewer";
import { remember, useObjectUrl, useRecent } from "@/hooks/session";
import { useJob } from "@/hooks/useJob";
import { useResource } from "@/hooks/useResource";
import {
  api,
  isTerminal,
  playbackTime,
  uploadIssue,
} from "@/lib/api/endpoints";
import { ApiError, errorMessage } from "@/lib/api/errors";
import { portfolioMode } from "@/lib/api/client";

export function VideoWorkspace() {
  const { backend } = useConnection();
  const urlJob = useSearchParams().get("job");
  const recents = useRecent();
  const [newJob, setNewJob] = useState<string | null>(null);
  const [file, setFile] = useState<File | null>(null);
  const [hidePrevious, setHidePrevious] = useState(false);
  const [fps, setFps] = useState(2);
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const [cancelRequested, setCancelRequested] = useState<string>();
  const [playbackError, setPlaybackError] = useState<string>();
  const request = useRef<AbortController | null>(null);
  const player = useRef<HTMLVideoElement>(null);
  useEffect(() => () => request.current?.abort(), []);
  const id =
    newJob ?? urlJob ?? recents.find((v) => v.kind === "video")?.id ?? null;
  const { job, error: pollError, refresh } = useJob(id);
  const terminal = job !== undefined && isTerminal(job.status);
  const waitingForJob = Boolean(newJob && !job && !pollError);
  const load = useCallback(
    async (signal: AbortSignal) => {
      try {
        return await api.videoResult(id!, signal);
      } catch (error) {
        if (error instanceof ApiError && error.status === 404) return null;
        throw error;
      }
    },
    [id],
  );
  const saved = useResource(load, terminal && !hidePrevious);
  const result = saved?.data;
  const frameRef = result?.artifact_urls?.frame_analytics;
  const loadFrames = useCallback(
    (signal: AbortSignal) => api.frames(frameRef!, signal),
    [frameRef],
  );
  const frameState = useResource(loadFrames, Boolean(frameRef));
  const frames = frameState?.data ?? [];
  const preview = useObjectUrl(file);
  const limit = backend.model?.limits?.max_video_bytes ?? 100_000_000;
  const videoUrl = safeArtifact(
    result?.artifact_urls?.browser_video ??
      result?.artifact_urls?.annotated_video,
  );

  function select(value: File | null) {
    setHidePrevious(Boolean(value));
    const invalid = value ? uploadIssue(value, "video", limit) : null;
    setFile(invalid ? null : value);
    setMessage(invalid ?? "");
  }

  async function submit() {
    if (!file || request.current) return;
    const controller = new AbortController();
    request.current = controller;
    setBusy(true);
    setCancelRequested(undefined);
    setMessage("");
    try {
      const queued = await api.video(
        file,
        fps,
        Boolean(backend.model?.browser_playback),
        controller.signal,
      );
      if (!controller.signal.aborted) {
        setNewJob(queued.id);
        setHidePrevious(false);
        remember(queued.id, "video");
        setMessage("Video submitted to the local queue.");
      }
    } catch (error) {
      if (!controller.signal.aborted) setMessage(errorMessage(error));
    } finally {
      if (request.current === controller) {
        request.current = null;
        setBusy(false);
      }
    }
  }

  async function cancel() {
    if (!id) return;
    setCancelRequested(id);
    try {
      await api.cancel(id);
      refresh();
    } catch (error) {
      setCancelRequested(undefined);
      setMessage(errorMessage(error));
    }
  }

  return (
    <>
      <PageIntro eyebrow="Sampled video analysis" title="Video Intelligence">
        Track visible counts and spatial changes across sampled frames of a
        local recording.
      </PageIntro>
      <div className="analysis-layout">
        <Section title="Video input">
          <FileInput
            mode="video"
            file={file}
            select={select}
            limit={limit}
            disabled={busy}
          />
          {preview && (
            <video
              className="source-video"
              src={preview}
              controls
              preload="metadata"
              aria-label="Original video preview"
              onError={() =>
                setMessage(
                  "The browser cannot preview this source. The API can still validate it.",
                )
              }
            />
          )}
          <div className="tool-row actions">
            <label>
              Sampling rate{" "}
              <select
                value={fps}
                onChange={(e) => setFps(Number(e.target.value))}
                disabled={busy}
              >
                <option value={0.5}>Eco · 0.5 FPS</option>
                <option value={2}>Standard · 2 FPS</option>
                {!portfolioMode && <option value={5}>Detailed · 5 FPS</option>}
              </select>
            </label>
            <button
              className="primary"
              onClick={() => void submit()}
              disabled={
                !file ||
                busy ||
                waitingForJob ||
                Boolean(job && !terminal) ||
                backend.status !== "ready"
              }
            >
              <Film size={17} />
              {busy ? "Uploading…" : "Submit video"}
            </button>
          </div>
          <p className="muted">
            The API samples the recording and produces an annotated export.
          </p>
          {message && <Notice>{message}</Notice>}
        </Section>
        <Section title="Analysis job">
          {job && (
            <div className="job-state">
              <span className={`tag ${job.status.toLowerCase()}`}>
                {job.status}
              </span>
              <p className="technical job-id">{job.id}</p>
              <p>{job.analyzed_frames} frames analyzed</p>
              {!terminal && (
                <>
                  <progress
                    aria-label="Video job progress"
                    max={1}
                    value={job.progress ?? undefined}
                  />
                  <p className="muted">
                    {job.progress != null
                      ? `${number(job.progress * 100, 0)}%`
                      : "Progress is indeterminate."}
                  </p>
                  <button
                    onClick={() => void cancel()}
                    disabled={cancelRequested === id}
                  >
                    {cancelRequested === id
                      ? "Cancellation requested"
                      : "Cancel job"}
                  </button>
                </>
              )}
              {job.reason && (
                <p className="muted">{job.reason.replaceAll("_", " ")}</p>
              )}
            </div>
          )}
          {!job && (
            <p className="muted">
              {id
                ? "Looking up the saved job…"
                : "Submit a video to track processing here."}
            </p>
          )}
          {pollError && (
            <Notice tone="error">
              {pollError} <button onClick={refresh}>Refresh job</button>
            </Notice>
          )}
          {terminal && !hidePrevious && !saved && (
            <Notice>Retrieving analysis result…</Notice>
          )}
          {saved?.error && <Notice tone="error">{saved.error}</Notice>}
          {saved?.data === null && (
            <p className="muted">
              No result artifact is available for this job.
            </p>
          )}
        </Section>
      </div>
      {result && (
        <>
          {job?.status !== "SUCCEEDED" && (
            <Notice tone="warning">
              This job is {job?.status.toLowerCase()}. Available artifacts cover
              the processed portion.
            </Notice>
          )}
          <div className="metric-strip">
            <Metric label="Sampled frames">{result.analyzed_frames}</Metric>
            <Metric label="Mean visible count">
              {number(result.counting.mean)}
            </Metric>
            <Metric label="Median visible count">
              {number(result.counting.median)}
            </Metric>
            <Metric label="Observed range">
              {number(result.counting.minimum)}–
              {number(result.counting.maximum)}
            </Metric>
          </div>
          <div className="analysis-layout">
            <Section title="Annotated playback">
              {videoUrl && playbackError !== videoUrl ? (
                <video
                  key={videoUrl}
                  ref={player}
                  className="playback"
                  src={videoUrl}
                  controls
                  preload="metadata"
                  aria-label="Annotated playback"
                  onError={() => setPlaybackError(videoUrl)}
                />
              ) : (
                <Notice tone="warning">
                  {videoUrl
                    ? "This browser cannot play the available codec. Download the export to inspect it."
                    : "No annotated playback is available."}
                </Notice>
              )}
              {videoUrl &&
                result.export &&
                frames.some((row) => row.status === "OK") && (
                  <label className="seek-control">
                    <Play size={16} /> Jump to source timestamp
                    <select
                      aria-label="Jump to source timestamp"
                      defaultValue=""
                      onChange={(event) => {
                        if (!event.target.value || !player.current) return;
                        const time = playbackTime(
                          frames,
                          Number(event.target.value),
                          result.export!.timing_fps,
                        );
                        if (time !== null) player.current.currentTime = time;
                      }}
                    >
                      <option value="">Choose a sample</option>
                      {frames
                        .filter((row) => row.status === "OK")
                        .map((row) => (
                          <option key={row.frame_index} value={row.frame_index}>
                            {number(row.timestamp_seconds, 3)} s
                          </option>
                        ))}
                    </select>
                  </label>
                )}
              <p className="muted">
                Playback is a constant-rate sequence of successful samples.
                Chart times are original source timestamps.
              </p>
              <Downloads
                files={{
                  ...(id
                    ? {
                        "Summary JSON": `/api/v1/jobs/${id}/artifacts/video_summary.json`,
                      }
                    : {}),
                  ...Object.fromEntries(
                    Object.entries(result.artifact_urls).map(([label, url]) => [
                      label.replaceAll("_", " "),
                      url,
                    ]),
                  ),
                }}
              />
            </Section>
            <Section title="Source and processing">
              <dl className="definition">
                <div>
                  <dt>Dimensions</dt>
                  <dd>
                    {number(result.source.width, 0)} ×{" "}
                    {number(result.source.height, 0)}
                  </dd>
                </div>
                <div>
                  <dt>Source FPS / codec</dt>
                  <dd>
                    {number(result.source.source_fps)} /{" "}
                    {result.source.codec ?? "—"}
                  </dd>
                </div>
                <div>
                  <dt>Decoder</dt>
                  <dd>
                    {result.source.decoder_status ?? "—"} ·{" "}
                    {result.decoded_frames} decoded
                  </dd>
                </div>
                <div>
                  <dt>Runtime</dt>
                  <dd>
                    {result.model.backend} · {result.model.device}
                  </dd>
                </div>
                <div>
                  <dt>Processing / RTF</dt>
                  <dd>
                    {number(result.performance.total_seconds)} s /{" "}
                    {number(result.performance.real_time_factor, 3)}
                  </dd>
                </div>
                <div>
                  <dt>Truncated / failed samples</dt>
                  <dd>
                    {result.counting.truncation_frames} /{" "}
                    {result.counting.failed_frames}
                  </dd>
                </div>
              </dl>
              {result.warnings.length > 0 && (
                <Notice tone="warning">{result.warnings.join(" · ")}</Notice>
              )}
              <Link
                className="button"
                href={`/workspace/spatial?job=${id}&kind=video`}
              >
                Explore spatial result
              </Link>
            </Section>
          </div>
          {frameState?.error && (
            <Notice tone="error">{frameState.error}</Notice>
          )}
          {frameRef && !frameState && (
            <Notice>Loading sampled observations…</Notice>
          )}
          {frames.length > 0 && (
            <>
              <Section title="Visible count over source time">
                <Timeline frames={frames} />
              </Section>
              <Section title="Concentration and distribution change">
                <Timeline frames={frames} spatial />
              </Section>
            </>
          )}
        </>
      )}
    </>
  );
}
