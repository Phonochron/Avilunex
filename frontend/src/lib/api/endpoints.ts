import type {
  Benchmarks,
  Frame,
  ImageResult,
  Job,
  Runtime,
  VideoResult,
} from "@/types/analysis";
import { artifactText, request } from "./client";
import { ApiError } from "./errors";

const jobPath = (id: string) => {
  if (!/^[a-f0-9]{32}$/.test(id))
    throw new ApiError(422, "Invalid job identifier.");
  return `/api/v1/jobs/${id}`;
};
const terminal = ["SUCCEEDED", "PARTIAL", "FAILED", "CANCELLED"];
export const isTerminal = (status: Job["status"]) => terminal.includes(status);
export const parseFrames = (text: string): Frame[] =>
  text
    .trim()
    .split("\n")
    .filter(Boolean)
    .slice(0, 600)
    .map((line) => {
      const row: Frame = JSON.parse(line);
      if (
        !Number.isInteger(row.frame_index) ||
        !Number.isFinite(row.timestamp_seconds)
      ) {
        throw new ApiError(502, "Invalid video frame record.");
      }
      return row;
    });

export function playbackTime(
  frames: Frame[],
  sourceIndex: number,
  fps: number,
): number | null {
  const position = frames
    .filter((frame) => frame.status === "OK")
    .findIndex((frame) => frame.frame_index === sourceIndex);
  return position >= 0 && fps > 0 ? position / fps : null;
}

export function uploadIssue(
  file: File,
  mode: "image" | "video",
  limit = mode === "image" ? 10_000_000 : 100_000_000,
) {
  if (file.size === 0) return "The file is empty.";
  if (file.size > limit) return `The file exceeds ${limit / 1_000_000} MB.`;
  if (!(mode === "image" ? /\.(jpe?g|png)$/i : /\.mp4$/i).test(file.name)) {
    return mode === "image"
      ? "Select a JPEG or PNG image."
      : "Select an MP4 video.";
  }
  return null;
}

export const api = {
  health: (signal?: AbortSignal) =>
    request<{ status: string }>("/health", { signal }),
  ready: (signal?: AbortSignal) =>
    request<{ status: string }>("/ready", { signal }),
  model: (signal?: AbortSignal) =>
    request<Runtime>("/api/v1/model", { signal }),
  benchmarks: (signal?: AbortSignal) =>
    request<Benchmarks>("/api/v1/benchmarks", { signal }),
  async image(file: File, signal: AbortSignal) {
    const body = new FormData();
    body.set("file", file);
    body.set("visualize", "true");
    const result = await request<ImageResult>(
      "/api/v1/analyze/image",
      { method: "POST", body, signal },
      90_000,
    );
    if (
      !result.grid ||
      !Number.isFinite(result.counting?.visible_count) ||
      !result.job_id
    ) {
      throw new ApiError(502, "Invalid image analysis response.");
    }
    return result;
  },
  video(file: File, fps: number, makePlayback: boolean, signal: AbortSignal) {
    const body = new FormData();
    body.set("file", file);
    body.set("analysis_fps", String(fps));
    body.set("export", "true");
    body.set("browser_export", String(makePlayback));
    return request<Job>(
      "/api/v1/analyze/video",
      { method: "POST", body, signal },
      120_000,
    );
  },
  job: (id: string, signal?: AbortSignal) =>
    request<Job>(jobPath(id), { signal }),
  cancel: (id: string, signal?: AbortSignal) =>
    request<Job>(`${jobPath(id)}/cancel`, { method: "POST", signal }),
  imageResult: (id: string, signal?: AbortSignal) =>
    request<ImageResult>(`${jobPath(id)}/result`, { signal }),
  videoResult: (id: string, signal?: AbortSignal) =>
    request<VideoResult>(`${jobPath(id)}/result`, { signal }),
  async frames(reference: string, signal?: AbortSignal) {
    return parseFrames(await artifactText(reference, signal));
  },
};
