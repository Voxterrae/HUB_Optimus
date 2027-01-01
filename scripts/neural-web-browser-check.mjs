import assert from "node:assert/strict";
import { mkdir, writeFile } from "node:fs/promises";
import { createRequire } from "node:module";
import { chromium, firefox, webkit } from "playwright";

const require = createRequire(import.meta.url);
const axePath = require.resolve("axe-core");
const browserName = process.env.NEURAL_BROWSER;
const baseURL = process.env.NEURAL_BASE_URL ?? "http://127.0.0.1:4173/neural/";
const browserTypes = { chromium, firefox, webkit };
assert.ok(browserTypes[browserName], `Unsupported browser: ${browserName}`);

const browser = await browserTypes[browserName].launch({ headless: true });
const report = {
  browser: browserName,
  baseURL,
  timestamp: new Date().toISOString(),
  checks: {},
  accessibility: null
};

try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
  const errors = [];
  page.on("pageerror", error => errors.push(error.message));
  const response = await page.goto(baseURL, { waitUntil: "networkidle" });
  assert.equal(response?.status(), 200, "Neural page must return HTTP 200");
  assert.equal(await page.title(), "Neural Fabric — HUB Optimus");
  assert.equal(await page.locator("html").getAttribute("lang"), "es");
  assert.equal(await page.locator("#evidence-rows tr").count(), 4);
  report.checks.pageLoad = "PASS";

  // Keyboard-only path: skip link, then focus and activate an evidence row.
  await page.keyboard.press("Tab");
  assert.equal(await page.evaluate(() => document.activeElement?.className), "skip-link");
  await page.keyboard.press("Enter");
  const secondEvidenceRow = page.locator("#evidence-rows tr").nth(1);
  await secondEvidenceRow.focus();
  assert.equal(await secondEvidenceRow.evaluate(node => document.activeElement === node), true);
  await page.keyboard.press("Space");
  assert.equal(await page.locator("#detail-id").textContent(), "EVT-REL-002");
  report.checks.keyboardNavigation = "PASS";

  // Search and filter must keep the detail projection aligned with visible rows.
  await page.locator("#search-input").fill("no-such-reference");
  assert.equal(await page.locator("#evidence-rows tr").count(), 0);
  assert.equal(await page.locator("#detail-title").textContent(), "Sin selección");
  await page.locator("#search-input").fill("");
  await page.locator("#status-filter").selectOption("unknown");
  assert.equal(await page.locator("#evidence-rows tr").count(), 1);
  assert.equal(await page.locator("#detail-status").textContent(), "Unknown");
  report.checks.filterAndDetailConsistency = "PASS";

  // Timeout semantics must remain explicitly unknown.
  await page.locator("#reset-lab").click();
  await page.locator("#emit-timeout").click();
  assert.equal(await page.locator("#detail-status").textContent(), "Unknown");
  assert.equal(await page.locator("#unknown-count").textContent(), "02");
  report.checks.timeoutSemantics = "PASS";

  // Check representative desktop, tablet and mobile widths for horizontal overflow.
  const responsive = [];
  for (const width of [1440, 900, 620, 390, 320]) {
    await page.setViewportSize({ width, height: 900 });
    const dimensions = await page.evaluate(() => ({
      viewport: document.documentElement.clientWidth,
      content: document.documentElement.scrollWidth,
      offenders: [...document.querySelectorAll("body *")].map(node => {
        const rect = node.getBoundingClientRect();
        return { tag: node.tagName, id: node.id, className: typeof node.className === "string" ? node.className : "", left: Math.round(rect.left), right: Math.round(rect.right), width: Math.round(rect.width), scrollWidth: node.scrollWidth, clientWidth: node.clientWidth };
      }).filter(item => item.right > document.documentElement.clientWidth + 1 || item.left < -1 || item.scrollWidth > item.clientWidth + 2).slice(0, 20)
    }));
    responsive.push({ width, ...dimensions, horizontalOverflow: dimensions.content > dimensions.viewport });
  }
  report.checks.responsiveWidths = responsive;
  assert.ok(responsive.every(item => !item.horizontalOverflow),
    `Horizontal overflow detected: ${JSON.stringify(responsive.filter(item => item.horizontalOverflow))}`);
  report.checks.responsiveLayout = "PASS";

  // Automated axe-core scan using WCAG 2.2 A/AA rules; manual AT review remains separate.
  await page.setViewportSize({ width: 1440, height: 1000 });
  await page.addScriptTag({ path: axePath });
  const axe = await page.evaluate(async () => window.axe.run(document, {
    runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"] }
  }));
  report.accessibility = {
    passes: axe.passes.length,
    incomplete: axe.incomplete.length,
    violations: axe.violations.map(item => ({
      id: item.id,
      impact: item.impact,
      description: item.description,
      help: item.help,
      nodes: item.nodes.map(node => ({
        target: node.target,
        failureSummary: node.failureSummary
      }))
    }))
  };
  assert.equal(axe.violations.length, 0,
    `axe detected WCAG A/AA violations: ${axe.violations.map(item => item.id).join(", ")}`);
  report.checks.axeWCAG22AA = "PASS";

  assert.deepEqual(errors, [], "Browser runtime must not emit uncaught page errors");
  report.checks.runtimeErrors = "PASS";
} catch (error) {
  report.failure = error.stack ?? String(error);
  throw error;
} finally {
  await mkdir("artifacts", { recursive: true });
  await writeFile(`artifacts/neural-web-${browserName}-audit.json`, JSON.stringify(report, null, 2));
  await browser.close();
}
