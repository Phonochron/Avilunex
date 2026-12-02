import Link from "next/link";
import { Metric, Notice, PageIntro, Section } from "@/components/ui/primitives";
import snapshot from "@/lib/evidence/snapshot.json";
import { RecordedChart } from "./recorded-chart";

const pages = {
  overview: ["Overview", "Avilunex identifies visible chickens in images and sampled video frames to help review flock distribution."],
  image: ["Image Intelligence", "YOLO11n locates visible chickens and maps detections to image coordinates."],
  video: ["Video Intelligence", "The local pipeline samples frames and tracks visible counts over source time."],
  spatial: ["Spatial Analytics", "Detections are grouped into grid cells. Density and concentration describe the visible image area."],
  system: ["System Status", "This showcase renders historical evidence independently of the local inference service."],
} as const;

export function Recorded({ page }: { page: keyof typeof pages }) {
  const [title, description] = pages[page];
  const fixtures = snapshot.phase9a;
  return (
    <>
      <PageIntro eyebrow="Standalone showcase" title={title}>{description}</PageIntro>
      <Section title="Recorded Phase 9A verification">
        <div className="metric-strip">
          <Metric label="Visible image detections">{fixtures.map((row) => row.detections).join(" and ")}</Metric>
          <Metric label="Sampled video frames">{fixtures.map((row) => row.video_sample_frames).join(" and ")}</Metric>
        </div>
        {(page === "image" || page === "video" || page === "spatial") && (
          <RecordedChart page={page} />
        )}
        <p>Windows ONNX CPU verification used ChickenDet validation images and NESTLER recordings. Visible counts do not measure total flock population, and field video accuracy remains unevaluated.</p>
        <Notice>Cleared demonstration media is currently unavailable. Run Avilunex locally with authorized model artifacts to analyze your own media.</Notice>
        <div className="tool-row">
          <Link href="/workspace/lab">Explore historical model evidence</Link>
          <a href="https://github.com/Phonochron/Avilunex#setup">Local setup instructions</a>
        </div>
      </Section>
      {page === "system" && (
        <Section title="Architecture">
          <p>The standalone Next.js frontend bundles a versioned evidence snapshot. Local Avilunex connects the same dashboard to FastAPI, ONNX Runtime CPU and SQLite job storage.</p>
          <p>Release 0.9.0. Evidence schema {snapshot.schema_version} from {snapshot.generated_on}.</p>
        </Section>
      )}
    </>
  );
}
