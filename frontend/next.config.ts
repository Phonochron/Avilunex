import type { NextConfig } from "next";
import { resolve } from "node:path";

const showcase = process.env.NEXT_PUBLIC_APP_MODE === "showcase";

const config: NextConfig = {
  output: showcase ? "export" : "standalone",
  ...(showcase && { trailingSlash: true, cleanDistDir: false }),
  distDir: process.env.AVILUNEX_NEXT_DIST_DIR ?? ".next",
  outputFileTracingRoot: resolve(process.cwd(), ".."),
  poweredByHeader: false,
  devIndicators: false,
  turbopack: { root: resolve(process.cwd(), "..") },
};
export default config;
