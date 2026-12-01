"use client";

import { Download, Expand, Minus, Plus, RotateCcw } from "lucide-react";
import { useEffect, useRef, useState, type CSSProperties } from "react";
import { artifactUrl, downloadArtifact } from "@/lib/api/client";
import { errorMessage } from "@/lib/api/errors";
import type { Detection } from "@/types/analysis";

export function safeArtifact(reference?: string): string | undefined {
  try {
    return reference ? artifactUrl(reference) : undefined;
  } catch {
    return undefined;
  }
}

export function Downloads({ files }: { files: Record<string, string> }) {
  const [error, setError] = useState("");
  const [busy, setBusy] = useState("");
  return (
    <>
      <div className="tool-row">
        {Object.entries(files)
          .filter(([, reference]) => safeArtifact(reference))
          .map(([label, reference]) => (
            <button
              type="button"
              key={label}
              disabled={busy !== ""}
              onClick={async () => {
                setError("");
                setBusy(label);
                try {
                  await downloadArtifact(
                    reference,
                    new URL(artifactUrl(reference)).pathname.split("/").at(-1)!,
                  );
                } catch (failure) {
                  setError(errorMessage(failure));
                } finally {
                  setBusy("");
                }
              }}
            >
              <Download size={15} />
              {busy === label ? "Downloading…" : label}
            </button>
          ))}
      </div>
      {error && (
        <p className="error-text" role="alert">
          {error}
        </p>
      )}
    </>
  );
}

function BoxPreview({
  source,
  detections,
  style,
}: {
  source: string;
  detections: Detection[];
  style: CSSProperties;
}) {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const image = new window.Image();
    image.onload = () => {
      const canvas = ref.current;
      const context = canvas?.getContext("2d");
      if (!canvas || !context) return;
      canvas.width = image.naturalWidth;
      canvas.height = image.naturalHeight;
      context.drawImage(image, 0, 0);
      context.strokeStyle = "#29c79a";
      context.lineWidth = Math.max(2, canvas.width / 500);
      for (const {
        xyxy: [left, top, right, bottom],
      } of detections) {
        context.strokeRect(left, top, right - left, bottom - top);
      }
    };
    image.src = source;
    return () => {
      image.onload = null;
    };
  }, [source, detections]);
  return (
    <canvas
      ref={ref}
      role="img"
      aria-label="Detections with boxes only"
      style={style}
    />
  );
}

export function Viewer({
  original,
  artifacts = {},
  detections,
}: {
  original?: string | null;
  artifacts?: Record<string, string>;
  detections?: Detection[];
}) {
  const options = [
    ["Original", original],
    ["Detections", safeArtifact(artifacts["annotated.jpg"])],
    ["Boxes only", detections && original],
    ["Grid", safeArtifact(artifacts["grid_overlay.jpg"])],
    ["Density", safeArtifact(artifacts["density_overlay.jpg"])],
  ].filter((entry): entry is [string, string] => Boolean(entry[1]));
  const [choice, setChoice] = useState("Original");
  const [zoom, setZoom] = useState(1);
  const [position, setPosition] = useState({ x: 0, y: 0 });
  const active = options.find(([name]) => name === choice) ?? options[0];
  const drag = useRef<{ x: number; y: number } | null>(null);
  const view = useRef<HTMLDivElement>(null);
  const [error, setError] = useState("");
  const [fault, setFault] = useState<string>();
  const reset = () => {
    setZoom(1);
    setPosition({ x: 0, y: 0 });
  };
  const pan = (dx: number, dy: number) =>
    setPosition((value) => ({ x: value.x + dx, y: value.y + dy }));
  const transform = {
    transform: `translate(${position.x}px,${position.y}px) scale(${zoom})`,
  };
  return (
    <div className="viewer" ref={view}>
      {active && (
        <div className="viewer-tools">
          <div className="tabs" aria-label="Image layer">
            {options.map(([name]) => (
              <button
                key={name}
                aria-pressed={active[0] === name}
                onClick={() => {
                  setChoice(name);
                  reset();
                }}
              >
                {name}
              </button>
            ))}
          </div>
          <div className="tool-row">
            <button
              className="icon-button"
              aria-label="Zoom out"
              disabled={zoom <= 1}
              onClick={() => {
                if (zoom <= 1.25) reset();
                else setZoom(zoom - 0.25);
              }}
            >
              <Minus size={17} />
            </button>
            <button
              className="icon-button"
              aria-label="Zoom in"
              disabled={zoom >= 3}
              onClick={() => setZoom(zoom + 0.25)}
            >
              <Plus size={17} />
            </button>
            <button
              className="icon-button"
              aria-label="Reset view"
              onClick={reset}
            >
              <RotateCcw size={17} />
            </button>
            <button
              className="icon-button"
              aria-label="Expand viewer"
              onClick={async () => {
                try {
                  if (document.fullscreenElement)
                    await document.exitFullscreen();
                  else await view.current?.requestFullscreen();
                } catch {
                  setError("Fullscreen is unavailable in this browser.");
                }
              }}
            >
              <Expand size={17} />
            </button>
          </div>
        </div>
      )}
      <div
        className="canvas"
        tabIndex={active && zoom > 1 ? 0 : undefined}
        aria-label="Image preview. Use arrow keys to pan when zoomed."
        onKeyDown={(event) => {
          const shifts: Record<string, [number, number]> = {
            ArrowLeft: [-20, 0],
            ArrowRight: [20, 0],
            ArrowUp: [0, -20],
            ArrowDown: [0, 20],
          };
          if (zoom > 1 && shifts[event.key]) {
            event.preventDefault();
            pan(...shifts[event.key]);
          }
        }}
        onPointerDown={(event) => {
          if (zoom > 1) {
            drag.current = { x: event.clientX, y: event.clientY };
            event.currentTarget.setPointerCapture(event.pointerId);
          }
        }}
        onPointerMove={(event) => {
          if (drag.current) {
            pan(event.clientX - drag.current.x, event.clientY - drag.current.y);
            drag.current = { x: event.clientX, y: event.clientY };
          }
        }}
        onPointerUp={() => {
          drag.current = null;
        }}
        onPointerCancel={() => {
          drag.current = null;
        }}
      >
        {active?.[0] === "Boxes only" && detections ? (
          <BoxPreview
            source={active[1]}
            detections={detections}
            style={transform}
          />
        ) : active && fault !== active[1] ? (
          // eslint-disable-next-line @next/next/no-img-element -- original previews are local blobs and artifacts are served by FastAPI.
          <img
            src={active[1]}
            alt={`${active[0]} preview`}
            draggable={false}
            onError={() => setFault(active[1])}
            style={transform}
          />
        ) : (
          <div className="canvas-empty">
            {active
              ? "This artifact could not be loaded."
              : "Select an image to begin."}
          </div>
        )}
      </div>
      {error && (
        <p className="error-text" role="alert">
          {error}
        </p>
      )}
    </div>
  );
}
