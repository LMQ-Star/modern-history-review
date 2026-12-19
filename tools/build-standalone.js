/* 把 index.html / style.css / data.js / app.js 合并为一个离线可打开的 HTML。 */
const fs = require("fs");
const path = require("path");

const ROOT = path.resolve(__dirname, "..");
const htmlPath = path.join(ROOT, "index.html");
const cssPath = path.join(ROOT, "style.css");
const dataPath = path.join(ROOT, "data.js");
const appPath = path.join(ROOT, "app.js");
const outPath = path.join(ROOT, "standalone.html");

let html = fs.readFileSync(htmlPath, "utf8");
const css = fs.readFileSync(cssPath, "utf8");
const data = fs.readFileSync(dataPath, "utf8");
const app = fs.readFileSync(appPath, "utf8");

// 单文件版不依赖网络资源；去掉 manifest 与外部样式/脚本。
html = html.replace(/<link[^>]+rel=["']manifest["'][^>]*>\s*/gi, "");
html = html.replace(/<link[^>]+rel=["']apple-touch-icon["'][^>]*>\s*/gi, "");
html = html.replace(/<link[^>]+rel=["']icon["'][^>]*>\s*/gi, "");
html = html.replace(/<link[^>]+rel=["']stylesheet["'][^>]*>\s*/gi, "");
html = html.replace(/<script[^>]+src=["'](?:data|app)\.js["'][^>]*>\s*<\/script>\s*/gi, "");

const injectHead = "<style>\n" + css + "\n</style>\n";
html = html.replace("</head>", injectHead + "</head>");

// 避免脚本中的 </script> 提前结束标签。
const safeData = data.replace(/<\/script/gi, "<\\/script");
const safeApp = app.replace(/<\/script/gi, "<\\/script");
const scripts = "<script>\n" + safeData + "\n</script>\n<script>\n" + safeApp + "\n</script>\n";
html = html.replace("</body>", scripts + "</body>");

fs.writeFileSync(outPath, html, "utf8");
console.log("standalone.html 已生成：" + (Buffer.byteLength(html, "utf8") / 1024).toFixed(1) + " KB");
