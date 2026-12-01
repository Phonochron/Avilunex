import type { components } from "@/lib/api/generated";

export type Job = components["schemas"]["Job"];
export type Grid = {
  rows: number;
  columns: number;
  counts: number[][];
  total: number;
  occupied_zones: number;
  occupied_ratio: number;
  peak_count: number;
  peak_share: number;
  peak_zones: [number, number][];
};
export type Concentration = { index: number | null; status: string };
export type Counting = {
  visible_count: number;
  mean_confidence: number | null;
  min_confidence: number | null;
  max_confidence: number | null;
  possible_truncation: boolean;
};
export type Detection = {
  class_name: string;
  confidence: number;
  xyxy: number[];
};
export type ImageResult = {
  job_id: string;
  image: { width: number; height: number };
  exif_orientation?: number | null;
  model_id: string;
  device: string;
  counting: Counting;
  grid: Grid;
  concentration: Concentration;
  detections: Detection[];
  artifact_urls: Record<string, string>;
  durations_ms: Record<string, number>;
  warnings: string[];
  density: { peak: number; mass: number };
  inference?: Runtime["inference"];
  backend?: string;
};
export type VideoResult = {
  schema_version: string;
  status: string;
  job_status: Job["status"];
  source: {
    width: number;
    height: number;
    source_fps: number;
    codec: string;
    decoder_status: string;
  };
  analyzed_frames: number;
  decoded_frames: number;
  analyzed_video_duration_seconds: number;
  counting: {
    mean: number | null;
    median: number | null;
    minimum: number | null;
    maximum: number | null;
    truncation_frames: number;
    failed_frames: number;
  };
  performance: { total_seconds: number; real_time_factor: number | null };
  export: { timing_fps: number; decoded_frames: number } | null;
  model: Runtime;
  warnings: string[];
  stop_reason: string;
  artifact_urls: Record<string, string>;
};
export type Frame = Counting & {
  frame_index: number;
  timestamp_seconds: number;
  status: string;
  rolling_count?: number;
  concentration_index?: number | null;
  distribution_change?: number | null;
  grid?: Grid;
  concentration?: Concentration;
  density?: { rows: number; columns: number; mass: number; peak: number };
};
export type Runtime = {
  model_id: string;
  backend: string;
  device: string;
  provider: string;
  checkpoint_sha256: string;
  inference: {
    imgsz: number;
    conf: number;
    iou: number;
    max_det: number;
    half: boolean;
  };
  api_version?: string;
  app_version?: string;
  limits?: Record<string, number>;
  browser_playback?: boolean;
};
export type Row = Record<string, string | number | null>;
export type Benchmarks = {
  phase2: { protocol: string; detection: Row | null; counting: Row | null };
  phase3: {
    comparison: Row[] | null;
    robustness: Row[] | null;
    efficiency: Row[] | null;
    thresholds: Row[] | null;
    generalization: Row[] | null;
  };
  phase6: {
    runtime: Row[] | null;
    selection: { profiles: Record<string, string> } | null;
    parity: {
      images: number;
      count_difference: { exact_accuracy: number; mae: number };
    } | null;
  };
};
