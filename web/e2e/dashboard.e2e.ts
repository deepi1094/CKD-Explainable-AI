/**
 * The built page in a real browser. Run with `npm run e2e` after `npm run build`.
 * Uses the installed Chrome, so nothing is downloaded.
 */
import AxeBuilder from "@axe-core/playwright";
import { chromium, type Browser, type BrowserContextOptions, type Page } from "playwright-core";
import { afterAll, afterEach, beforeAll, describe, expect, it } from "vitest";

const PAGE = new URL("../../dashboard/static/index.html", import.meta.url).href;
const VIEWS = ["filter", "person", "drivers", "evidence", "method"];
let browser: Browser;
let page: Page;
let errors: string[];

beforeAll(async () => {
  browser = await chromium.launch({ channel: "chrome" });
});
afterAll(() => browser.close());
afterEach(async () => {
  expect(errors).toEqual([]);
  await page.context().close();
});

async function open(view: string, options: BrowserContextOptions = {}) {
  const context = await browser.newContext({ viewport: { width: 1280, height: 900 }, ...options });
  page = await context.newPage();
  errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("console", (message) => message.type() === "error" && errors.push(message.text()));
  await page.goto(`${PAGE}#${view}`);
  await page.locator("h1:visible").waitFor();
}
const tab = (name: string) => page.getByRole("button", { name, exact: true }).click();

describe.each(VIEWS)("%s", (view) => {
  it("has no accessibility violations", async () => {
    await open(view, { reducedMotion: "reduce" });
    const { violations } = await new AxeBuilder({ page }).analyze();
    expect(violations.map((v) => `${v.id}: ${v.nodes.map((n) => n.target).join(" ")}`)).toEqual([]);
  });

  it.each([320, 390, 768])("fits a %i px screen", async (width) => {
    await open(view, { viewport: { width, height: 800 } });
    const extra = await page.evaluate(
      () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
    );
    expect(extra).toBe(0);
  });

  it("fits after the window is made narrow", async () => {
    await open(view);
    await page.setViewportSize({ width: 390, height: 800 });
    await page.waitForTimeout(150);
    const extra = await page.evaluate(
      () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
    );
    expect(extra).toBe(0);
  });

  it("fits with text at twice the size", async () => {
    await open(view);
    await page.addStyleTag({ content: "html { font-size: 200% }" });
    await page.waitForTimeout(150);
    const extra = await page.evaluate(
      () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
    );
    expect(extra).toBe(0);
  });
});

describe("using it", () => {
  it("keeps answers while another view is open", async () => {
    await open("person");
    await page.getByLabel("Age", { exact: true }).fill("81.5");
    await tab("How good it is");
    await tab("Try a person");
    expect(await page.getByLabel("Age", { exact: true }).inputValue()).toBe("81.5");
  });

  it("moves the cut-off with the keyboard and carries it to the person", async () => {
    await open("filter");
    await page.getByRole("button", { name: "Coarse, 50%" }).click();
    await page.getByLabel("Hold back anyone").press("ArrowRight");
    await tab("Try a person");
    expect(await page.getByRole("status").textContent()).toContain("50.1% cut-off");
  });

  it("shows one age group at a time", async () => {
    await open("filter");
    await page.getByRole("button", { name: "18 to 39" }).click();
    expect(await page.locator("h1:visible").textContent()).toContain("people aged 18 to 39");
  });

  it("stays readable when the filter holds nobody", async () => {
    await open("filter");
    await page.getByLabel("Hold back anyone").press("End");
    expect(await page.locator("main").innerText()).not.toMatch(/NaN|undefined|null/);
  });

  it("follows the back button", async () => {
    await open("filter");
    await tab("Method and limits");
    await page.goBack();
    await page.locator("#filter-title").waitFor();
  });

  it("keeps a tapped dot's note on a touch screen", async () => {
    await open("filter", { hasTouch: true, isMobile: true, reducedMotion: "reduce", viewport: { width: 390, height: 844 } });
    const box = (await page.locator("canvas").boundingBox())!;
    await page.touchscreen.tap(box.x + 6, box.y + box.height / 2 - 24);
    await page.waitForTimeout(200);
    expect(await page.locator(".dot-note").count()).toBe(1);
  });

  it("reads charts with the keyboard", async () => {
    await open("evidence");
    const chart = page.getByRole("slider", { name: /Finding cases/ });
    await chart.focus();
    await chart.press("End");
    expect(await chart.getAttribute("aria-valuetext")).toContain("100% at 100%");
  });
});
