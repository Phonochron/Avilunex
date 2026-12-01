import { afterEach, describe, expect, it, vi } from "vitest";
import { chartRows } from "@/components/charts/timeline";
import { number, percent } from "@/components/ui/primitives";
import { artifactUrl } from "@/lib/api/client";
import {
  api,
  isTerminal,
  parseFrames,
  playbackTime,
  uploadIssue,
} from "@/lib/api/endpoints";
import { ApiError, errorMessage } from "@/lib/api/errors";
import type { Frame } from "@/types/analysis";

const origin = "http://127.0.0.1:8000";
const id = "12345678901234567890123456789012";
const artifact = `/api/v1/jobs/${id}/artifacts/video_summary.json`;
const frame = (frame_index: number, status: string): Frame => ({
  frame_index,
  timestamp_seconds: frame_index / 30,
  status,
  visible_count: 8,
  mean_confidence: null,
  min_confidence: null,
  max_confidence: null,
  possible_truncation: false,
  rolling_count: 7,
  concentration: { index: null, status: "INSUFFICIENT_DATA" },
});

afterEach(() => vi.unstubAllGlobals());

describe("API contracts", () => {
  it("keeps known errors and distinguishes timeouts and connection failures", () => {
    expect(errorMessage(new ApiError(413, "Too large"))).toBe("Too large");
    expect(errorMessage(new DOMException("", "TimeoutError"))).toMatch(
      /too long/,
    );
    expect(errorMessage(new TypeError())).toMatch(/connect/);
  });

  it("limits artifacts to the configured origin and job resource", () => {
    expect(artifactUrl(artifact, origin)).toBe(origin + artifact);
    expect(() =>
      artifactUrl("https://example.invalid" + artifact, origin),
    ).toThrow(ApiError);
    expect(() => artifactUrl(artifact + "?url=other", origin)).toThrow(
      ApiError,
    );
    expect(() => artifactUrl("/api/v1/model", origin)).toThrow(ApiError);
  });

  it("uses the server's error and rejects malformed image results", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce(
        Response.json({ error: { message: "Invalid image" } }, { status: 422 }),
      )
      .mockResolvedValueOnce(Response.json({ job_id: id }));
    vi.stubGlobal("fetch", fetchMock);
    const file = new File(["content"], "image.jpg");
    const signal = new AbortController().signal;
    await expect(api.image(file, signal)).rejects.toMatchObject({
      status: 422,
      message: "Invalid image",
    });
    await expect(api.image(file, signal)).rejects.toMatchObject({
      status: 502,
    });
    expect(fetchMock.mock.calls[0][1].body.get("visualize")).toBe("true");
  });

  it("validates media extensions, empty files and byte limits", () => {
    expect(uploadIssue(new File(["a"], "image.JPG"), "image")).toBeNull();
    expect(uploadIssue(new File(["a"], "image.bmp"), "image")).toMatch(/JPEG/);
    expect(uploadIssue(new File([], "movie.mp4"), "video")).toMatch(/empty/);
    expect(uploadIssue(new File(["ab"], "movie.mp4"), "video", 1)).toMatch(
      /exceeds/,
    );
  });

  it("continues polling active states and stops at every terminal state", () => {
    for (const state of ["QUEUED", "RUNNING"] as const)
      expect(isTerminal(state)).toBe(false);
    for (const state of [
      "SUCCEEDED",
      "FAILED",
      "PARTIAL",
      "CANCELLED",
    ] as const)
      expect(isTerminal(state)).toBe(true);
  });

  it("parses frame records and maps source indexes to successful export samples", () => {
    const values = [frame(30, "OK"), frame(45, "FAILED"), frame(60, "OK")];
    const rows = parseFrames(
      values.map((value) => JSON.stringify(value)).join("\n"),
    );
    expect(rows).toEqual(values);
    expect(playbackTime(rows, 60, 2)).toBe(0.5);
    expect(playbackTime(rows, 45, 2)).toBeNull();
    expect(() => parseFrames('{"frame_index":0}')).toThrow(ApiError);
  });

  it("preserves null gaps and legitimate zero metrics", () => {
    expect(chartRows([frame(30, "OK"), frame(45, "FAILED")])).toEqual([
      {
        seconds: 1,
        observed: 8,
        rolling: 7,
        concentration: null,
        change: null,
      },
      {
        seconds: 1.5,
        observed: null,
        rolling: null,
        concentration: null,
        change: null,
      },
    ]);
    expect(number(null)).toBe("—");
    expect(number(0)).toBe("0");
    expect(percent(0)).toBe("0%");
  });
});
