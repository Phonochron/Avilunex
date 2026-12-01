"use client";

import { useEffect, useState } from "react";
import { errorMessage } from "@/lib/api/errors";

export function useResource<T>(
  load: (signal: AbortSignal) => Promise<T>,
  enabled = true,
) {
  const [state, setState] = useState<{
    load: typeof load;
    data?: T;
    error?: string;
  }>();
  useEffect(() => {
    if (!enabled) return;
    const controller = new AbortController();
    load(controller.signal).then(
      (data) => {
        if (!controller.signal.aborted) setState({ load, data });
      },
      (error) => {
        if (!controller.signal.aborted)
          setState({ load, error: errorMessage(error) });
      },
    );
    return () => controller.abort();
  }, [enabled, load]);
  return enabled && state?.load === load ? state : undefined;
}
