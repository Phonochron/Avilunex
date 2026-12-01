"use client";

import { useEffect, useState } from "react";
import { api, isTerminal } from "@/lib/api/endpoints";
import { ApiError, errorMessage } from "@/lib/api/errors";
import type { Job } from "@/types/analysis";

export function useJob(id: string | null) {
  const [state, setState] = useState<{
    id: string;
    job?: Job;
    error?: string;
  }>();
  const [retry, setRetry] = useState(0);
  useEffect(() => {
    if (!id) return;
    const controller = new AbortController();
    let next: ReturnType<typeof setTimeout>;
    let failures = 0;
    const deadline = Date.now() + 15 * 60_000;
    async function poll() {
      try {
        const job = await api.job(id!, controller.signal);
        if (controller.signal.aborted) return;
        failures = 0;
        setState({ id: id!, job });
        if (isTerminal(job.status)) return;
      } catch (error) {
        if (controller.signal.aborted) return;
        failures += 1;
        setState((previous) => ({
          id: id!,
          job: previous?.id === id ? previous?.job : undefined,
          error: errorMessage(error),
        }));
        if (
          failures >= 4 ||
          (error instanceof ApiError && error.status === 404)
        )
          return;
      }
      if (Date.now() < deadline)
        next = setTimeout(poll, failures ? 3000 : 1000);
      else
        setState((previous) => ({
          id: id!,
          job: previous?.job,
          error: "Automatic polling paused. Refresh the job to continue.",
        }));
    }
    void poll();
    return () => {
      controller.abort();
      clearTimeout(next);
    };
  }, [id, retry]);
  return {
    job: state?.id === id ? state?.job : undefined,
    error: state?.id === id ? state?.error : undefined,
    refresh: () => setRetry((value) => value + 1),
  };
}
