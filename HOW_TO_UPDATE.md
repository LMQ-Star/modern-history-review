# 如何更新纲要刷题

## 当前版本怎么来的

`data.js` 由 `tools/build_data.py` 生成，不要直接大段手改。词条源文件是 `tools/formal_terms*.tsv`，学习通题目的私有原始 JSON 在 `sources/xuexitong/private/items-raw.json`（不入库）。改词条或题目后重新运行：

```powershell
python tools/build_data.py
npm run verify
npm run build
```

`build_data.py` 依赖本机 `private/items-raw.json`；公开仓库只包含生成后的 `data.js`。

## 日常改内容（推荐）

1. 打开线上站点，进入「我的 → 数据备份」，先点「导出备份」，保存一份 JSON。
2. 修改本地 `data.js`（题库、词条、知识点、来源）。不要改 `window.__DATA__` 的最外层结构。
3. 本地检查：

```powershell
npm run verify
npm run build
```

4. 提交并推到 `main`：

```powershell
git add .
git commit -m "更新题库与来源说明"
git push origin main
```

5. GitHub Pages 自动更新。手机上刷新页面；如仍显示旧版，关闭再打开一次（Service Worker 会更新缓存）。

## 只改一个知识点/题目

- 题目放 `data.js` 的 `items`，id 不能重复。
- 每题必须有 `stem`、`ans`、`explanation`、`origin`、`source`、`chapter`、`period`、`keywords`。
- 选择题有 `options`；材料题有 `materialSource`；主观题有参考答案或 `points`。
- 来源标签只能是：
  - `资料原题`
  - `资料改写`
  - `人工拓展`
  - `自动拓展（资料）`
  - `自动拓展（教材原文）`

## 名词词条

- `formal`：正式名解，必须有完整定义与来源。
- `excerpt`：资料原句词条，必须保留原句出处；不能冒充完整定义。
- 新题至少配一个可点击关键词；没有独立词条时，按题目所属时期/专题使用兜底词条，并在题目里标明兜底。

## 浏览器缓存版本

改了静态文件后，修改 `sw.js` 的：

```js
const CACHE = "mhr-v1.0.1";
```

把版本号加一，例如 `mhr-v0.1.1`，避免手机一直用旧缓存。

## 本地备份

- 页面：「我的 → 数据备份 → 导出备份」（含学习进度、错题、设置等）。
- 代码与数据：提交前可把整个项目打包为 zip；不要打包 `node_modules/`、`.git/` 或任何 token。
- 单文件离线版：运行 `npm run build` 生成 `standalone.html`。

## 不要做

- 不要把真实姓名、学号、身份证号、电话、账号密码、token 写入仓库、README 或网站。
- 不要复制解剖学项目的题库、解析、词条或教材数据。
- 不要把其他学校真题/模拟题冒充南华真题。
- 不要为了凑数量编造时间、人物、会议、条约、文件、口号和意义。
