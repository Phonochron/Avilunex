import { mkdir } from "node:fs/promises";
import { expect, test, type Page } from "@playwright/test";

const api = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000";
const evidence = process.env.AVILUNEX_E2E_SCREENSHOTS ?? "test-results/visual";
const jobId = "a".repeat(32);

async function capture(page: Page, label: string) {
  await mkdir(evidence, { recursive: true });
  await page.evaluate(() => document.fonts.ready.then(() => undefined));
  await page.screenshot({
    path: `${evidence}/${label}.png`,
    animations: "disabled",
    fullPage: label.startsWith("landing-"),
  });
}

test("approved sidebar appearance in both themes", async ({ page }) => {
  test.skip(process.platform !== "win32" || process.env.PLAYWRIGHT_CHANNEL !== "msedge",
    "The approved screenshots use Windows Edge font rendering.");
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.addInitScript(() => localStorage.setItem("theme", "dark"));
  await page.goto("/workspace");
  const sidebar = page.locator(".sidebar");
  await expect(sidebar.getByRole("link", { name: "Start image analysis" })).toBeVisible();
  await page.evaluate(() => document.fonts.ready.then(() => undefined));
  await expect(sidebar).toHaveScreenshot("approved-sidebar-dark.png");
  await page.getByRole("button", { name: "Toggle light and dark theme" }).click();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  await expect(sidebar).toHaveScreenshot("approved-sidebar-light.png");
});

test("landing, application routes, theme and responsive navigation", async ({
  page,
}) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto("/");
  await expect(page.getByRole("heading", { level: 1 })).toContainText(
    "See the flock",
  );
  await expect(page.getByAltText(/research hen house/)).toBeVisible();
  await expect
    .poll(() =>
      page
        .getByAltText(/research hen house/)
        .evaluate((image: HTMLImageElement) => image.naturalWidth),
    )
    .toBeGreaterThan(0);
  const hero = await page.locator(".hero").boundingBox();
  const metrics = await page.getByRole("region", { name: "Historical evaluation results" }).boundingBox();
  const illustration = await page.getByAltText(/research hen house/).boundingBox();
  expect(hero).not.toBeNull();
  expect(metrics).not.toBeNull();
  expect(illustration).not.toBeNull();
  expect(illustration!.y).toBeGreaterThan(metrics!.y + metrics!.height);
  await capture(page, "landing-dark");
  await page.getByRole("link", { name: "Open workspace" }).first().click();
  await expect(page.getByRole("heading", { level: 1 })).toContainText(
    "Overview",
  );
  await expect(page.getByRole("link", { name: "System ready" })).toBeVisible();
  await capture(page, "overview-dark");
  await page
    .getByRole("button", { name: "Toggle light and dark theme" })
    .click();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  await page.reload();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  await capture(page, "overview-light");
  await page.goto("/");
  await expect(page.getByAltText(/research hen house/)).toBeVisible();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  await capture(page, "landing-light");
  await page.goto("/workspace");
  await page
    .getByRole("button", { name: "Toggle light and dark theme" })
    .click();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  const collapse = page.getByRole("button", { name: "Collapse navigation" });
  await page.keyboard.press("Tab");
  await collapse.focus();
  expect(
    await collapse.evaluate((button) => button.matches(":focus-visible")),
  ).toBe(true);
  await collapse.press("Enter");
  await expect(
    page.getByRole("button", { name: "Expand navigation" }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Expand navigation" }).click();
  await page.emulateMedia({ reducedMotion: "no-preference" });
  await expect(page.locator(".ambient > span")).toHaveCSS(
    "animation-name",
    "daylight",
  );
  await page.emulateMedia({ reducedMotion: "reduce" });
  await expect(page.locator(".ambient > span")).toHaveCSS(
    "animation-name",
    "none",
  );

  const pages = [
    ["/workspace/image", "Image Intelligence"],
    ["/workspace/video", "Video Intelligence"],
    ["/workspace/spatial", "Spatial Analytics"],
    ["/workspace/lab", "Model Performance Lab"],
    ["/workspace/system", "System Status"],
  ] as const;
  for (const [width, height] of [
    [1440, 900],
    [1280, 800],
    [768, 1024],
    [390, 844],
  ]) {
    await page.setViewportSize({ width, height });
    for (const [path, heading] of pages) {
      await page.goto(path);
      await expect(
        page.getByRole("heading", { name: heading, exact: true }),
      ).toBeVisible();
      expect(
        await page.evaluate(() => document.documentElement.scrollWidth),
      ).toBeLessThanOrEqual(width);
    }
  }
  await capture(page, "system-mobile");
  await page
    .getByRole("button", { name: "Toggle workspace navigation" })
    .focus();
  await page.keyboard.press("Enter");
  await page
    .getByRole("navigation", { name: "Workspace" })
    .getByRole("link", { name: "Image Intelligence" })
    .click();
  await expect(
    page.getByRole("heading", { name: "Image Intelligence" }),
  ).toBeVisible();
  await expect(
    page.getByRole("navigation", { name: "Workspace" }),
  ).toBeHidden();
  await capture(page, "image-mobile");
  await page.goto("/");
  await capture(page, "landing-mobile");
  expect(errors).toEqual([]);
});

test("model lab and system status use the running API", async ({ page }) => {
  await page.goto("/workspace/lab");
  await expect(
    page.getByRole("cell", { name: "YOLO11n calibrated", exact: true }),
  ).toBeVisible();
  await expect(
    page.getByRole("cell", { name: "YOLO11s", exact: true }),
  ).toBeVisible();
  await capture(page, "model-lab");
  await page.getByRole("button", { name: "Generalization" }).click();
  await expect(
    page.getByRole("cell", { name: "Test", exact: true }),
  ).toHaveCount(2);
  await page.getByRole("button", { name: "Runtime" }).click();
  await expect(
    page.getByRole("cell", { name: "ONNX CPU", exact: true }),
  ).toBeVisible();
  await page.getByRole("button", { name: "P95", exact: true }).click();
  await expect(
    page.getByRole("button", { name: "P95", exact: true }),
  ).toHaveAttribute("aria-pressed", "true");
  await capture(page, "model-runtime");
  await page.goto("/workspace/system");
  await expect(page.getByRole("link", { name: "System ready" })).toBeVisible();
  await expect(page.getByText("Checkpoint SHA-256")).toBeVisible();
  await expect(page.getByText(/[0-9a-f]{64}/)).toBeVisible();
  await capture(page, "system-desktop");
});

test("backend offline disables submission and recovers after reconnection", async ({
  page,
}) => {
  await page.route(`${api}/health`, (route) => route.abort());
  await page.goto("/workspace/image");
  await expect(page.getByRole("link", { name: "System offline" })).toBeVisible();
  await page.getByLabel("image file").setInputFiles({
    name: "test.jpg",
    mimeType: "image/jpeg",
    buffer: Buffer.from("invalid"),
  });
  await expect(page.getByRole("button", { name: /^Analyze/ })).toBeDisabled();
  await page.unroute(`${api}/health`);
  await expect(page.getByRole("link", { name: "System ready" })).toBeVisible({
    timeout: 25_000,
  });
  await expect(page.getByRole("button", { name: /^Analyze/ })).toBeEnabled();
});

test("valid image inference, artifact switching and spatial exploration", async ({
  page,
}) => {
  const file = process.env.AVILUNEX_E2E_IMAGE;
  test.skip(!file, "Set AVILUNEX_E2E_IMAGE to a local poultry image.");
  await page.goto("/workspace/image");
  await page.getByLabel("image file").setInputFiles(file!);
  await expect(
    page.getByRole("img", { name: "Original preview" }),
  ).toBeVisible();
  const analysis = page.waitForResponse(
    (response) =>
      response.url() === `${api}/api/v1/analyze/image` &&
      response.request().method() === "POST",
  );
  await page.getByRole("button", { name: /^Analyze/ }).click();
  const response = await analysis;
  expect(response.ok()).toBe(true);
  const result = await response.json();
  expect(result.counting.visible_count).toBeGreaterThan(0);
  expect(
    result.grid.counts.flat().reduce((a: number, b: number) => a + b, 0),
  ).toBe(result.counting.visible_count);
  await expect(page.getByText("Analysis complete")).toBeVisible();
  for (const name of ["Grid", "Density", "Detections"]) {
    await page.getByRole("button", { name, exact: true }).click();
    await expect
      .poll(() =>
        page
          .getByAltText(`${name} preview`)
          .evaluate((image: HTMLImageElement) => image.naturalWidth),
      )
      .toBeGreaterThan(0);
  }
  await page.getByRole("button", { name: "Boxes only" }).click();
  await expect
    .poll(() =>
      page
        .getByRole("img", { name: "Detections with boxes only" })
        .evaluate((canvas: HTMLCanvasElement) => canvas.width),
    )
    .toBe(result.image.width);
  await page.getByRole("button", { name: "Detections", exact: true }).click();
  await page.getByRole("button", { name: "Zoom in" }).click();
  await expect(page.getByRole("button", { name: "Zoom out" })).toBeEnabled();
  await page.getByRole("button", { name: "Reset view" }).click();
  await capture(page, "image-real");
  const download = page.waitForEvent("download");
  await page.getByRole("button", { name: "Analysis JSON" }).click();
  expect((await download).suggestedFilename()).toBe("analysis.json");
  await page.getByRole("link", { name: "Explore spatial result" }).click();
  await expect(page.getByAltText("Relative density overlay")).toBeVisible();
  await page.locator(".cells button").first().click();
  await expect(page.locator(".cells button").first()).toHaveAttribute(
    "aria-pressed",
    "true",
  );
  await capture(page, "spatial-real");
  test
    .info()
    .annotations.push({
      type: "live-image",
      description: `${result.counting.visible_count} detections, conserved grid counts`,
    });
});

test("invalid image feedback combines client and server checks", async ({
  page,
}) => {
  await page.goto("/workspace/image");
  await page
    .getByLabel("image file")
    .setInputFiles({
      name: "invalid.txt",
      mimeType: "text/plain",
      buffer: Buffer.from("invalid"),
    });
  await expect(page.getByText("Select a JPEG or PNG image.")).toBeVisible();
  await page
    .getByLabel("image file")
    .setInputFiles({
      name: "invalid.jpg",
      mimeType: "image/jpeg",
      buffer: Buffer.from("invalid"),
    });
  const blocked = page.waitForResponse(
    (response) =>
      response.url().endsWith("/analyze/image") &&
      response.request().method() === "POST",
  );
  await page.getByRole("button", { name: /^Analyze/ }).click();
  expect((await blocked).status()).toBe(422);
  await expect(
    page.getByRole("alert").filter({ hasText: /image/i }),
  ).toBeVisible();
});

test("real video job, persistence, artifacts, playback and source-time seeking", async ({
  page,
  request,
}) => {
  const file = process.env.AVILUNEX_E2E_VIDEO;
  test.skip(!file, "Set AVILUNEX_E2E_VIDEO to local MP4 footage.");
  await page.goto("/workspace/video");
  await expect(page.getByLabel("Sampling rate")).toHaveValue("2");
  await page.getByLabel("video file").setInputFiles(file!);
  const submit = page.waitForResponse(
    (response) =>
      response.url().endsWith("/analyze/video") &&
      response.request().method() === "POST",
  );
  await page.getByRole("button", { name: "Submit video" }).click();
  const queued = await submit;
  expect(queued.status()).toBe(202);
  const { id } = await queued.json();
  await expect(page.getByText(id, { exact: true })).toBeVisible();
  await page.reload();
  await expect(page.getByText("SUCCEEDED", { exact: true })).toBeVisible({
    timeout: 100_000,
  });
  const summaryResponse = await request.get(`${api}/api/v1/jobs/${id}/result`);
  expect(summaryResponse.ok()).toBe(true);
  const summary = await summaryResponse.json();
  expect(summary.analyzed_frames).toBeGreaterThan(0);
  expect(summary.browser_playback.decoded_frames).toBe(summary.export.decoded_frames);
  const rowsResponse = await request.get(`${api}${summary.artifact_urls.frame_analytics}`);
  expect(rowsResponse.ok()).toBe(true);
  const rows = (await rowsResponse.text()).trim().split("\n").map(line => JSON.parse(line));
  expect(rows).toHaveLength(summary.analyzed_frames);
  for (const [index, row] of rows.entries()) {
    if (index > 0) expect(row.timestamp_seconds).toBeGreaterThan(rows[index - 1].timestamp_seconds);
    if (row.status !== "OK") continue;
    expect(row.grid.counts.flat().reduce((total: number, count: number) => total + count, 0)).toBe(row.visible_count);
    if (row.concentration_index !== null) {
      expect(row.concentration_index).toBeGreaterThanOrEqual(0);
      expect(row.concentration_index).toBeLessThanOrEqual(1);
    }
  }
  for (const name of [
    "video_summary.json",
    "frame_analytics.jsonl",
    "timeseries.csv",
    "annotated.mp4",
    "playback.webm",
  ]) {
    const result = await request.get(
      `${api}/api/v1/jobs/${id}/artifacts/${name}`,
      { headers: { Range: "bytes=0-255" } },
    );
    expect(result.status(), name).toBe(206);
  }
  const video = page.getByLabel("Annotated playback");
  await expect(video).toBeVisible();
  await expect
    .poll(() => video.evaluate((node: HTMLVideoElement) => node.duration))
    .toBeGreaterThan(0);
  await video.evaluate(async (node: HTMLVideoElement) => {
    node.muted = true;
    await node.play();
  });
  await expect
    .poll(() => video.evaluate((node: HTMLVideoElement) => node.currentTime))
    .toBeGreaterThan(0.2);
  await video.evaluate((node: HTMLVideoElement) => node.pause());
  const seek = page.getByLabel("Jump to source timestamp");
  await seek.selectOption({ index: 7 });
  await expect
    .poll(() => video.evaluate((node: HTMLVideoElement) => node.currentTime))
    .toBeCloseTo(6 / summary.export.timing_fps, 2);
  await capture(page, "video-real");
  await video.scrollIntoViewIfNeeded();
  await capture(page, "video-playback");
  await page
    .getByRole("heading", { name: "Visible count over source time" })
    .scrollIntoViewIfNeeded();
  await capture(page, "video-timeline");
  await page.getByRole("link", { name: "Explore spatial result" }).click();
  await expect(page.getByLabel("Source timestamp")).toBeVisible();
  await page.getByLabel("Source timestamp").selectOption({ index: 2 });
  await expect(
    page.getByRole("heading", { name: "Spatial change timeline" }),
  ).toBeVisible();
  await capture(page, "spatial-video");
  await page.setViewportSize({ width: 390, height: 844 });
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
  await capture(page, "spatial-video-mobile");
  test
    .info()
    .annotations.push({
      type: "live-video",
      description: `${summary.analyzed_frames} samples, ${summary.performance.total_seconds} s, WebM playback and HTTP 206 verified`,
    });
});

test("mocked partial, failed and cancelled job states", async ({ page, baseURL }) => {
  let status = "PARTIAL";
  let cancelCalled = false;
  const endpoint = `${api}/api/v1/jobs/${jobId}`;
  await page.route(`${endpoint}**`, async (route) => {
    const path = new URL(route.request().url()).pathname;
    const headers = { "Access-Control-Allow-Origin": new URL(baseURL!).origin };
    if (path.endsWith("/result"))
      return route.fulfill({
        status: 404,
        headers,
        json: { error: { message: "No result available" } },
      });
    if (path.endsWith("/cancel")) {
      cancelCalled = true;
      status = "CANCELLED";
    }
    return route.fulfill({
      headers,
      json: {
        id: jobId,
        kind: "video",
        status,
        analyzed_frames: 0,
        progress: null,
        reason: "test_fixture",
      },
    });
  });
  for (const state of ["PARTIAL", "FAILED", "RUNNING"]) {
    status = state;
    await page.goto(`/workspace/video?job=${jobId}`);
    await expect(page.getByText(state, { exact: true })).toBeVisible();
    if (state !== "RUNNING")
      await expect(
        page.getByText("No result artifact is available for this job."),
      ).toBeVisible();
  }
  await page.getByRole("button", { name: "Cancel job" }).click();
  await expect(page.getByText("CANCELLED", { exact: true })).toBeVisible();
  expect(cancelCalled).toBe(true);
});
