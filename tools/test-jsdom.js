/* jsdom 功能测试：使用合成夹具，不接触任何真实试卷或个人数据。 */
const fs = require("fs");
const path = require("path");
const assert = require("assert");
const { JSDOM, VirtualConsole } = require("jsdom");

const ROOT = path.resolve(__dirname, "..");
const html = fs.readFileSync(path.join(ROOT, "index.html"), "utf8").replace(/<script src="(?:data|app)\.js"><\/script>/g, "");
const fixtureJs = fs.readFileSync(path.join(ROOT, "test", "fixture.js"), "utf8");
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

function evalIn(code) { window.eval(code); }
function $(sel) { return document.querySelector(sel); }
function $$(sel) { return Array.from(document.querySelectorAll(sel)); }
function click(sel) {
  const el = typeof sel === "string" ? $(sel) : sel;
  assert(el, "missing element: " + sel);
  el.click();
}
function text(sel) { return (typeof sel === "string" ? $(sel) : sel).textContent.replace(/\s+/g, " ").trim(); }
function assertText(sel, needle, label) {
  const t = text(sel);
  assert(t.includes(needle), (label || sel) + " should include " + needle + "; got: " + t.slice(0, 300));
}
const tick = () => new Promise((resolve) => setTimeout(resolve, 5));
const nav = async (sel) => { click(sel); await tick(); };

(async function main() {
try {
  evalIn(fixtureJs);
  evalIn(appJs);
  if (document.readyState === "loading") {
    await new Promise((resolve) => document.addEventListener("DOMContentLoaded", resolve, { once: true }));
  }
  await tick();

  const api = window.__MH_TEST__;
  assert(api, "test api missing");
  assert.strictEqual(api.key, "modern_history_review_v1", "must use new storage key");
  const fixture = window.__FIXTURE__;
  api.setState({ settings: { target: 70, examDate: "2026-01-10", dailyQuestions: 2 }, customData: fixture });

  // 首页
  assertText("#main", "沛沛专属", "home profile");
  assertText("#main", "目标", "home target");
  assertText("#main", "按章刷题", "home chapter");
  assert(!document.body.innerHTML.includes("身份证"), "no personal id in UI");

  // 题库与词条
  const data = api.getData();
  assert.strictEqual(data.items.length, 8, "fixture items");
  assert.strictEqual(data.terms.length, 7, "fixture terms");
  const kwMissing = data.items.filter((q) => !q.keywords || !q.keywords.length);
  assert.strictEqual(kwMissing.length, 0, "every question has keywords");

  // 刷题：单选 / 多选 / 判断 / 填空，客观题自动判分
  await nav('#tabbar [data-path="quiz"]');
  click('[data-action="start-practice"]');
  let s = api.getSession();
  assert(s && s.ids.length === 8, "practice session should include all fixture items");
  assert.strictEqual(s.ids[0], "q1", "default order starts q1");
  assert($("#sessionClock"), "quiz clock visible");
  assert(/^\d{2}:\d{2}$/.test($("#sessionClock").textContent), "quiz clock format");
  click('.option[data-key="A"]');
  click('[data-action="submit"]');
  assertText("#main", "答对了", "q1 feedback");
  click('[data-action="next"]');

  assert.strictEqual(api.getSession().ids[1], "q2");
  click('.option[data-key="A"]'); // wrong, answer is B
  click('[data-action="submit"]');
  assertText("#main", "答错了", "q2 feedback");
  click('[data-action="next"]');

  // q3 multi: ABC all correct, D would fail
  assert.strictEqual(api.getSession().ids[2], "q3");
  click('.option[data-key="A"]');
  click('.option[data-key="B"]');
  click('.option[data-key="C"]');
  click('[data-action="submit"]');
  assertText("#main", "答对了", "q3 multi all-correct");
  click('[data-action="next"]');

  // q4 judge
  click('.option[data-key="A"]');
  click('[data-action="submit"]');
  assertText("#main", "答对了", "q4 judge");
  click('[data-action="next"]');

  // q5 fill
  $("#fillInput").value = "经济建设";
  $("#fillInput").dispatchEvent(new window.Event("input", { bubbles: true }));
  click('[data-action="submit"]');
  assertText("#main", "答对了", "q5 fill");
  click('[data-action="next"]');

  // q6 term: reveal then self-score
  click('[data-action="submit"]');
  assertText("#main", "参考答案", "q6 term reveal");
  click('[data-action="self"][data-ok="1"]');
  assertText("#main", "答对了", "q6 self score");
  click('[data-action="next"]');

  // q7 short
  click('[data-action="submit"]');
  click('[data-action="self"][data-ok="1"]');
  click('[data-action="next"]');
  // q8 material
  click('[data-action="submit"]');
  click('[data-action="self"][data-ok="1"]');
  click('[data-action="next"]');
  assertText("#main", "正确率", "quiz result");
  assertText("#main", "用时", "quiz result duration");
  const st1 = api.getState();
  assert.strictEqual(st1.stats.answered, 8, "all 8 answered");
  assert.strictEqual(st1.stats.correct, 7, "7 correct");
  assert(st1.wrong.q2, "wrong q2 in wrong book");
  assert(!st1.wrong.q3, "correct q3 removed from wrong book");

  // 每题关键词：刷题/解析里可点击
  assert($("#main .term-chip"), "result should show keyword chips");
  click("#main .term-chip");
  assert.strictEqual($("#termSheet").hidden, false, "term sheet opens");
  assert($("#termSheetBody").textContent.trim().length > 0, "term definition shown");
  click("#termSheetClose");
  assert.strictEqual($("#termSheet").hidden, true, "term sheet closes");

  // 两种轻量新模式：考前 20 题（错题优先）与看释义猜名词
  await nav('[data-action="session-home"]');
  await nav('#tabbar [data-path="quiz"]');
  assertText("#main", "考前 20 题", "quick mode card");
  assertText("#main", "看释义猜名词", "term guess card");
  click('[data-action="start-quick"]');
  let qs = api.getSession();
  assert(qs && qs.mode === "quick" && qs.ids.length === 8, "quick session should cover fixture source items");
  assert.strictEqual(qs.ids[0], "q2", "quick mode should put wrong questions first");
  click('[data-action="exit-quiz"]');
  await nav('#tabbar [data-path="quiz"]');
  click('[data-action="start-term-guess"]');
  const gs = api.getSession();
  assert(gs && gs.mode === "termguess" && gs.ids.length === 6, "term guess should build one item per formal fixture term");
  assert.strictEqual(document.querySelectorAll("#main .option").length, 4, "term guess has four options");
  assert.strictEqual(document.querySelectorAll('#main .option [data-action="term"]').length, 0, "term guess options must not leak keyword links");
  const gq = api.getData().items.find((x) => x.id === gs.ids[0]);
  click('.option[data-key="' + gq.ans + '"]');
  click('[data-action="submit"]');
  assertText("#main", "答对了", "term guess correct answer");
  click('[data-action="exit-quiz"]');

  // 看题背答案：直接给答案、标重点、自评推进
  await nav('#tabbar [data-path="quiz"]');
  assertText("#main", "看题背答案", "read mode entry");
  click('[data-action="start-read"]');
  let rs = api.getSession();
  assert(rs && rs.mode === "read" && rs.ids.length === 8, "read session should cover fixture source items");
  assert($("#sessionClock"), "read clock visible");
  assertText("#main", "正确答案", "read mode shows correct answer");
  assert($("#main .read-option.correct"), "read mode highlights correct option");
  assertText("#main", "重点", "read mode labels key point");
  click('[data-action="read-know"]');
  rs = api.getSession();
  assert.strictEqual(rs.index, 1, "read mode advances after knowing");
  assert.strictEqual(api.getState().read.q1.stage, 1, "read stage stored");
  for (let i = 0; i < 7; i++) click('[data-action="read-know"]');
  assertText("#main", "记住率", "read result");
  assertText("#main", "用时", "read result duration");
  click('[data-action="session-home"]');

  // 首页章节入口：每章可直接开练
  await nav('#tabbar [data-path="home"]');
  await nav(".chapter-btn");
  s = api.getSession();
  assert(s && s.mode === "practice" && s.ids.length === 2, "chapter session should contain the 2 source items of chapter 1");
  assertText("#main", "第1章", "quiz chapter title");
  await nav('[data-action="exit-quiz"]');

  // 教材基础过关：只勾选自己学过的 + 自定义知识点
  await nav('#tabbar [data-path="notes"]');
  assertText("#main", "已选知识点", "notes intro");
  click('[data-action="toggle-note"][data-id="n1"]');
  click('[data-action="toggle-mastery"][data-id="n1"]');
  const customChapter = $("#customNoteChapter");
  const customTitle = $("#customNoteTitle");
  customChapter.value = "自定义章节";
  customTitle.value = "测试知识点";
  click('[data-action="add-note"]');
  let st2 = api.getState();
  assert(st2.notes.selected.n1 === true, "note selected");
  assert(st2.notes.mastered.n1 === true, "note mastered");
  assert(st2.notes.custom.some((n) => n.title === "测试知识点"), "custom note added");

  // 词条页：搜索
  await nav('#tabbar [data-path="terms"]');
  assertText("#main", "名词解释", "terms page");
  const search = $("#termSearch");
  search.value = "五四";
  search.dispatchEvent(new window.Event("input", { bubbles: true }));
  assertText("#termList", "五四运动", "term search result");
  search.value = "师夷";
  search.dispatchEvent(new window.Event("input", { bubbles: true }));
  assertText("#termList", "师夷长技以制夷", "term search finds excerpt");

  // 模拟考：客观自动判分 + 主观自评
  await nav('#tabbar [data-path="me"]');
  await nav('[data-path="mock"]');
  click('[data-action="start-mock"]');
  assertText("#main", "单项选择", "mock taking");
  // q1, q2 single
  click('[data-action="mock-opt"][data-qid="q1"][data-key="A"]');
  click('[data-action="mock-opt"][data-qid="q2"][data-key="B"]');
  // q3 multi
  ["A", "B", "C"].forEach((k) => click('[data-action="mock-opt"][data-qid="q3"][data-key="' + k + '"]'));
  // q4 judge
  click('[data-action="mock-opt"][data-qid="q4"][data-key="A"]');
  click('[data-action="mock-submit"]');
  assertText("#main", "客观题已自动判分", "mock grading");
  click('[data-action="mock-self"][data-qid="q7"][data-score="20"]');
  click('[data-action="mock-finalize"]');
  assertText("#main", "100", "mock 100 score");
  const ms = api.getMSession();
  assert.strictEqual(ms.phase, "done", "mock done");
  assert.strictEqual(ms.result.total, 100, "mock total 100");
  const st3 = api.getState();
  assert(st3.mocks.length === 1, "mock history saved");
  assert.strictEqual(st3.mocks[0].score, 100, "mock history score 100");

  // 本地持久化
  const raw = window.localStorage.getItem(api.key);
  assert(raw, "localStorage saved");
  const saved = JSON.parse(raw);
  assert.strictEqual(saved.stats.answered >= 8, true, "saved stats");
  assert(saved.notes.custom.some((n) => n.title === "测试知识点"), "saved custom note");

  // 设置与数据页可渲染
  await nav('#tabbar [data-path="me"]');
  await nav('[data-path="settings"]');
  assertText("#main", "考试日期", "settings");
  await nav('#tabbar [data-path="me"]');
  await nav('[data-path="data"]');
  assertText("#main", "导出", "data page");
  await nav('#tabbar [data-path="me"]');
  await nav('[data-path="stats"]');
  assertText("#main", "学习统计", "stats page");
  await nav('#tabbar [data-path="me"]');
  await nav('[data-path="sources"]');
  assertText("#main", "资料与来源", "sources page");

  assert.strictEqual(errors.length, 0, "jsdom errors: " + errors.join("\n"));
  console.log("jsdom tests passed: 8 fixture items, 7 terms, quiz/round/notes/terms/mock/persistence/views");
} finally {
  dom.window.close();
}
})().catch(function (err) {
  console.error(err);
  process.exit(1);
});

