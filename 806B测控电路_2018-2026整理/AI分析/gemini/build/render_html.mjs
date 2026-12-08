import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import MarkdownIt from "markdown-it";
import katex from "katex";

const BUILD_DIR = path.resolve(
  "d:/存储/课程资料/测控电路/806B测控电路_2018-2026整理/AI分析/gemini/build"
);
const OUT_DIR = path.resolve(BUILD_DIR, "..");
const MD_PATH = path.join(OUT_DIR, "806B测控电路_2018-2026命题趋势与真题合集.md");
const CSS_PATH = path.join(BUILD_DIR, "style.css");
const HTML_PATH = path.join(BUILD_DIR, "report.html");
const KATEX_CSS_PATH = path.join(BUILD_DIR, "node_modules/katex/dist/katex.min.css");
const KATEX_FONTS_DIR = path.join(BUILD_DIR, "node_modules/katex/dist/fonts");

let mdSrc = fs.readFileSync(MD_PATH, "utf-8");

// 1. Protect fenced code blocks (if any) and extract LaTeX math into HTML placeholders
const mathTokens = [];
function stashMath(tex, displayMode) {
  const rendered = katex.renderToString(tex.trim(), {
    displayMode,
    throwOnError: true,
    strict: false,
  });
  const token = `@@MATH_TOKEN_${mathTokens.length}@@`;
  mathTokens.push(rendered);
  return token;
}

// Display math $$...$$
mdSrc = mdSrc.replace(/\$\$([\s\S]+?)\$\$/g, (_, tex) => stashMath(tex, true));
// Inline math $...$ (single line, non-empty, not preceded/followed by digit-only trap)
mdSrc = mdSrc.replace(/\$([^\n$]+?)\$/g, (_, tex) => stashMath(tex, false));

// 2. Replace {#anchor-id} on headings with explicit id attribute markers
mdSrc = mdSrc.replace(/^(#{1,6})\s+(.+?)\s*\{#([a-zA-Z0-9_-]+)\}\s*$/gm, (_, hashes, title, id) => {
  return `${hashes} <span id="${id}"></span>${title}`;
});

// 3. Render Markdown with HTML enabled
const md = new MarkdownIt({
  html: true,
  linkify: false,
  typographer: false,
});

let htmlBody = md.render(mdSrc);

// 4. Restore KaTeX rendered HTML
htmlBody = htmlBody.replace(/@@MATH_TOKEN_(\d+)@@/g, (_, idx) => mathTokens[Number(idx)]);

// 5. Transform GitHub-style [!WARNING] blockquote
htmlBody = htmlBody.replace(
  /<blockquote>\s*<p>\[!WARNING\]\s*/g,
  '<blockquote class="callout-warning"><p><strong>⚠ 预警提示：</strong>'
);

// 6. Swap in clean cropped/enhanced diagrams for 2025-3 and 2026-3, unwrap <p>, and tag multi-fig
const CROPS_DIR = path.join(BUILD_DIR, "crops");
htmlBody = htmlBody.replace(
  /<div class="q-figures">([\s\S]*?)<\/div>/g,
  (full, inner) => {
    let updated = inner.replace(/<\/?p>/g, "").trim();
    let decodedInner = updated;
    try { decodedInner = decodeURIComponent(updated); } catch {}
    if (decodedInner.includes("2025/真题/插图/p02-题3.png")) {
      const abUrl = pathToFileURL(path.join(CROPS_DIR, "2025-3-ab.png")).href;
      const cdUrl = pathToFileURL(path.join(CROPS_DIR, "2025-3-cd.png")).href;
      updated = `<img src="${abUrl}" alt="2025-3 图a/图b"><img src="${cdUrl}" alt="2025-3 图c/图d">`;
    } else if (decodedInner.includes("2026/真题/插图/p03-题3.png")) {
      const cleanUrl = pathToFileURL(path.join(CROPS_DIR, "2026-3-clean.png")).href;
      updated = updated.replace(/src="[^"]+"/, `src="${cleanUrl}"`);
    }
    const count = (updated.match(/<img\b/g) || []).length;
    return `<div class="${count >= 2 ? "q-figures multi-fig" : "q-figures"}">${updated}</div>`;
  }
);

// 7. Upgrade badge codes (both <code> and literal backticked inside raw HTML .q-badges) into styled pills
const badgeRules = [
  [/(?:<code>|`)★新题(?:<\/code>|`)/g, '<span class="badge badge-new">★新题</span>'],
  [/(?:<code>|`)↻复现变式(?:<\/code>|`)/g, '<span class="badge badge-var">↻复现变式</span>'],
  [/(?:<code>|`)🛠设计(?:<\/code>|`)/g, '<span class="badge badge-des">🛠设计</span>'],
  [/(?:<code>|`)⚠原答案勘误(?:<\/code>|`)/g, '<span class="badge badge-err">⚠原答案勘误</span>'],
  [/(?:<code>|`)基线(?:<\/code>|`)/g, '<span class="badge badge-base">基线</span>'],
];
for (const [re, rep] of badgeRules) {
  htmlBody = htmlBody.replace(re, rep);
}

// 7b. Fallback inline bold conversion for CommonMark flanking edge cases (e.g. CJK + punctuation)
htmlBody = htmlBody.replace(/\*\*([^\n*]+?)\*\*/g, "<strong>$1</strong>");

// 8. Rewrite relative image src paths to absolute file:/// URLs
htmlBody = htmlBody.replace(/<img\s+([^>]*?)src="([^"]+)"([^>]*?)>/g, (m, pre, src, post) => {
  if (/^(https?:|file:|data:)/i.test(src)) return m;
  const decoded = decodeURIComponent(src);
  const absPath = path.resolve(OUT_DIR, decoded);
  if (!fs.existsSync(absPath)) {
    throw new Error(`Image file does not exist: ${absPath}`);
  }
  const fileUrl = pathToFileURL(absPath).href;
  return `<img ${pre}src="${fileUrl}"${post}>`;
});

// 9. Inline custom CSS & KaTeX CSS with local file:/// font URLs
const customCss = fs.readFileSync(CSS_PATH, "utf-8");
const fontsUrl = pathToFileURL(KATEX_FONTS_DIR).href.replace(/\/$/, "");
let katexCss = fs.readFileSync(KATEX_CSS_PATH, "utf-8");
katexCss = katexCss.replace(/url\(fonts\//g, `url(${fontsUrl}/`);

// Verify no unrendered $...$ math, literal **, or literal backticks leaked into body text (excluding KaTeX <annotation>)
const textWithoutScripts = htmlBody
  .replace(/<annotation[^>]*>[\s\S]*?<\/annotation>/g, " ")
  .replace(/<code>[\s\S]*?<\/code>/g, " ")
  .replace(/<[^>]+>/g, " ");
const strayLatex = textWithoutScripts.match(/\\(?:frac|sqrt|omega|delta|mathrm|begin)\b|\$\$|\$[^\s$]|\*\*|`/);
if (strayLatex) {
  const idx = strayLatex.index;
  throw new Error(`Stray unrendered syntax detected: "${strayLatex[0]}" near: ${textWithoutScripts.slice(Math.max(0, idx - 40), idx + 60)}`);
}

const fullHtml = `<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<title>天津大学 806B 测控电路（2018–2026）命题趋势分析、课件盲区预警与交互式真题合集</title>
<style>
${katexCss}
</style>
<style>
${customCss}
</style>
</head>
<body>
<div class="doc-shell">
${htmlBody}
</div>
</body>
</html>
`;

fs.writeFileSync(HTML_PATH, fullHtml, "utf-8");
console.log(`Rendered ${HTML_PATH} (${(fullHtml.length / 1024).toFixed(1)} KB), math blocks: ${mathTokens.length}`);
