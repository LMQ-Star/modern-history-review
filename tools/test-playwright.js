/* Playwright WebKit（优先）移动端 E2E：使用合成夹具，不写入正式题库。 */
const fs = require("fs");
const path = require("path");
const http = require("http");
const assert = require("assert");
const { webkit } = require("playwright-core");

const ROOT = path.resolve(__dirname, "..");
const OUT = path.join(ROOT, "test-results");
const MIME = {
  ".html": "text/html; charset=utf-8",
  ".js": "application/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".webmanifest": "application/manifest+json; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".md": "text/markdown; charset=utf-8"
};

function webkitExe() {
  if (process.env.WEBKIT_EXE && fs.existsSync(process.env.WEBKIT_EXE)) return process.env.WEBKIT_EXE;
  const base = path.join(process.env.LOCALAPPDATA || "", "ms-playwright");
  if (!fs.existsSync(base)) return undefined;
  const dirs = fs.readdirSync(base).filter((n) => n.startsWith("webkit-")).sort().reverse();
  for (const d of dirs) {
    const p = path.join(base, d, "Playwright.exe");
    if (fs.existsSync(p)) return p;
  }
  return undefined;
}

const server = http.createServer((req, res) => {
  let p = decodeURIComponent((req.url || "/").split("?")[0]);
  if (p === "/") p = "/index.html";
  const target = path.resolve(ROOT, "." + p);
  if (!target.startsWith(ROOT)) { res.writeHead(403); res.end("forbidden"); return; }
  fs.readFile(target, (err, buf) => {
    if (err) { res.writeHead(404, { "content-type": "text/plain" }); res.end("not found"); return; }
    res.writeHead(200, { "content-type": MIME[path.extname(target).toLowerCase()] || "application/octet-stream" });
    res.end(buf);
  });
});

(async function main() {
  fs.mkdirSync(OUT, { recursive: true });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const port = server.address().port;
  const base = "http://127.0.0.1:" + port + "/";
  const exe = webkitExe();
  const browser = await webkit.launch({ headless: true, executablePath: exe });
  const context = await browser.newContext({
    viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, locale: "zh-CN"
  });
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", (e) => errors.push(String(e)));
  page.on("console", (m) => { if (m.type() === "error") errors.push("console: " + m.text()); });
  const fixture = fs.readFileSync(path.join(ROOT, "test", "fixture.js"), "utf8");
  const fixtureData = fixture + "\n;window.__DATA__ = window.__FIXTURE__;\n";
  await page.route("**/data.js", (route) => route.fulfill({ status: 200, contentType: "application/javascript", body: fixtureData }));

  await page.goto(base, { waitUntil: "networkidle" });
  await page.evaluate(() => {
    window.__MH_TEST__.setState({ settings: { target: 70, examDate: "2026-01-10", dailyQuestions: 2 }, customData: window.__FIXTURE__ });
  });
  await page.waitForSelector("#main .page");
  const homeText = await page.locator("#main").innerText();
  assert(homeText.includes("沛沛专属"), "home profile");
  assert(homeText.includes("目标"), "home target");
  assert(await page.locator(".chapter-btn").count() >= 4, "home chapter buttons");
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  assert(overflow <= 1, "mobile horizontal overflow: " + overflow);
  await page.screenshot({ path: path.join(OUT, "mobile-home-webkit.png"), fullPage: true });

  // 刷题：单选即时判分 + 本地持久化 + 刷新后仍在
  await page.click('#tabbar [data-path="quiz"]');
  await page.click('[data-action="start-practice"]');
  assert(await page.locator("#sessionClock").isVisible(), "quiz clock visible");
  await page.waitForTimeout(1500);
  const clockNow = await page.locator("#sessionClock").innerText();
  assert(clockNow !== "00:00", "quiz clock advances, got " + clockNow);
  await page.screenshot({ path: path.join(OUT, "mobile-quiz-webkit.png"), fullPage: true });
  await page.click('.option[data-key="A"]');
  await page.click('[data-action="submit"]');
  assert((await page.locator("#main").innerText()).includes("答对了"), "instant feedback");
  await page.reload({ waitUntil: "networkidle" });
  const persisted = await page.evaluate(() => window.__MH_TEST__.getState().stats.answered);
  assert(persisted >= 1, "stats persisted after reload");
  await page.addScriptTag({ content: fixture });
  await page.evaluate(() => window.__MH_TEST__.setState({ customData: window.__FIXTURE__ }));

  // 看题背答案：大答案卡片与重点标注
  await page.click('#tabbar [data-path="quiz"]');
  await page.click('[data-action="start-read"]');
  const readText = await page.locator("#main").innerText();
  assert(readText.includes("正确答案"), "read mode answer");
  assert(readText.includes("重点"), "read mode key point");
  assert(await page.locator(".read-option.correct").count() >= 1, "read mode highlights correct option");
  const readOverflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  assert(readOverflow <= 1, "read mode mobile overflow: " + readOverflow);
  await page.screenshot({ path: path.join(OUT, "mobile-read-webkit.png"), fullPage: true });
  await page.click('[data-action="exit-quiz"]');

  // 词条与来源页
  await page.click('#tabbar [data-path="terms"]');
  await page.waitForSelector("#termSearch");
  assert((await page.locator("#main").innerText()).includes("名词解释"), "terms page");
  const search = page.locator("#termSearch");
  await search.fill("五四");
  await page.waitForFunction(() => document.querySelector("#termList").innerText.includes("五四运动"));
  assert((await page.locator("#termList").innerText()).includes("五四运动"), "term search");
  await page.click('#tabbar [data-path="me"]');
  await page.click('[data-path="sources"]');
  assert((await page.locator("#main").innerText()).includes("资料与来源"), "sources page");
  await page.screenshot({ path: path.join(OUT, "mobile-sources-webkit.png"), fullPage: true });

  // PWA / 离线缓存
  const sw = await page.evaluate(async () => {
    if (!("serviceWorker" in navigator)) return "unsupported";
    const reg = await Promise.race([
      navigator.serviceWorker.ready,
      new Promise((resolve) => setTimeout(() => resolve(null), 5000))
    ]);
    return reg && reg.active ? "active" : "not-active";
  });
  assert.strictEqual(sw, "active", "service worker active");

  assert.strictEqual(errors.length, 0, "page errors: " + errors.join("\n"));

  // 电脑端：同一 WebKit 内核，桌面视口检查布局与横向溢出
  const desktop = await browser.newContext({ viewport: { width: 1280, height: 900 }, locale: "zh-CN" });
  const dpage = await desktop.newPage();
  const derrors = [];
  dpage.on("pageerror", (e) => derrors.push(String(e)));
  await dpage.route("**/data.js", (route) => route.fulfill({ status: 200, contentType: "application/javascript", body: fixtureData }));
  await dpage.goto(base, { waitUntil: "networkidle" });
  await dpage.evaluate(() => window.__MH_TEST__.setState({ settings: { target: 70, dailyQuestions: 2 }, customData: window.__FIXTURE__ }));
  await dpage.waitForSelector("#main .page");
  const dtext = await dpage.locator("#main").innerText();
  assert(dtext.includes("沛沛专属"), "desktop profile");
  assert(dtext.includes("目标"), "desktop target");
  const doverflow = await dpage.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  assert(doverflow <= 1, "desktop horizontal overflow: " + doverflow);
  await dpage.screenshot({ path: path.join(OUT, "desktop-home-webkit.png"), fullPage: true });
  assert.strictEqual(derrors.length, 0, "desktop page errors: " + derrors.join("\n"));
  await desktop.close();

  console.log("Playwright WebKit mobile+desktop tests passed: " + base + " | sw=" + sw);
  await browser.close();
  server.close();
})().catch(async (err) => {
  console.error(err);
  server.close();
  process.exit(1);
});
