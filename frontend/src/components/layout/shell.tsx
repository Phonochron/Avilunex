"use client";

import {
  Activity,
  Aperture,
  ChartNoAxesCombined,
  Contrast,
  Grid2X2,
  History,
  House,
  Menu,
  PanelLeftClose,
  Video,
} from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useTheme } from "next-themes";
import { createContext, useContext, useState, type ReactNode } from "react";
import { useBackend } from "@/hooks/useBackend";
import { useRecent } from "@/hooks/session";
import { showcase } from "@/lib/evidence/mode";
import { Brand } from "./brand";

const paths = [
  ["", "Overview", House],
  ["/image", "Image Intelligence", Aperture],
  ["/video", "Video Intelligence", Video],
  ["/spatial", "Spatial Analytics", Grid2X2],
  ["/lab", "Model Performance Lab", ChartNoAxesCombined],
  ["/system", "System Status", Activity],
] as const;
const navigation = [
  { label: "Flock monitoring", links: paths.slice(0, 4) },
  { label: "Lab & system", links: paths.slice(4) },
];
const Connection = createContext<ReturnType<typeof useBackend> | null>(null);
export function useConnection() {
  const connection = useContext(Connection);
  if (!connection)
    throw new Error("Workspace connection provider unavailable.");
  return connection;
}

export function ThemeButton() {
  const { resolvedTheme, setTheme } = useTheme();
  return (
    <button
      className="icon-button"
      title="Toggle light and dark theme"
      aria-label="Toggle light and dark theme"
      onClick={() => setTheme(resolvedTheme === "dark" ? "light" : "dark")}
    >
      <Contrast size={19} />
    </button>
  );
}

export function Shell({ children }: { children: ReactNode }) {
  return showcase ? <Frame>{children}</Frame> : <ConnectedShell>{children}</ConnectedShell>;
}

function ConnectedShell({ children }: { children: ReactNode }) {
  const connection = useBackend();
  return (
    <Connection.Provider value={connection}>
      <Frame backendStatus={connection.backend.status}>{children}</Frame>
    </Connection.Provider>
  );
}

function Frame({ children, backendStatus }: {
  children: ReactNode;
  backendStatus?: ReturnType<typeof useBackend>["backend"]["status"];
}) {
  const current = usePathname();
  const [latest] = useRecent();
  const [collapsed, setCollapsed] = useState(false);
  const [mobile, setMobile] = useState(false);
  const status = {
    checking: "Checking API",
    ready: "System ready",
    waiting: "Model unavailable",
    offline: "System offline",
  }[backendStatus ?? "offline"];
  return (
      <div className={`workspace ${collapsed ? "collapsed" : ""}`}>
        <a className="skip-link" href="#workspace-main">
          Skip to content
        </a>
        <aside
          id="workspace-nav"
          className={`sidebar ${mobile ? "shown" : ""}`}
        >
          <div className="sidebar-head">
            <Brand />
            <button
              aria-label={
                collapsed ? "Expand navigation" : "Collapse navigation"
              }
              aria-expanded={!collapsed}
              aria-controls="workspace-links"
              className="icon-button sidebar-toggle"
              onClick={() => setCollapsed((value) => !value)}
            >
              <PanelLeftClose size={18} />
            </button>
          </div>
          <nav id="workspace-links" aria-label="Workspace">
            {navigation.map(({ label: section, links }) => (
              <div className="nav-group" key={section}>
                <p className="nav-caption">{section}</p>
                {links.map(([path, label, Icon]) => (
                  <Link
                    key={path}
                    href={`/workspace${path}`}
                    title={label}
                    aria-label={label}
                    onClick={() => setMobile(false)}
                    aria-current={
                      current === `/workspace${path}` ? "page" : undefined
                    }
                  >
                    <span className="nav-icon">
                      <Icon size={17} aria-hidden="true" />
                    </span>
                    <span className="nav-label">{label}</span>
                  </Link>
                ))}
              </div>
            ))}
          </nav>
          {!showcase && (
            <Link
              className="sidebar-shortcut"
              href={latest ? `/workspace/${latest.kind}?job=${latest.id}` : "/workspace/image"}
              aria-label={latest ? "Open latest analysis" : "Start image analysis"}
              title={latest ? "Open latest analysis" : "Start image analysis"}
              onClick={() => setMobile(false)}
            >
              {latest ? <History size={18} aria-hidden="true" /> : <Aperture size={18} aria-hidden="true" />}
              <span>{latest ? "Open latest analysis" : "Start image analysis"}</span>
            </Link>
          )}
        </aside>
        <div className="workspace-body">
          <header className="topbar">
            <button
              className="icon-button mobile-toggle"
              aria-label="Toggle workspace navigation"
              aria-controls="workspace-nav"
              aria-expanded={mobile}
              onClick={() => setMobile((value) => !value)}
            >
              <Menu size={21} />
            </button>
            <span className="breadcrumb">
              {paths.find(([path]) => current === `/workspace${path}`)?.[1]}
            </span>
            <Link
              href="/workspace/system"
              className={`connection ${backendStatus ?? ""}`}
            >
              <span className="dot" />
              {backendStatus ? status : "Standalone showcase"}
            </Link>
            <ThemeButton />
          </header>
          <main id="workspace-main" className="work-content">
            {children}
          </main>
        </div>
      </div>
  );
}
