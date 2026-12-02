import { ApiError } from "./errors";

const configuredBase = process.env.NEXT_PUBLIC_API_BASE_URL;
export const portfolioMode = configuredBase === "/";
export const demoExpired = "avilunex:demo-expired";

function apiOrigin() {
  return portfolioMode
    ? window.location.origin
    : new URL(configuredBase ?? "http://127.0.0.1:8000").origin;
}
const artifactPath =
  /^\/api\/v1\/jobs\/[a-f0-9]{32}\/artifacts\/[a-z_]+\.(jpg|json|jsonl|csv|mp4|webm)$/;

export function artifactUrl(reference: string, origin = apiOrigin()): string {
  const url = new URL(reference, origin);
  if (
    url.origin !== origin ||
    url.username ||
    url.password ||
    url.search ||
    url.hash ||
    !artifactPath.test(url.pathname)
  ) {
    throw new ApiError(422, "Invalid artifact reference.");
  }
  return url.href;
}

async function fetchChecked(
  url: URL | string,
  init: RequestInit,
  timeout: number,
) {
  const deadline = AbortSignal.timeout(timeout);
  const signal = init.signal
    ? AbortSignal.any([deadline, init.signal])
    : deadline;
  const headers = new Headers(init.headers);
  if (portfolioMode && !["GET", "HEAD"].includes(init.method ?? "GET")) {
    headers.set("X-Avilunex-CSRF", "1");
  }
  const response = await fetch(url, {
    ...init,
    headers,
    signal,
    cache: "no-store",
    redirect: "error",
    credentials: portfolioMode ? "same-origin" : "omit",
  });
  if (!response.ok) {
    if (portfolioMode && response.status === 401)
      window.dispatchEvent(new Event(demoExpired));
    const body = await response.json().catch(() => null);
    const message = body?.error?.message;
    throw new ApiError(
      response.status,
      typeof message === "string"
        ? message
        : `API returned HTTP ${response.status}.`,
    );
  }
  return response;
}

export async function request<T>(
  path: string,
  init: RequestInit = {},
  timeout = 8000,
): Promise<T> {
  const response = await fetchChecked(
    new URL(path, apiOrigin()),
    init,
    timeout,
  );
  const data: unknown = await response.json();
  if (typeof data !== "object" || data === null || Array.isArray(data))
    throw new ApiError(502, "Invalid API response.");
  return data as T;
}

export async function artifactText(
  reference: string,
  signal?: AbortSignal,
): Promise<string> {
  const response = await fetchChecked(
    artifactUrl(reference),
    { signal },
    12000,
  );
  const reader = response.body?.getReader();
  if (!reader) throw new ApiError(502, "Artifact has no readable body.");
  const decoder = new TextDecoder();
  let size = 0;
  let result = "";
  try {
    for (;;) {
      const { value, done } = await reader.read();
      if (done) break;
      size += value.byteLength;
      if (size > 8_000_000)
        throw new ApiError(
          413,
          "Artifact is too large to preview. Download it instead.",
        );
      result += decoder.decode(value, { stream: true });
    }
    return result + decoder.decode();
  } finally {
    await reader.cancel().catch(() => undefined);
  }
}

export async function downloadArtifact(reference: string, filename: string) {
  const response = await fetchChecked(artifactUrl(reference), {}, 60_000);
  const url = URL.createObjectURL(await response.blob());
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
