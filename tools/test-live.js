/* 线上部署冒烟测试：真实 GitHub Pages 站点，不注入夹具。 */
const fs = require("fs");
const path = require("path");
const assert = require("assert");
const { webkit } = require("playwright-core");

const LIVE = process.argv[2] || "https://lmq-star.github.io/modern-history-review/";
const OUT = path.join(path.resolve(__dirname, ".."), "test-results");

function webkitExe() {
  if (process.env.WEBKIT_EXE && fs.existsSync(process.env.WEBKIT_EXE)) return process.env.WEBKIT_EXE;
  const base = path.join(process.env.LOCALAPPDATA || "", "ms-playwright");
  if (!fs.existsSync(base)) return undefined;
  for (const d of fs.readdirSync(base).filter((n) => n.startsWith("webkit-")).sort().reverse()) {
    const p = path.join(base, d, "Playwright.exe");
    if (fs.existsSync(p)) return p;
  }
  return undefined;
}

(async function main() {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await webkit.launch({ headless: true, executablePath: webkitExe() });
  const context = await browser.newContext({
    viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, locale: "zh-CN"
  });
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", (e) => errors.push(String(e)));
  page.on("console", (m) => { if (m.type() === "error") errors.push("console: " + m.text()); });

  const resp = await page.goto(LIVE, { waitUntil: "networkidle", timeout: 60000 });
  assert(resp && resp.status() === 200, "live HTTP status");
  await page.waitForSelector("#main .page");
  const text = await page.locator("#main").innerText();
  assert(text.includes("南华大学 · 沛沛专属"), "live profile");
  assert(text.includes("目标"), "live target");
  assert(text.includes("按章刷题"), "live chapter section");
  assert(text.includes("冲刺计划"), "live sprint plan");
  assert(text.includes("看题背答案"), "live read-through entry");

  const liveData = await page.evaluate(() => {
    const D = window.__MH_TEST__.getData();
    return { items: D.items.length, terms: D.terms.length, notes: D.notes.length, version: D.meta.version };
  });
  assert.strictEqual(liveData.items, 2020, "live item count");
  assert.strictEqual(liveData.terms, 513, "live term count");
  assert.strictEqual(liveData.notes, 54, "live note count");
  assert.strictEqual(liveData.version, "1.0.0", "live data version");

  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  assert(overflow <= 1, "live mobile overflow: " + overflow);

  const sw = await page.evaluate(async () => {
    if (!("serviceWorker" in navigator)) return "unsupported";
    const reg = await Promise.race([
      navigator.serviceWorker.ready,
      new Promise((resolve) => setTimeout(() => resolve(null), 45000))
    ]);
    return reg && reg.active ? "active" : "not-active";
  });
  assert.strictEqual(sw, "active", "live service worker");

  await page.screenshot({ path: path.join(OUT, "live-mobile-webkit.png"), fullPage: true });
  await context.close();

  const desktop = await browser.newContext({ viewport: { width: 1280, height: 900 }, locale: "zh-CN" });
  const dpage = await desktop.newPage();
  const derrors = [];
  dpage.on("pageerror", (e) => derrors.push(String(e)));
  await dpage.goto(LIVE, { waitUntil: "networkidle", timeout: 60000 });
  await dpage.waitForSelector("#main .page");
  const dtext = await dpage.locator("#main").innerText();
  assert(dtext.includes("南华大学 · 沛沛专属"), "live desktop profile");
  const doverflow = await dpage.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  assert(doverflow <= 1, "live desktop overflow: " + doverflow);
  await dpage.screenshot({ path: path.join(OUT, "live-desktop-webkit.png"), fullPage: true });
  await desktop.close();

  assert.strictEqual(errors.length, 0, "live page errors: " + errors.join("\n"));
  assert.strictEqual(derrors.length, 0, "live desktop errors: " + derrors.join("\n"));
  await browser.close();
  console.log("Live smoke passed: " + LIVE + " | sw=" + sw);
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
