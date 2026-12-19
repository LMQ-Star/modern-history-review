/* jsdom test against the real generated data.js (no personal data). */
const fs = require("fs");
const path = require("path");
const assert = require("assert");
const { JSDOM, VirtualConsole } = require("jsdom");

const ROOT = path.resolve(__dirname, "..");
const html = fs.readFileSync(path.join(ROOT, "index.html"), "utf8").replace(/<script src="(?:data|app)\.js"><\/script>/g, "");
const dataJs = fs.readFileSync(path.join(ROOT, "data.js"), "utf8");
const appJs = fs.readFileSync(path.join(ROOT, "app.js"), "utf8");

const errors = [];
const vc = new VirtualConsole();
vc.on("jsdomError", (e) => errors.push(String(e && e.stack || e)));
vc.on("error", (...a) => errors.push(a.join(" ")));

const dom = new JSDOM(html, {
  runScripts: "dangerously",
  url: "https://nanhua.example/modern-history-review/",
  pretendToBeVisual: true,
  virtualConsole: vc
});
const { window } = dom;
const { document } = window;
window.confirm = () => true;
window.scrollTo = () => {};
window.HTMLElement.prototype.scrollIntoView = function () {};

function $(sel) { return document.querySelector(sel); }
function click(sel) {
  const el = typeof sel === "string" ? $(sel) : sel;
  assert(el, "missing element: " + sel);
  el.click();
}
function text(sel) { return (sel ? $(sel) : document.body).textContent.replace(/\s+/g, " ").trim(); }
function nav(sel) { click(sel); return tick(); }
const tick = () => new Promise((resolve) => setTimeout(resolve, 10));

(async function main() {
  try {
    window.eval(dataJs);
    window.eval(appJs);
    if (document.readyState === "loading") {
      await new Promise((resolve) => document.addEventListener("DOMContentLoaded", resolve, { once: true }));
    }
    await tick();
    const api = window.__MH_TEST__;
    assert(api, "test api missing");
    assert.strictEqual(api.key, "modern_history_review_v1", "must use new storage key");

    const data = api.getData();
    const counts = {};
    data.items.forEach((q) => { counts[q.type] = (counts[q.type] || 0) + 1; });
    assert.strictEqual(data.items.length, 2020, "real item count");
    assert.strictEqual(counts.single, 583, "single count");
    assert.strictEqual(counts.multi, 360, "multi count");
    assert.strictEqual(counts.judge, 317, "judge count");
    assert.strictEqual(counts.fill, 273, "fill count");
    assert.strictEqual(counts.term, 465, "term question count");
    assert.strictEqual(counts.short, 22, "short count");
    assert.strictEqual(data.terms.length, 513, "term count");
    assert.strictEqual(data.terms.filter((t) => t.category === "formal").length, 467, "formal term count");
    assert.strictEqual(data.terms.filter((t) => t.category === "excerpt").length, 46, "excerpt term count");
    assert.strictEqual(data.notes.filter((n) => n.kind !== "memory").length, 50, "textbook note count");
    assert.strictEqual(data.notes.filter((n) => n.kind === "memory").length, 4, "memory note count");
    assert.strictEqual(data.timeline.length, 37, "timeline count");
    assert.strictEqual(data.comparisons.length, 8, "comparison count");
    assert.strictEqual(data.cards.length, 24, "card count");
    assert.strictEqual(data.items.filter((q) => q.origin === "资料原题").length, 1407, "source item count");

    // every question has at least one real, clickable keyword (fallback overview counts and is marked)
    const termIds = new Set(data.terms.map((t) => t.id));
    let fallback = 0;
    data.items.forEach((q) => {
      assert(q.keywords && q.keywords.length, "missing keywords: " + q.id);
      q.keywords.forEach((k) => assert(termIds.has(k), "bad keyword on " + q.id + ": " + k));
      const ks = api.getKeywords(q.id);
      assert(ks.length > 0, "no clickable keyword: " + q.id);
      if (q.keywordFallback) fallback += 1;
    });
    assert.strictEqual(fallback, 242, "fallback question count");
    assert(data.items.every((q) => q.explanation && q.explanation.trim()), "empty explanation");

    // home page
    assert(text("#main").includes("南华大学 · 大一 · 药学系"), "home profile");
    assert(text("#main").includes("目标分"), "home target");
    assert(text("#main").includes("三轮资料原题"), "home rounds");
    assert(!document.body.innerHTML.includes("身份证"), "no personal id in UI");

    // practice: first item is single choice, answer A
    await nav('#tabbar [data-path="quiz"]');
    await nav('[data-action="start-practice"]');
    let s = api.getSession();
    assert(s && s.ids.length === 2020, "practice session should contain all 2020 items");
    click('.option[data-key="A"]');
    await nav('[data-action="submit"]');
    assert(text("#main").includes("答对了"), "instant feedback");
    const after = api.getState();
    assert(after.stats.answered >= 1, "answered persisted in state");
    assert(window.localStorage.getItem("modern_history_review_v1"), "localStorage written");

    // rounds page
    await nav('#tabbar [data-path="home"]');
    await nav('[data-action="nav"][data-path="rounds"]');
    const roundText = text("#main");
    assert(roundText.includes("三轮资料原题"), "rounds title");
    assert(roundText.includes("1407"), "rounds should show 1407 source items");
    assert(document.querySelectorAll('[data-action="start-round"]').length === 3, "three round buttons");

    // notes page
    await nav('#tabbar [data-path="notes"]');
    assert(text("#main").includes("教材过关"), "notes title");
    const noteChecks = document.querySelectorAll('#main .note-card [data-action="toggle-note"]');
    assert(noteChecks.length >= 50, "notes should render note cards");
    click(noteChecks[0]);
    await tick();
    assert(api.getState().notes.selected, "notes selection exists");
    const selectedKeys = Object.keys(api.getState().notes.selected);
    assert(selectedKeys.length === 1, "one note selected");

    // terms page + search
    await nav('#tabbar [data-path="terms"]');
    assert(text("#main").includes("正式名解"), "terms page formal label");
    assert(text("#main").includes("资料原句"), "terms page excerpt label");
    const search = $("#termSearch");
    assert(search, "term search input");
    search.value = "五四";
    search.dispatchEvent(new window.Event("input", { bubbles: true }));
    await tick();
    assert(text("#termList").includes("五四运动"), "term search result");

    // mock page
    await nav('#tabbar [data-path="me"]');
    await nav('[data-path="mock"]');
    assert(text("#main").includes("模拟考"), "mock page");
    await nav('[data-action="start-mock"]');
    const ms = api.getMSession();
    assert(ms, "mock session started");
    assert(ms.phase === "taking", "mock phase taking");
    assert(text("#main").includes("满分 100"), "mock has 100 points");
    assert(text("#main").includes("单项选择题"), "mock first section rendered");

    // data / sources page
    await nav('#tabbar [data-path="me"]');
    await nav('[data-path="data"]');
    assert(text("#main").includes("导出") || text("#main").includes("备份"), "data page");
    await nav('#tabbar [data-path="me"]');
    await nav('[data-path="sources"]');
    assert(text("#main").includes("资料与来源"), "sources page");

    assert(!errors.length, "jsdom errors: " + errors.slice(0, 3).join(" | "));
    console.log("PASS real data jsdom");
    console.log(JSON.stringify({
      items: data.items.length,
      types: counts,
      terms: data.terms.length,
      formal: 467,
      excerpt: 46,
      fallback,
      notes: 50,
      mock: data.mock.sections.map((x) => [x.type, x.items.length]),
      storage: api.key
    }, null, 2));
    window.close();
  } catch (e) {
    console.error("FAIL", e && e.stack || e);
    if (errors.length) console.error("jsdom errors:", errors.slice(0, 5));
    process.exitCode = 1;
    window.close();
  }
})();
