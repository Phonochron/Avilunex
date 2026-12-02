"use client";

import { Fragment, useEffect, useRef, useState, type FormEvent, type ReactNode } from "react";
import { usePathname } from "next/navigation";
import { scopeDemoHistory } from "@/hooks/session";
import { demoExpired, portfolioMode, request } from "@/lib/api/client";
import { errorMessage } from "@/lib/api/errors";

const endpoint = "/api/v1/demo";
const protectedPages = ["/workspace/image", "/workspace/video", "/workspace/spatial"];
const unavailable = "Demo access is temporarily unavailable.";
type Session = { authenticated: true; revision: string } | { authenticated: false };

export function DemoGate({ children }: { children: ReactNode }) {
  const path = usePathname();
  if (!portfolioMode || !protectedPages.includes(path)) return children;
  return <Access>{children}</Access>;
}

function Access({ children }: { children: ReactNode }) {
  const [revision, setRevision] = useState<string | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const generation = useRef(0);

  useEffect(() => {
    const controller = new AbortController();
    const close = () => {
      generation.current += 1;
      scopeDemoHistory(null);
      setRevision(null);
    };
    const check = async () => {
      const version = generation.current;
      try {
        const session = await request<Session>(endpoint, { signal: controller.signal });
        if (controller.signal.aborted || generation.current !== version) return;
        const next = session.authenticated ? session.revision : null;
        scopeDemoHistory(next);
        setRevision(next);
        setError((previous) => previous === unavailable ? "" : previous);
      } catch {
        if (!controller.signal.aborted && generation.current === version) {
          close();
          setError(unavailable);
        }
      }
    };
    void check();
    const interval = window.setInterval(check, 15_000);
    window.addEventListener(demoExpired, close);
    return () => {
      controller.abort();
      window.clearInterval(interval);
      window.removeEventListener(demoExpired, close);
    };
  }, []);

  async function change(method: "POST" | "DELETE", code?: FormDataEntryValue | null) {
    generation.current += 1;
    setError("");
    setBusy(true);
    try {
      const session = await request<Session>(endpoint, method === "POST" ? {
        method,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ code }),
      } : { method });
      generation.current += 1;
      const next = session.authenticated ? session.revision : null;
      scopeDemoHistory(next);
      setRevision(next);
    } catch (failure) {
      setError(errorMessage(failure));
    } finally {
      setBusy(false);
    }
  }

  function unlock(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const code = new FormData(event.currentTarget).get("code");
    event.currentTarget.reset();
    void change("POST", code);
  }

  return (
    <>
      {revision ? (
        <div className="tool-row">
          <button disabled={busy} onClick={() => void change("DELETE")}>
            End demo session
          </button>
        </div>
      ) : (
        <form className="panel" onSubmit={unlock}>
          <h1>Private demo access</h1>
          <div className="tool-row">
            <label htmlFor="demo-code">Demo access code</label>
            <input id="demo-code" name="code" type="password" autoComplete="off" required />
            <button className="primary" disabled={busy}>Unlock demo</button>
          </div>
        </form>
      )}
      {error && <p role="alert">{error}</p>}
      {revision && <Fragment key={revision}>{children}</Fragment>}
    </>
  );
}
