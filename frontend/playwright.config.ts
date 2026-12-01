import { defineConfig } from "@playwright/test";

const frontend = process.env.PLAYWRIGHT_BASE_URL ?? "http://127.0.0.1:3000";

export default defineConfig({
  testDir: "tests/e2e",
  timeout: 120_000,
  expect: { timeout: 12_000 },
  workers: 1,
  reporter: "list",
  outputDir: "test-results/runs",
  use: {
    baseURL: frontend,
    channel: process.env.PLAYWRIGHT_CHANNEL ?? "chromium",
    viewport: { width: 1440, height: 900 },
    trace: "retain-on-failure",
  },
  webServer: {
    command: "npm run start",
    url: frontend,
    reuseExistingServer: true,
  },
});
