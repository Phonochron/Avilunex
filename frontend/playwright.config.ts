import { defineConfig } from "@playwright/test";

const frontend = process.env.PLAYWRIGHT_BASE_URL ?? "http://127.0.0.1:3000";
const channel = process.env.PLAYWRIGHT_CHANNEL ?? "chromium";
const port = new URL(frontend).port || "80";

export default defineConfig({
  testDir: "tests/e2e",
  timeout: 120_000,
  expect: { timeout: 12_000 },
  workers: 1,
  reporter: "list",
  outputDir: "test-results/runs",
  use: {
    baseURL: frontend,
    ...(channel === "firefox" || channel === "webkit"
      ? { browserName: channel }
      : { channel }),
    viewport: { width: 1440, height: 900 },
    trace: "retain-on-failure",
  },
  webServer: {
    command: process.env.PLAYWRIGHT_SHOWCASE === "1"
      ? `python -m http.server ${port} --bind 127.0.0.1 --directory out`
      : "npm run start",
    url: frontend,
    reuseExistingServer: true,
  },
});
