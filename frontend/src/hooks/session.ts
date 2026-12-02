"use client";

import { useEffect, useMemo, useState, useSyncExternalStore } from "react";
import { portfolioMode } from "@/lib/api/client";

const key = "avilunex:recent";
export type Recent = { id: string; kind: "image" | "video"; time: number };
const empty = "[]";
let recent = empty;
let demoRevision: string | null = null;
function snapshot() {
  if (portfolioMode) return recent;
  try {
    return localStorage.getItem(key) ?? empty;
  } catch {
    return empty;
  }
}

export function scopeDemoHistory(revision: string | null) {
  if (revision === demoRevision) return;
  demoRevision = revision;
  recent = empty;
  window.dispatchEvent(new Event(key));
}
function subscribe(callback: () => void) {
  window.addEventListener("storage", callback);
  window.addEventListener(key, callback);
  return () => {
    window.removeEventListener("storage", callback);
    window.removeEventListener(key, callback);
  };
}
export function useRecent(): Recent[] {
  const value = useSyncExternalStore(subscribe, snapshot, () => empty);
  return useMemo(() => {
    try {
      const rows = JSON.parse(value);
      return Array.isArray(rows)
        ? rows
            .filter(
              (r) =>
                r &&
                /^[a-f0-9]{32}$/.test(r.id) &&
                (r.kind === "image" || r.kind === "video") &&
                Number.isFinite(r.time),
            )
            .slice(0, 12)
        : [];
    } catch {
      return [];
    }
  }, [value]);
}
export function remember(id: string, kind: Recent["kind"]) {
  try {
    const previous: Recent[] = JSON.parse(snapshot());
    const value = JSON.stringify(
      [
        { id, kind, time: Date.now() },
        ...previous.filter((r) => r.id !== id),
      ].slice(0, 12),
    );
    if (portfolioMode) recent = value;
    else localStorage.setItem(key, value);
    window.dispatchEvent(new Event(key));
  } catch {
    /* The current session still works with storage disabled. */
  }
}

export function useObjectUrl(file: File | null) {
  const [preview, setPreview] = useState<{ file: File; url: string } | null>(
    null,
  );
  useEffect(() => {
    if (!file) return;
    const url = URL.createObjectURL(file);
    // A browser-owned URL needs cleanup when the file changes.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    setPreview({ file, url });
    return () => URL.revokeObjectURL(url);
  }, [file]);
  return preview?.file === file ? preview.url : null;
}
