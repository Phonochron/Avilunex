import { expect, test, type Page } from "@playwright/test";

const code = process.env.AVILUNEX_DEMO_CODE;
const image = process.env.PLAYWRIGHT_IMAGE;
const video = process.env.PLAYWRIGHT_VIDEO;
const portfolio = process.env.PLAYWRIGHT_PORTFOLIO === "1";

async function unlock(page: Page, route: string) {
  await page.goto(route);
  await page.getByLabel("Demo access code").fill(code!);
  await page.getByRole("button", { name: "Unlock demo" }).click();
  await expect(page.getByRole("button", { name: "End demo session" })).toBeVisible();
}

test("portfolio protects real uploads and artifacts across independent sessions", async ({
  page,
  browser,
  baseURL,
}) => {
  test.skip(!portfolio, "Requires the same-origin portfolio API and dashboard");
  if (!code || !image || !video) throw new Error("Provide test code and local media paths");

  await page.goto("/workspace/lab");
  await expect(page.getByRole("heading", { name: "Model Performance Lab" })).toBeVisible();
  await page.goto("/workspace/image");
  await expect(page.getByRole("heading", { name: "Private demo access" })).toBeVisible();
  await expect(page.getByRole("button", { name: "Analyze image" })).toHaveCount(0);
  expect((await page.request.get("/api/v1/jobs/" + "a".repeat(32))).status()).toBe(401);

  await unlock(page, "/workspace/image");
  await page.locator('input[type="file"]').setInputFiles(image);
  const imageResponse = page.waitForResponse((r) => r.url().endsWith("/api/v1/analyze/image"));
  await page.getByRole("button", { name: "Analyze image" }).click();
  const imageResult = await imageResponse;
  expect(imageResult.status()).toBe(200);
  const imageJob = (await imageResult.json()).job_id;

  await page.goto("/workspace/video");
  await page.locator('input[type="file"]').setInputFiles(video);
  const videoResponse = page.waitForResponse((r) => r.url().endsWith("/api/v1/analyze/video"));
  await page.getByRole("button", { name: "Submit video" }).click();
  const submitted = await videoResponse;
  expect(submitted.status()).toBe(202);
  const { id } = await submitted.json();
  const endpoint = `/api/v1/jobs/${id}`;
  await expect.poll(async () => (await (await page.request.get(endpoint)).json()).status, {
    timeout: 50_000,
  }).toBe("SUCCEEDED");
  const result = await (await page.request.get(`${endpoint}/result`)).json();
  const artifacts = [
    ...(Object.values(result.artifact_urls) as string[]),
    `${endpoint}/artifacts/video_summary.json`,
    `/api/v1/jobs/${imageJob}/artifacts/analysis.json`,
  ];
  expect(artifacts.some((path) => path.endsWith("playback.webm"))).toBe(true);
  const range = { Range: "bytes=0-3" };
  for (const path of artifacts) {
    const response = await page.request.get(path, { headers: range });
    expect(response.status()).toBe(206);
    expect(response.headers()["cache-control"]).toBe("private, no-store");
  }
  const player = page.locator('video:not([aria-label="Original video preview"])').last();
  await expect.poll(() => player.evaluate((element: HTMLVideoElement) => element.readyState)).toBeGreaterThan(0);
  await player.evaluate((element: HTMLVideoElement) => { element.currentTime = 1; });
  await expect.poll(() => player.evaluate((element: HTMLVideoElement) => element.currentTime)).toBeCloseTo(1);
  const download = page.waitForEvent("download");
  await page.getByRole("button", { name: "timeseries", exact: true }).click();
  expect((await download).suggestedFilename()).toBe("timeseries.csv");

  const other = await browser.newContext({ baseURL });
  try {
    const stranger = await other.newPage();
    await unlock(stranger, "/workspace/video");
    for (const path of [endpoint, `${endpoint}/result`, `/api/v1/jobs/${imageJob}`, ...artifacts]) {
      expect((await stranger.request.get(path, { headers: range })).status()).toBe(404);
    }
    expect((await stranger.request.post(`${endpoint}/cancel`, {
      headers: { Origin: baseURL!, "X-Avilunex-CSRF": "1" },
    })).status()).toBe(404);
  } finally {
    await other.close();
  }
  await page.getByRole("button", { name: "End demo session" }).click();
  await expect(page.getByRole("heading", { name: "Private demo access" })).toBeVisible();
  expect((await page.request.get(endpoint)).status()).toBe(401);
});
