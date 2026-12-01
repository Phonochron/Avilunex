"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api/endpoints";
import type { Runtime } from "@/types/analysis";

export type Backend = {
  status: "checking" | "ready" | "waiting" | "offline";
  latency: number | null;
  model?: Runtime;
};

export function useBackend() {
  const [backend, setBackend] = useState<Backend>({
    status: "checking",
    latency: null,
  });
  const [refreshKey, setRefreshKey] = useState(0);
  useEffect(() => {
    const abort = new AbortController();
    let timer: ReturnType<typeof setTimeout>;
    async function check() {
      const start = performance.now();
      try {
        await api.health(abort.signal);
        const latency = performance.now() - start;
        try {
          await api.ready(abort.signal);
          const model = await api.model(abort.signal);
          if (!abort.signal.aborted)
            setBackend({ status: "ready", latency, model });
        } catch {
          if (!abort.signal.aborted) setBackend({ status: "waiting", latency });
        }
      } catch {
        if (!abort.signal.aborted)
          setBackend({ status: "offline", latency: null });
      } finally {
        if (!abort.signal.aborted) timer = setTimeout(check, 15000);
      }
    }
    void check();
    return () => {
      abort.abort();
      clearTimeout(timer);
    };
  }, [refreshKey]);
  return { backend, refresh: () => setRefreshKey((value) => value + 1) };
}
