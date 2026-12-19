import { readFile } from "node:fs/promises";
import { expect, test, type Page } from "@playwright/test";
import source from "../src/data/guidedFixture.json" with { type: "json" };

const sampleDirectory = new URL("../../../dist/cedar-trace/", import.meta.url);

async function openPreview(page: Page) {
  await page.goto("/");
  await page.getByRole("button", { name: "Open interface preview" }).click();
  await page.getByRole("button", { name: "Open exact fixture" }).click();
}

test("walk through the real Cedar Trace replay and inspect both evidence paths", async ({ page }) => {
  const requests: string[] = [];
  await page.route("**/*", async (route) => {
    const url = new URL(route.request().url());
    if (url.origin !== "http://127.0.0.1:4420" || route.request().method() !== "GET") {
      requests.push(url.origin);
      return route.abort();
    }
    return route.continue();
  });
  await openPreview(page);
  for (const name of ["Start with model evidence", "Review synthetic storm cases", "Review GI opportunities", "Review teaching objectives"]) {
    await page.getByRole("button", { name }).first().click();
  }
  await page.getByRole("button", { name: "Inspect ALT-017" }).click();
  const rail = page.getByRole("complementary", { name: "Evidence details" });
  await expect(rail.getByText(/long-duration 2.5 in event · 3.14 → 3.21 cfs/)).toBeVisible();
  const runs = source.alternatives.find(({ id }) => id === "ALT-017")!.storm_runs;
  for (const [label, storm] of [["Peak", "synthetic_long_2_5in"], ["Volume", "synthetic_stress_4in"]]) {
    const run = runs.find((entry) => entry.storm_id === storm)!;
    for (const [field, value] of [["run", run.run_id], ["input", run.input_sha256.slice(0, 8)], ["output", run.output_sha256.slice(0, 8)]]) {
      const record = rail.locator("dl > div").filter({ has: page.getByText(`${label} ${field}`, { exact: true }) });
      await expect(record).toContainText(value);
    }
  }
  await rail.getByRole("button", { name: "Close evidence rail" }).click();
  await page.getByRole("button", { name: "Review verified replay" }).click();
  await page.getByRole("button", { name: "Compare pinned alternatives" }).first().click();
  const matrix = page.locator("#acceptance-matrix");
  await expect(matrix.getByRole("row").filter({ hasText: "Candidate to carry forward" })).toHaveCount(1);
  await expect(matrix.getByRole("row").filter({ hasText: "ALT-207" })).toContainText("Candidate to carry forward");
  await page.getByRole("button", { name: "Prepare learning evidence" }).click();
  const download = page.getByRole("button", { name: "Download learning summary" });
  await expect(download).toBeEnabled();
  const pending = page.waitForEvent("download");
  await download.click();
  const file = await pending;
  expect(JSON.parse(await readFile(await file.path(), "utf8"))).toEqual(source);
  expect(requests).toEqual([]);
});

test.describe("standalone sample", () => {
  test.use({ javaScriptEnabled: false });
  for (const width of [390, 1280]) {
    test(`four designs and 16 storms stay readable at ${width}px`, async ({ page }) => {
      await page.setViewportSize({ width, height: 800 });
      await page.goto(new URL("index.html", sampleDirectory).href);
      await expect(page.getByText(/Synthetic teaching data only/)).toBeVisible();
      await expect(page.getByRole("table")).toHaveCount(2);
      await expect(page.locator("tbody tr")).toHaveCount(20);
      const rows = page.getByRole("table", { name: /Outfall peaks/ }).getByRole("row");
      const caution = rows.filter({ hasText: "ALT-017" }).filter({ hasText: "long-duration" });
      await expect(caution).toContainText("3.14 → 3.21");
      await expect(caution).toContainText("Peak rule");
      expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width);
      const href = await page.getByRole("link").getAttribute("href");
      const data = JSON.parse(await readFile(new URL(href!, sampleDirectory), "utf8"));
      expect(data.designs.map((item: { id: string }) => item.id)).toEqual(source.teaching_alternative_ids);
    });
  }
});

for (const fault of ["missing", "rejected", "stale decision", "stale volume", "negative cost"]) {
  test(`the workspace withholds the replay on ${fault} evidence`, async ({ page }) => {
    const fixture = structuredClone(source);
    const item = fixture.alternatives.find(({ id }) => id === "ALT-207")!;
    if (fault === "missing") item.storm_runs.pop();
    if (fault === "rejected") item.storm_runs[0].qa_status = "rejected";
    if (fault === "stale decision") item.present_value_cost_thousand_usd = 200.001;
    if (fault === "stale volume") item.storm_runs[0].outfall_volume_million_gallons += 1;
    if (fault === "negative cost") item.present_value_cost_thousand_usd = -200;
    await page.route("**/assets/guidedFixture-*.js", (route) => route.fulfill({
      contentType: "application/javascript",
      body: `export default ${JSON.stringify(fixture)};`,
    }));
    await openPreview(page);
    await expect(page.getByRole("alert")).toContainText(/needs one run|failed QA|screening checks disagree/);
    await expect(page.getByRole("navigation", { name: "Project workflow" })).toHaveCount(0);
    await expect(page.getByRole("button", { name: "Download learning summary" })).toHaveCount(0);
  });
}
