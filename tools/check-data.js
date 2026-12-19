/* 题库/词条/配置检查。空题库骨架也可通过，但会明确提示缺口。 */
const fs = require("fs");
const path = require("path");
const vm = require("vm");
const assert = require("assert");

const ROOT = path.resolve(__dirname, "..");
const file = path.join(ROOT, "data.js");
const sandbox = { window: {} };
vm.runInNewContext(fs.readFileSync(file, "utf8"), sandbox, { filename: file });
const D = sandbox.window.__DATA__;
const errors = [];
const warnings = [];
const fail = (m) => errors.push(m);
const warn = (m) => warnings.push(m);

const ITEM_TYPES = new Set(["single", "multi", "judge", "fill", "term", "short", "essay", "material"]);
const ORIGINS = new Set(["资料原题", "资料改写", "人工拓展", "自动拓展（资料）", "自动拓展（教材原文）"]);
const TERM_CATS = new Set(["formal", "excerpt"]);

function nonempty(v) { return typeof v === "string" && v.trim().length > 0; }
function array(v) { return Array.isArray(v) ? v : []; }

if (!D || typeof D !== "object") fail("data.js 没有生成 window.__DATA__");
if (D) {
  const m = D.meta || {};
  if (m.profileText !== "南华大学 · 大一 · 药学系") fail("首页身份文字必须且只能是“南华大学 · 大一 · 药学系”");
  if (!nonempty(m.title) || !nonempty(m.brand)) fail("meta.title/brand 不能为空");
  if (!nonempty(m.scope) || !nonempty(m.textbook)) fail("meta.scope/textbook 需要写明待确认状态");
  if (!(Number(m.target) >= 0 && Number(m.target) <= 100)) fail("meta.target 应在 0—100");
  if (!nonempty(m.dataStatus)) fail("meta.dataStatus 不能为空");

  const items = array(D.items);
  const terms = array(D.terms);
  const ids = new Set();
  const termIds = new Set(array(terms).map((t) => t.id));
  const byType = {};
  const byOrigin = {};

  items.forEach((q, i) => {
    const at = "items[" + i + "] " + (q && q.id ? q.id : "");
    if (!q || !nonempty(q.id)) { fail(at + " 缺少 id"); return; }
    if (ids.has(q.id)) fail(at + " id 重复");
    ids.add(q.id);
    if (!ITEM_TYPES.has(q.type)) fail(at + " 未知题型：" + q.type);
    if (!nonempty(q.stem)) fail(at + " 缺少题干");
    if (!nonempty(q.explanation)) fail(at + " 缺少通俗解析");
    if (!nonempty(q.source)) fail(at + " 缺少来源");
    if (!ORIGINS.has(q.origin)) fail(at + " 来源标签非法：" + q.origin);
    if (!nonempty(q.chapter)) fail(at + " 缺少章节");
    if (!nonempty(q.period)) fail(at + " 缺少时期");
    const kws = array(q.keywords);
    if (!kws.length && q.keywordFallback !== true) fail(at + " 至少需要一个可点击关键词，或设置 keywordFallback:true 并标注兜底");
    kws.forEach((k) => { if (!nonempty(k)) fail(at + " 关键词不能为空字符串"); });
    if (["single", "multi", "judge"].includes(q.type)) {
      if (!array(q.options).length) fail(at + " 选择题缺少 options");
      if (!nonempty(q.ans)) fail(at + " 缺少答案");
      if (q.type === "multi" && q.ans.replace(/[^A-Z]/g, "").length < 2) fail(at + " 多选题答案应不少于两个选项");
    }
    if (q.type === "fill" && !nonempty(q.ans) && !array(q.accepted).length) fail(at + " 填空题缺少答案");
    if (["term", "short", "essay", "material"].includes(q.type)) {
      if (!nonempty(q.ans) && !array(q.points).length) fail(at + " 主观题缺少参考答案或给分点");
    }
    if (q.type === "material" && !nonempty(q.materialSource)) fail(at + " 材料分析题缺少材料出处");
    if (q.type === "term") {
      const kw = kws[0];
      if (kw && !termIds.has(kw) && !nonempty(q.ans)) fail(at + " 名词解释题既无对应词条也无参考答案");
      if (kw && !termIds.has(kw)) warn(at + " 关键词 " + kw + " 尚未建独立词条，将按兜底/待建显示");
    }
    byType[q.type] = (byType[q.type] || 0) + 1;
    byOrigin[q.origin] = (byOrigin[q.origin] || 0) + 1;
  });

  terms.forEach((t, i) => {
    const at = "terms[" + i + "] " + (t && t.id ? t.id : "");
    if (!t || !nonempty(t.id)) { fail(at + " 缺少 id"); return; }
    if (!nonempty(t.name)) fail(at + " 缺少 name");
    if (!nonempty(t.definition)) fail(at + " 缺少 definition");
    if (!nonempty(t.source)) fail(at + " 缺少来源");
    if (!nonempty(t.chapter)) fail(at + " 缺少章节");
    if (!TERM_CATS.has(t.category)) fail(at + " 词条类型应为 formal（正式名解）或 excerpt（资料原句）");
    if (t.category === "excerpt" && !nonempty(t.note)) warn(at + " 资料原句词条建议用 note 写明原句出处或说明");
  });

  const notes = array(D.notes);
  notes.forEach((n, i) => {
    if (!n || !nonempty(n.id) || !nonempty(n.title) || !nonempty(n.chapter)) fail("notes[" + i + "] 缺少 id/title/chapter");
  });

  const mock = D.mock;
  if (mock) {
    const sections = array(mock.sections);
    if (!sections.length) fail("mock 已配置但 sections 为空");
    let total = 0;
    sections.forEach((s, i) => {
      const at = "mock.sections[" + i + "]";
      const itemsCount = array(s.items).length;
      const score = Number(s.perItem ? s.perItem * itemsCount : (s.scoreEach ? s.scoreEach * itemsCount : s.scoreMax));
      if (!itemsCount) fail(at + " 没有题目");
      if (!nonempty(s.name)) fail(at + " 缺少名称");
      total += Number.isFinite(score) ? score : 0;
    });
    if (sections.length && Math.abs(total - 100) > 0.01) fail("模拟考分值合计应为 100，当前 " + total);
  } else if (items.length) {
    warn("已有题库但未配置模拟考 mock；模拟考页会显示待配置");
  }

  const json = JSON.stringify(D);
  if (/1[3-9]\d{9}/.test(json)) fail("data.js 疑似包含手机号码，请移除个人联系方式");
  if (/\b\d{17}[\dXx]\b/.test(json)) fail("data.js 疑似包含 18 位身份证号码，请移除");
  if (/姓名[:：]|学号[:：]|身份证号[:：]|联系电话[:：]/.test(json)) warn("data.js 出现个人字段字样，请人工确认没有写入真实信息");

  console.log("== 数据检查 ==");
  console.log("题库状态：" + (m.dataStatus || "未设置") + " — " + (m.dataStatusText || ""));
  console.log("题目：" + items.length + " | 词条：" + terms.length + " | 教材知识点：" + notes.length + " | 来源记录：" + array(D.sources).length);
  console.log("题型分布：" + (Object.keys(byType).length ? JSON.stringify(byType) : "（空）"));
  console.log("来源标签：" + (Object.keys(byOrigin).length ? JSON.stringify(byOrigin) : "（空）"));
  if (!items.length) console.log("提示：当前是空题库骨架。没有可核验的南华资料前不批量生成题目。");
  if (!terms.length) console.log("提示：当前还没有名词词条；目标至少 300 个独立词条，待资料到位后分批建。");
  warnings.forEach((w) => console.warn("WARN " + w));
  errors.forEach((e) => console.error("ERROR " + e));
  if (errors.length) process.exit(1);
  console.log("data.js 检查通过" + (warnings.length ? "（有 " + warnings.length + " 条提醒）" : ""));
}
