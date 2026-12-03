import Image from "next/image";
import Link from "next/link";
import {
  ArrowRight,
  ArrowUpRight,
  Box,
  ChartNoAxesCombined,
  Focus,
  Grid2X2,
  ScanLine,
  Video,
} from "lucide-react";
import { Brand } from "@/components/layout/brand";
import { ThemeButton } from "@/components/layout/shell";
import { number, percent } from "@/components/ui/primitives";
import { showcase } from "@/lib/evidence/mode";
import parity from "../../../reports/optimization/parity_results.json";
import generalization from "../../../reports/frontend/generalization.json";

const capabilities = [
  [
    "Chicken detection",
    "Inspect visible detections and their confidence in a single frame.",
    Focus,
    "image",
  ],
  [
    "Flock counting",
    "Review counts of visible birds in images and sampled recordings.",
    ScanLine,
    "image",
  ],
  [
    "Spatial density",
    "Find zones with more detections using grid overlays and heatmaps.",
    Grid2X2,
    "spatial",
  ],
  [
    "Relative concentration",
    "Compare how detections are distributed within the camera view.",
    Box,
    "spatial",
  ],
  [
    "Video intelligence",
    "Follow counts and spatial changes over time with annotated playback.",
    Video,
    "video",
  ],
  [
    "Model performance lab",
    "Explore validation, calibration and measured runtime trade-offs.",
    ChartNoAxesCombined,
    "lab",
  ],
] as const;
const selected = generalization.find(
  (row) => row.split === "Test" && row.model === "selected",
);

export default function Home() {
  return (
    <div className="landing">
      <header className="landing-nav">
        <div className="landing-inner nav-inner">
          <Brand />
          <nav aria-label="Project navigation">
            <a className="wide-link" href="#capabilities">
              Capabilities
            </a>
            <Link className="wide-link" href="/workspace/lab">
              Research
            </Link>
            <ThemeButton />
            <Link className="button primary" href="/workspace">
              Open workspace <ArrowRight size={16} />
            </Link>
          </nav>
        </div>
      </header>
      <main className="landing-inner">
        <section className="hero">
          <div className="hero-copy">
            <p className="eyebrow">
              <span className="dot" /> Precision agriculture intelligence
            </p>
            <h1>
              See the flock.
              <br />
              <em>Understand the patterns.</em>
            </h1>
            <p className="hero-description">
              {showcase
                ? "Explore historical results from local poultry-vision research."
                : "Avilunex turns poultry images and video into visible counts, spatial density, and evidence you can inspect."}
            </p>
            <div className="hero-actions">
              <Link className="button primary" href="/workspace">
                Open workspace <ArrowRight size={18} />
              </Link>
              <a
                className="button"
                href="https://github.com/Phonochron/Avilunex"
              >
                View source <ArrowUpRight size={17} />
              </a>
            </div>
          </div>
        </section>
        <div className={showcase ? undefined : "landing-field-report"}>
          <section
            className="evidence-band"
            aria-label="Historical evaluation results"
          >
            <div>
              <span>Held-out detection · mAP50–95</span>
              <strong>{number(selected?.map50_95, 4)}</strong>
            </div>
            <div>
              <span>Held-out count error · MAE</span>
              <strong>{number(selected?.mae, 3)}</strong>
            </div>
            <div>
              <span>ONNX CPU count parity · validation</span>
              <strong>
                {percent(parity.count_difference.exact_accuracy, 2)}
              </strong>
            </div>
          </section>
        </div>
        {!showcase && (
          <section className="landing-field-scene" aria-labelledby="field-scene-title">
            <figure className="landing-illustration">
              <Image
                src="/assets/henhouse.png"
                alt="Illustration of hens in a research hen house"
                width={1536}
                height={1024}
                unoptimized
              />
            </figure>
            <div>
              <h2 id="field-scene-title">A closer look at the flock.</h2>
              <p>Use a still image to see where chickens gather, or follow changes across a recording.</p>
              <Link href="/workspace/spatial">
                Explore spatial analytics <ArrowUpRight size={16} />
              </Link>
            </div>
          </section>
        )}
        <section id="capabilities" className="landing-section">
          <p className="eyebrow">The workspace</p>
          <h2>Make the recording useful.</h2>
          <p>
            Manual review makes it hard to compare scenes consistently. Avilunex
            provides a repeatable way to inspect visible birds and review the
            evidence behind each result.
          </p>
          <div className="capabilities">
            {capabilities.map(([name, detail, Icon, path]) => (
              <Link key={name} href={`/workspace/${path}`}>
                <Icon size={23} />
                <h3>
                  {name} <ArrowUpRight size={16} />
                </h3>
                <p>{detail}</p>
              </Link>
            ))}
          </div>
        </section>
        <section className="landing-section method">
          <div>
            <p className="eyebrow">Research method</p>
            <h2>From media to measured results.</h2>
            <p>
              ChickenDet validation guided model selection and threshold
              calibration. A held-out test evaluated generalization. NESTLER
              footage verified the local video pipeline.
            </p>
          </div>
          <ol>
            <li>
              <strong>Load locally</strong>
              <span>Next.js sends selected media to the FastAPI service.</span>
            </li>
            <li>
              <strong>Run YOLO11n</strong>
              <span>
                ONNX Runtime on CPU or PyTorch on CUDA produces detections.
              </span>
            </li>
            <li>
              <strong>Inspect evidence</strong>
              <span>
                Grid counts, sampled time series, download artifacts, and
                benchmark reports.
              </span>
            </li>
          </ol>
        </section>
        <footer className="landing-footer">
          <Brand />
          <p>
            Visible detections have no physical area calibration. Field video
            counting accuracy and animal welfare are unevaluated.
          </p>
          <a href="https://github.com/Phonochron/Avilunex">
            GitHub <ArrowUpRight size={15} />
          </a>
        </footer>
      </main>
    </div>
  );
}
