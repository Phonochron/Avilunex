import { expect, test } from "@playwright/test";

test("showcase renders historical evidence without inference traffic", async ({ page, baseURL }) => {
  test.skip(process.env.PLAYWRIGHT_SHOWCASE !== "1", "Requires a showcase build");
  const unexpected: string[] = [];
  page.on("request", (request) => {
    const url = new URL(request.url());
    if (url.origin !== baseURL || /^\/(api|health|ready)(\/|$)/.test(url.pathname))
      unexpected.push(request.url());
  });
  for (const [path, title] of [
    ["/", "See the flock"], ["/workspace", "Overview"], ["/workspace/image", "Image Intelligence"],
    ["/workspace/video", "Video Intelligence"], ["/workspace/spatial", "Spatial Analytics"],
    ["/workspace/lab", "Model Performance Lab"], ["/workspace/system", "System Status"],
  ]) {
    await page.goto(path);
    await expect(page.getByRole("heading", { level: 1 })).toContainText(title);
    await expect(page.locator('input[type="file"]')).toHaveCount(0);
    if (path !== "/") await expect(page.getByRole("link", { name: "Standalone showcase" })).toBeVisible();
    if (path === "/workspace/lab")
      await expect(page.getByRole("cell", { name: "YOLO11n calibrated", exact: true })).toBeVisible();
  }
  await page.setViewportSize({ width: 390, height: 844 });
  await page.getByRole("button", { name: "Toggle workspace navigation" }).click();
  await expect(page.getByRole("navigation", { name: "Workspace" })).toBeVisible();
  const mode = await page.locator("html").getAttribute("data-theme");
  await page.getByRole("button", { name: "Toggle light and dark theme" }).click();
  await expect(page.locator("html")).not.toHaveAttribute("data-theme", mode ?? "dark");
  const updated = await page.locator("html").getAttribute("data-theme");
  await page.reload();
  await expect(page.locator("html")).toHaveAttribute("data-theme", updated ?? "light");
  expect(unexpected).toEqual([]);
});
