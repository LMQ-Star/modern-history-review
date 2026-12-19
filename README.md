# 纲要刷题 · 中国近现代史纲要

> 南华大学 · 大一 · 药学系  
> 纯静态 PWA，手机 / 电脑浏览器可用，数据只保存在本机。

- 线上地址：https://lmq-star.github.io/modern-history-review/
- 仓库：https://github.com/LMQ-Star/modern-history-review
- 扫码打开：![手机扫码打开](qr-code.png)
- 当前版本：`0.1.0`（骨架版，等待确认考试范围与资料）
- 本地数据 key：`modern_history_review_v1`（与解剖学项目无关）

## 当前状态：不是“满题库”

截至 2026-12-19，**没有找到可核验的南华大学近年《中国近现代史纲要》/《中国近代史》官方真题**。因此：

- 题库：`0` 道
- 名词词条：`0` 个
- 教材知识点：`0` 条
- 来源记录：`5` 条（2 条官方课程信息 + 3 条低可信网络线索）
- 站内保留了完整功能骨架与空状态，**没有编题、没有冒充南华真题、没有复制解剖学题库**。
- 详见 [南华大学公开资料检索报告](sources/nanhua/检索报告.md)。

开始批量出题前请确认 7 项：课程范围（近代史 1840—1949 / 近现代史 1840—至今）、教材版本与章节重点、考试日期与题型分值、学校专业、是否需要材料分析/论述、资料在本机的路径、目标题量。

## 功能

- **首页**：目标分、考试倒计时、今日目标、三轮进度、学习路径、正确率、学习时长、今日词条。
- **刷题**：按题型、时期、章节、专题、来源筛选；即时判分；多选全选才正确；错题自动进本、做对自动移出；每题显示“本题关键词”。
- **三轮复习**：前三轮只做 `资料原题`，每轮覆盖本轮全部原题，可跳过，进度保存在本机。
- **教材基础过关**：只勾自己学过/老师讲过的知识点，支持取消勾选、自定义知识点、逐条“已掌握/还要再看”。
- **名词解释**：词条搜索；区分“正式名解 / 资料原句词条”；显示来源与章节；题目、选项、解析、速记、首页均可点击关键词。
- **颜色/线型标注**：重点名词蓝色实线；数字/年代橙色点线；高频结论绿色虚线；易错/否定词红色波浪线；错误选项红色删除线；刷题页与速记页有图例。
- **历史课特色**：时间轴、专题对比、会议/条约/文件/人物卡片、易混时间与意义对比、材料分析题。
- **统计**：正确率、错误率、使用时长、每日学习时间、连续天数、薄弱专题、薄弱题型、来源正确率、模拟考成绩。
- **模拟考**：按 100 分制配置题型/分值；客观自动判分，主观题参考答案 + 自评；错题回顾。
- **其他**：番茄钟、错题本、JSON 备份导出/导入、题库包导入、立即保存、Service Worker 离线、PWA 添加到主屏幕。

## 项目结构

```text
modern-history-review/
├─ index.html
├─ style.css
├─ data.js                 # window.__DATA__：题库、词条、知识点、来源等
├─ app.js                  # 全部界面与本地存储逻辑
├─ sw.js                   # 离线缓存
├─ manifest.webmanifest
├─ icon.svg / icon-180.png / icon-192.png / icon-512.png
├─ standalone.html         # 单文件离线版（由 npm run build 生成）
├─ sources/
│  └─ nanhua/              # 检索报告、来源索引
├─ test/fixture.js         # 合成夹具，仅测试用
├─ tools/
│  ├─ check-data.js        # 数据/来源标签/关键词检查
│  ├─ build-standalone.js  # 生成单文件版
│  ├─ test-jsdom.js        # 功能测试
│  ├─ test-playwright.js   # WebKit 手机 + 桌面 E2E 测试
│  └─ test-live.js         # 线上 Pages 冒烟测试
├─ qr-code.png / qr-code.svg
├─ README.md
├─ HOW_TO_UPDATE.md
├─ 使用说明.md
└─ .nojekyll
```

## 本地运行

```powershell
# 在项目目录直接打开 index.html 也可用；建议起静态服务器
python -m http.server 8080
# 浏览器打开 http://localhost:8080/
```

```powershell
npm install
npm run verify      # 语法 + 数据 + jsdom 功能测试
npm run build       # 生成 standalone.html
npm run test:e2e    # Playwright WebKit 手机 + 桌面测试
npm run test:live   # 线上 GitHub Pages 冒烟测试
```

## 数据格式（data.js）

```js
window.__DATA__ = {
  meta: { /* 标题、身份、范围、教材、目标分、考试日期、版本 */ },
  items: [/* 题目 */],
  terms: [/* 名词词条 */],
  notes: [/* 教材知识点 */],
  timeline: [],
  comparisons: [],
  cards: [],
  mock: null,
  sources: [/* 来源记录 */]
};
```

每道题至少包含：

```js
{
  id: "unique-id",
  type: "single",                     // single/multi/judge/fill/term/short/essay/material
  stem: "题干",
  options: [{ key: "A", text: "选项" }],
  ans: "A",
  explanation: "通俗解析",
  origin: "资料改写",                  // 资料原题/资料改写/人工拓展/自动拓展（资料）/自动拓展（教材原文）
  source: "来源文件名/页码/题目编号",
  chapter: "第一章",
  period: "1840—1919 旧民主主义革命时期",
  topic: "专题",
  keywords: ["南京条约"],              // 至少 1 个，可点击
  materialSource: "材料分析题必填"
}
```

名词词条：

```js
{
  id: "南京条约",
  name: "南京条约",
  definition: "释义",
  source: "出处",
  chapter: "第一章",
  category: "formal",                  // formal=正式名解，excerpt=资料原句词条
  note: "资料原句词条的说明"
}
```

## 重要原则

- 找不到可核验的南华资料时明确写“未找到可核验的南华真题”，不硬编。
- 网络回忆版一律标“网络回忆版线索，待核对”。
- 不把其他学校真题、自动生成题冒充南华真题。
- 不收录整本受版权保护的教材，不转载未授权试卷全文。
- 网站只显示“南华大学 · 大一 · 药学系”，不显示真实姓名、学号、联系方式。
- 不把聊天记录、截图、证件、账号信息放入仓库、README、日志或本地数据。
- 学习数据只保存在当前浏览器 localStorage；换设备请用“我的 → 数据备份”导出/导入。

## 发布

GitHub Pages 从 `main` 分支根目录发布。把改动推到 `main` 后，Actions/Pages 自动更新；Service Worker 缓存版本号随 `sw.js` 的 `CACHE` 更新。

## 测试记录

- `node --check app.js` / `data.js`：通过
- `node tools/check-data.js`：通过（空题库骨架，会有缺口提示）
- `node tools/test-jsdom.js`：通过（8 道夹具题、7 个词条，覆盖刷题/三轮/教材/词条/模拟考/持久化）
- Playwright WebKit 手机（390×844）+ 桌面（1280×900）：通过；覆盖即时判分、刷新持久化、词条搜索、来源页、Service Worker、横向溢出
- 线上冒烟 `node tools/test-live.js`：通过（GitHub Pages，200，Service Worker active）
- 空题库状态：0 道题、0 个词条、0 条教材知识点；仅用于骨架与交互验证，**不是正式题库**

## 下一步

1. 等待确认 7 项信息与资料路径。
2. 先抽资料原题，再按三轮 → 教材过关 → 扩展 → 模拟考组织。
3. 分批建题、抽样校对，再扩展到名词词条与材料分析题。
