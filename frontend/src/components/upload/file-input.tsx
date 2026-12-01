"use client";

import { UploadCloud, X } from "lucide-react";
import { useRef, useState } from "react";

export function FileInput({
  mode,
  file,
  select,
  limit,
  disabled = false,
}: {
  mode: "image" | "video";
  file: File | null;
  select: (v: File | null) => void;
  limit: number;
  disabled?: boolean;
}) {
  const input = useRef<HTMLInputElement>(null);
  const [drag, setDrag] = useState(false);
  return (
    <div
      className={`dropzone ${drag ? "drag" : ""}`}
      onDragOver={(event) => {
        event.preventDefault();
        setDrag(!disabled);
      }}
      onDragLeave={() => setDrag(false)}
      onDrop={(event) => {
        event.preventDefault();
        setDrag(false);
        if (!disabled) select(event.dataTransfer.files[0] ?? null);
      }}
    >
      <UploadCloud size={24} aria-hidden="true" />
      <div className="file-info">
        <strong>
          {file?.name ??
            (mode === "image"
              ? "Drop an image here"
              : "Drop an MP4 video here")}
        </strong>
        <small>
          {file
            ? `${(file.size / 1_000_000).toFixed(2)} MB`
            : `${mode === "image" ? "JPEG or PNG" : "MP4"} · up to ${limit / 1_000_000} MB`}
        </small>
      </div>
      <input
        ref={input}
        className="sr-only"
        type="file"
        tabIndex={-1}
        disabled={disabled}
        aria-label={`${mode} file`}
        accept={mode === "image" ? ".jpg,.jpeg,.png" : ".mp4"}
        onChange={(event) => {
          select(event.currentTarget.files?.[0] ?? null);
          event.currentTarget.value = "";
        }}
      />
      <button
        type="button"
        disabled={disabled}
        onClick={() => input.current?.click()}
      >
        {file ? "Replace" : "Choose file"}
      </button>
      {file && (
        <button
          type="button"
          disabled={disabled}
          className="icon-button"
          aria-label="Clear file"
          onClick={() => select(null)}
        >
          <X size={18} />
        </button>
      )}
    </div>
  );
}
