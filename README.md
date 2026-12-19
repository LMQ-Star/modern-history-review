# 纲要刷题 · 中国近现代史纲要

> 南华大学 · 沛沛专属  
> 纯静态 PWA，手机 / 电脑浏览器可用，数据只保存在本机。

- 线上地址：https://lmq-star.github.io/modern-history-review/
- 仓库：https://github.com/LMQ-Star/modern-history-review
- 扫码打开：![手机扫码打开](qr-code.png)
- 当前版本：`1.0.0`
- 本地数据 key：`modern_history_review_v1`（与解剖学项目无关）

## 当前数据

截至 2026-12-19，题库来自**用户本人学习通账号可见的课程作业**（第 1—7、9—10 章及洋务运动随堂测试），不是南华大学官方期末真题。第 8 章学习通里没有作业，所以没有第八章原题；教材基础过关中仍保留第八章知识点。

| 项目 | 数量 |
| --- | ---: |
| 题目总数 | 2020 |
| 学习通作业原题 | 1407 |
| 自建正式名词解释 | 465 |
| 正式词条（含 2 个时期概述兜底） | 467 |
| 资料原句词条 | 46 |
| 独立词条总数 | 513 |
| 教材基础知识点 | 50 |
| 速记卡片 | 4 |
| 时间轴 | 37 |
| 专题对比 | 8 |
| 会议 / 条约 / 文件 / 人物卡片 | 24 |
| 来源记录 | 7 |

题型分布：单选 583、多选 360、判断 317、填空 273、名词解释 465、简答 / 论述 22。  
其中 1407 道为“资料原题”，567 道为“人工拓展”（名词解释、术语填空、简答等），46 道为“资料改写”（资料原句词条填空）。

- 每题都有可点击的“本题关键词”。其中 242 道没有匹配到更具体的名词，使用所属时期的概述词条兜底，界面显示“· 兜底”。
- 解析为自拟，优先结合词条释义；不是官方标准答案。词条中的正式名解为自建整理，资料原句词条只摘录作业原句，均标注来源。
- 模拟卷为 100 分制暂定结构（单选 20×1.5、多选 10×2、判断 20×1.5、填空 10×2，共 60 题），**不是南华官方试卷结构**。
- 原始学习通页面链接、账号信息、enc 参数、截图与原始 JSON 均不进入公开仓库；`sources/xuexitong/private/` 已被 `.gitignore` 忽略。
- 详见 [南华大学公开资料检索报告](sources/nanhua/检索报告.md) 与 [学习通资料来源说明](sources/xuexitong/README.md)。

## 功能

- **首页**：目标、距考试、今日进度、正确率；按章入口覆盖全部章节，另有错题本、模拟考、教材过关、名词解释四个常用入口。
- **刷题**：默认只练 `资料原题`（1407 道），可按题型、章节筛选；另有「考前 20 题」（错题优先）、「看释义猜名词」（四选一）与「看题背答案」三个一键模式；即时判分；多选全选才正确；错题自动进本、做对自动移出；每题显示“本题关键词”。
- **看题背答案**：答案卡片直接给正确选项和参考答案，正确项高亮，标注重点词/考点；用「记住了 / 再记一次」自评，不扣正确率，适合考前快速过题。
- **考前冲刺计划**：按距考试天数把未看题量分到每天，到期复习优先、新学其次；2026-12-28 前按 9 天计约 157 题/天，可随时用“看题背答案”清当日计划。
- **章节入口**：首页直接显示所有有题的章节（第 1—7、9—10 章），点一下就开始该章练习，不再用下拉框。
- **教材基础过关**：只勾自己学过/老师讲过的知识点，支持取消勾选、自定义知识点、逐条“已掌握/还要再看”。
- **名词解释**：词条搜索；区分“正式名解 / 资料原句词条”；显示来源与章节；题目、选项、解析、速记中均可点击关键词。
- **颜色/线型标注**：重点名词蓝色实线；数字/年代橙色点线；高频结论绿色虚线；易错/否定词红色波浪线；错误选项红色删除线；刷题页与速记页有图例。
- **历史课特色**：时间轴、专题对比、会议/条约/文件/人物卡片、易混时间与意义对比。
- **统计**：正确率、错误率、使用时长、每日学习时间、连续天数、薄弱专题、薄弱题型、来源正确率、模拟考成绩。
- **模拟考**：100 分制配置；客观自动判分；错题回顾；当前模拟卷全为客观题。
- **其他**：番茄钟、错题本、JSON 备份导出/导入、题库包导入、立即保存、Service Worker 离线、PWA 添加到主屏幕。

## 项目结构

```text
modern-history-review/
├─ index.html
├─ style.css
├─ data.js                 # window.__DATA__：题库、词条、知识点、来源等
├─ app.js                  # 全部界面与本地存储逻辑
├─ sw.js                   # 离线缓存（当前 mhr-v1.0.0）
├─ manifest.webmanifest
├─ icon.svg / icon-180.png / icon-192.png / icon-512.png
├─ standalone.html         # 单文件离线版（由 npm run build 生成）
├─ sources/
│  ├─ nanhua/              # 南华公开资料检索报告
│  └─ xuexitong/           # 学习通来源说明（private/ 不入库）
├─ test/fixture.js         # 合成夹具，仅测试用
├─ tools/
│  ├─ extract-chaoxing.py  # 学习通页面树解析
│  ├─ parse_chaoxing_text.py
│  ├─ merge_items.py / split_items.py
│  ├─ formal_terms*.tsv    # 自建名词解释源文件
│  ├─ build_data.py        # 生成本项目 data.js
│  ├─ check-data.js        # 数据/来源标签/关键词检查
│  ├─ build-standalone.js  # 生成单文件版
│  ├─ test-jsdom.js        # 夹具功能测试
│  ├─ test-real-jsdom.js   # 真实数据功能测试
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
npm run verify      # 语法 + 数据 + 夹具 jsdom 测试
npm run test:real   # 真实 data.js 的 jsdom 功能测试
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
  notes: [/* 教材知识点，kind=textbook；速记 kind=memory */],
  timeline: [/* { id, year, title, text, chapter, source } */],
  comparisons: [/* { id, title, left, right, rows:[{a,b,note}], source } */],
  cards: [/* { id, type, title, subtitle, body, source } */],
  mock: { /* title,total,pass,suggestMinutes,note,sections */ },
  sources: [/* 来源记录 */]
};
```

每道题：

```js
{
  id: "mh-ch1-001",
  type: "single",                     // single/multi/judge/fill/term/short/material
  chapter: "第1章 进入近代后中华民族的磨难与抗争",
  period: "中国近代史（1840—1949）",
  topic: "进入近代后中华民族的磨难与抗争",
  stem: "题干",
  options: ["A 选项文本", "B 选项文本"], // 字符串数组
  ans: "A",                           // 选择题字母；判断“对/错”；填空文本；主观题参考答案
  accepted: ["填空可接受答案"],
  points: ["主观题分点答案"],
  explanation: "通俗解析",
  origin: "资料原题",                  // 资料原题/资料改写/人工拓展/自动拓展（资料）/自动拓展（教材原文）
  source: "学习通《中国近现代史纲要》第1章练习题（25新）",
  keywords: ["t-001"],                // 词条 id；至少 1 个
  keywordFallback: false,             // true 表示使用时期概述兜底
  year: "2025—2026学年",
  importance: "基础"
}
```

名词词条：

```js
{
  id: "t-001",
  name: "鸦片战争",
  aliases: ["第一次鸦片战争"],
  definition: "释义",
  source: "自建名词解释（依据……整理）",
  chapter: "第1章 进入近代后中华民族的磨难与抗争",
  category: "formal",                  // formal=正式名解，excerpt=资料原句词条
  note: ""
}
```

## 重要原则

- 找不到可核验的南华资料时明确写“未找到可核验的南华真题”，不硬编。
- 学习通作业题标“资料原题”，但不冒充南华大学官方期末试卷；自建题标“人工拓展”，改写题标“资料改写”。
- 网络回忆版一律标“网络回忆版线索，待核对”。
- 不把其他学校真题、自动生成题冒充南华真题。
- 不收录整本受版权保护的教材，不转载未授权试卷全文。
- 网站只显示“南华大学 · 沛沛专属”，不显示真实姓名、学号、联系方式。
- 不把聊天记录、截图、证件、账号信息放入仓库、README、日志或本地数据。
- 学习数据只保存在当前浏览器 localStorage；换设备请用“我的 → 数据备份”导出/导入。

## 发布

GitHub Pages 从 `main` 分支根目录发布。把改动推到 `main` 后，Actions/Pages 自动更新；Service Worker 缓存版本号随 `sw.js` 的 `CACHE` 更新。

## 测试记录

- `node --check app.js` / `data.js`：通过
- `node tools/check-data.js`：通过（2020 题、513 词条、54 知识点、7 条来源）
- `node tools/test-jsdom.js`：通过（8 道夹具题、7 个词条，覆盖刷题/按章进入/考前 20 题/猜名词/教材/词条/模拟考/持久化）
- `node tools/test-real-jsdom.js`：通过（真实 2020 题数据，含每题关键词覆盖率、刷题 1407、章节入口 9 个、教材 50、模拟卷 60 题）
- Playwright WebKit 手机（390×844）+ 桌面（1280×900）：见最新运行记录
- 线上冒烟 `node tools/test-live.js`：待本次更新推送后复跑

## 下一步

1. 把本次完整题库提交并推送到 GitHub Pages，复跑线上冒烟。
2. 对照任课老师给的题型、分值和第八章资料，再补第八章题目与主观题。
3. 继续核对词条与解析；有新的老师资料时按学习通来源流程导入。
