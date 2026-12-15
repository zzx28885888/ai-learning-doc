const fs = require('fs');
const path = require('path');
const MarkdownIt = require('markdown-it');

const ROOT = path.resolve(__dirname, '..');
const SRC = path.join(ROOT, 'AI入门到实战-独立开发者版.md');
const OUT = path.join(ROOT, 'AI入门到实战-独立开发者版.html');

const src = fs.readFileSync(SRC, 'utf8');
const lines = src.split(/\r?\n/);

// ---------- 解析标题（忽略代码块内的 #） ----------
const headings = [];
let inFence = false;
let h1Count = 0;
let h2Count = 0;

for (const line of lines) {
  if (/^\s*(```+|~~~+)/.test(line)) {
    inFence = !inFence;
    continue;
  }
  if (inFence) continue;

  const m = line.match(/^(#{1,2})\s+(.*)$/);
  if (!m) continue;

  const level = m[1].length;
  const text = m[2].trim();
  const id = level === 1 ? `h1-${++h1Count}` : `h2-${++h2Count}`;
  headings.push({ level, text, id });
}

// ---------- 渲染 Markdown ----------
const md = new MarkdownIt({
  html: true,
  linkify: true,
  typographer: false,
  breaks: false,
});

let hi = 0;
md.renderer.rules.heading_open = (tokens, idx, options, env, self) => {
  const token = tokens[idx];
  if (token.tag === 'h1' || token.tag === 'h2') {
    const h = headings[hi++];
    if (h) token.attrSet('id', h.id);
  }
  return self.renderToken(tokens, idx, options);
};

// 外链新窗口打开
md.renderer.rules.link_open = (tokens, idx, options, env, self) => {
  const token = tokens[idx];
  const href = token.attrGet('href') || '';
  if (/^https?:\/\//.test(href)) {
    token.attrSet('target', '_blank');
    token.attrSet('rel', 'noopener noreferrer');
  }
  return self.renderToken(tokens, idx, options);
};

const body = md.render(src);

// ---------- 生成侧边栏目录 ----------
const esc = (s) => s
  .replace(/&/g, '&amp;')
  .replace(/</g, '&lt;')
  .replace(/>/g, '&gt;')
  .replace(/"/g, '&quot;');

const groups = [];
let current = null;

for (const h of headings) {
  if (h.level === 1) {
    if (/^第\s*\d+\s*章/.test(h.text) || /^附录\s*[A-F]/.test(h.text)) {
      current = { h, children: [] };
      groups.push(current);
    } else {
      current = null;
    }
  } else if (h.level === 2 && current && h.text !== '目录') {
    current.children.push(h);
  }
}

const front = headings.find((h) => h.text === '写在前面');

let tocHtml = '';
if (front) {
  tocHtml += `<a class="toc-front" href="#${front.id}">写在前面</a>`;
}
for (const g of groups) {
  tocHtml += `<details class="toc-chapter" data-target="${g.h.id}">`;
  tocHtml += `<summary>${esc(g.h.text)}</summary>`;
  tocHtml += `<div class="toc-sub">`;
  for (const c of g.children) {
    tocHtml += `<a href="#${c.id}">${esc(c.text)}</a>`;
  }
  tocHtml += `</div></details>`;
}

const charCount = src.replace(/\s/g, '').length;
const readMinutes = Math.max(1, Math.round(charCount / 300));
const readHours = (readMinutes / 60).toFixed(1);
const updated = '2026-12-15';
const author = 'mch';
const version = '1.2';

const html = `<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AI 入门到实战 · 独立开发者版</title>
<meta name="author" content="${author}">
<meta name="copyright" content="© 2026 ${author}">
<meta name="description" content="从三节课到独立开发者：AI、训练、神经网络、LLM、RAG、多模态、Agent、MCP、工程化与 AI SaaS。">
<style>
:root {
  --bg: #fbfaf7;
  --surface: #ffffff;
  --surface-2: #f4f1ea;
  --text: #1f2933;
  --muted: #667085;
  --accent: #b45309;
  --accent-2: #0f766e;
  --border: #e6e2d8;
  --code-bg: #0f172a;
  --code-text: #e2e8f0;
  --sidebar-bg: #f5f2ea;
  --shadow: 0 10px 30px rgba(31, 41, 51, .08);
  --radius: 14px;
}
[data-theme="dark"] {
  --bg: #0b1220;
  --surface: #111827;
  --surface-2: #172033;
  --text: #e5e7eb;
  --muted: #9ca3af;
  --accent: #fbbf24;
  --accent-2: #2dd4bf;
  --border: #243044;
  --code-bg: #060b14;
  --code-text: #dbe4f0;
  --sidebar-bg: #0f172a;
  --shadow: 0 10px 30px rgba(0, 0, 0, .35);
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  color: var(--text);
  background:
    radial-gradient(circle at 12% 0%, rgba(180, 83, 9, .07), transparent 32rem),
    radial-gradient(circle at 92% 10%, rgba(15, 118, 110, .06), transparent 30rem),
    var(--bg);
  font-family: "Noto Sans SC", "Source Han Sans SC", "Microsoft YaHei", "PingFang SC", system-ui, -apple-system, sans-serif;
  font-size: 16px;
  line-height: 1.85;
  -webkit-font-smoothing: antialiased;
}
a { color: var(--accent-2); text-decoration: none; }
a:hover { text-decoration: underline; }
::selection { background: rgba(180, 83, 9, .2); }

/* 顶部进度条 */
#progress {
  position: fixed;
  top: 0; left: 0;
  height: 3px; width: 0%;
  background: linear-gradient(90deg, var(--accent), var(--accent-2));
  z-index: 100;
  transition: width .08s linear;
}

/* 侧边栏 */
.sidebar {
  position: fixed;
  inset: 0 auto 0 0;
  width: 318px;
  background: var(--sidebar-bg);
  border-right: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  z-index: 50;
  transition: transform .25s ease;
}
.sidebar-head {
  padding: 22px 20px 14px;
  border-bottom: 1px solid var(--border);
}
.sidebar-kicker {
  font-size: 11px;
  letter-spacing: .18em;
  text-transform: uppercase;
  color: var(--accent);
  font-weight: 700;
}
.sidebar-title {
  margin: 6px 0 2px;
  font-size: 19px;
  line-height: 1.35;
  letter-spacing: -.01em;
}
.sidebar-sub {
  color: var(--muted);
  font-size: 12.5px;
  line-height: 1.6;
}
.sidebar-meta {
  margin-top: 10px;
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  font-size: 11.5px;
  color: var(--muted);
}
.sidebar-meta span {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 999px;
  padding: 2px 9px;
}
.sidebar-copy {
  flex-basis: 100%;
  padding-bottom: 2px;
  color: var(--muted);
  font-size: 11px;
  line-height: 1.6;
}

/* 搜索 */
.search-wrap {
  position: relative;
  padding: 14px 16px 8px;
}
#search {
  width: 100%;
  padding: 10px 12px 10px 34px;
  border: 1px solid var(--border);
  border-radius: 10px;
  background: var(--surface);
  color: var(--text);
  font-size: 13px;
  outline: none;
}
#search:focus { border-color: var(--accent); box-shadow: 0 0 0 3px rgba(180, 83, 9, .12); }
.search-icon {
  position: absolute;
  left: 27px; top: 24px;
  color: var(--muted);
  font-size: 14px;
  pointer-events: none;
}
.search-results {
  position: absolute;
  left: 16px; right: 16px; top: 100%;
  margin-top: 4px;
  max-height: 52vh;
  overflow-y: auto;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  box-shadow: var(--shadow);
  display: none;
  z-index: 80;
}
.search-results.show { display: block; }
.search-item {
  display: block;
  padding: 10px 12px;
  border-bottom: 1px solid var(--border);
  cursor: pointer;
}
.search-item:last-child { border-bottom: none; }
.search-item:hover { background: var(--surface-2); }
.search-item .st {
  font-size: 13px;
  font-weight: 650;
  color: var(--text);
  margin-bottom: 2px;
}
.search-item .ss {
  font-size: 11.5px;
  color: var(--muted);
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.search-empty { padding: 12px; color: var(--muted); font-size: 12.5px; }

/* 目录 */
.toc {
  flex: 1;
  overflow-y: auto;
  padding: 4px 12px 22px;
  scrollbar-width: thin;
}
.toc::-webkit-scrollbar { width: 6px; }
.toc::-webkit-scrollbar-thumb { background: var(--border); border-radius: 999px; }
.toc-front {
  display: block;
  padding: 9px 10px;
  margin: 4px 4px 6px;
  font-size: 13px;
  font-weight: 650;
  color: var(--muted);
  border-radius: 8px;
}
.toc-front:hover { background: var(--surface); color: var(--text); text-decoration: none; }
.toc-chapter { margin: 1px 0; }
.toc-chapter summary {
  list-style: none;
  cursor: pointer;
  padding: 8px 10px;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 600;
  line-height: 1.45;
  color: var(--text);
  position: relative;
}
.toc-chapter summary::-webkit-details-marker { display: none; }
.toc-chapter summary::after {
  content: "›";
  position: absolute;
  right: 9px; top: 7px;
  color: var(--muted);
  transition: transform .2s ease;
  font-size: 16px;
}
.toc-chapter[open] summary::after { transform: rotate(90deg); }
.toc-chapter summary:hover { background: var(--surface); }
.toc-chapter.active > summary { color: var(--accent); background: var(--surface); }
.toc-sub {
  margin: 2px 0 8px 10px;
  padding-left: 8px;
  border-left: 2px solid var(--border);
}
.toc-sub a {
  display: block;
  padding: 3px 8px;
  font-size: 12px;
  line-height: 1.5;
  color: var(--muted);
  border-radius: 6px;
}
.toc-sub a:hover { color: var(--text); background: var(--surface); text-decoration: none; }
.toc-sub a.active { color: var(--accent); background: var(--surface); font-weight: 600; }

/* 侧边栏底部 */
.sidebar-foot {
  padding: 12px 16px 16px;
  border-top: 1px solid var(--border);
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}
.btn {
  appearance: none;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
  border-radius: 9px;
  padding: 7px 10px;
  font-size: 12px;
  cursor: pointer;
  font-family: inherit;
  transition: .15s ease;
}
.btn:hover { border-color: var(--accent); color: var(--accent); }
.btn.primary { background: var(--accent); border-color: var(--accent); color: #fff; }
.btn.primary:hover { filter: brightness(1.06); color: #fff; }

/* 主内容 */
main {
  margin-left: 318px;
  max-width: 900px;
  padding: 58px 64px 140px;
}
main > h1:first-of-type {
  font-size: clamp(2rem, 4vw, 2.8rem);
  line-height: 1.18;
  letter-spacing: -.03em;
  margin: 0 0 4px;
  background: linear-gradient(120deg, var(--text) 40%, var(--accent) 110%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}
main > h1:first-of-type + h2 {
  font-size: 1.18rem;
  font-weight: 500;
  color: var(--muted);
  border: none;
  padding: 0;
  margin: 0 0 18px;
}
main > h1:first-of-type + h2 + blockquote {
  margin: 0 0 34px;
  padding: 14px 18px;
  border-left: 3px solid var(--accent);
  background: linear-gradient(90deg, rgba(180, 83, 9, .07), transparent);
  border-radius: 0 10px 10px 0;
  color: var(--muted);
  font-size: 13.5px;
}
h1, h2, h3, h4 {
  scroll-margin-top: 26px;
  line-height: 1.35;
  letter-spacing: -.01em;
}
h1 {
  font-size: 1.95rem;
  margin: 2.6em 0 .7em;
  padding-bottom: .35em;
  border-bottom: 1px solid var(--border);
}
h2 {
  font-size: 1.38rem;
  margin: 2.2em 0 .65em;
  padding-bottom: .28em;
  border-bottom: 1px solid var(--border);
}
h3 { font-size: 1.1rem; margin: 1.8em 0 .5em; }
h4 { font-size: 1rem; margin: 1.4em 0 .4em; }
p { margin: 0 0 1.05em; }
ul, ol { margin: 0 0 1.1em; padding-left: 1.5em; }
li { margin: .28em 0; }
li > ul, li > ol { margin: .25em 0 .35em; }
hr {
  border: none;
  height: 1px;
  background: linear-gradient(90deg, transparent, var(--border), transparent);
  margin: 2.2em 0;
}
blockquote {
  margin: 1.3em 0;
  padding: 12px 18px;
  border-left: 3px solid var(--accent);
  background: var(--surface-2);
  border-radius: 0 10px 10px 0;
  color: var(--muted);
}
blockquote p:last-child { margin-bottom: 0; }
strong { font-weight: 700; color: var(--text); }
code {
  font-family: "JetBrains Mono", "Cascadia Code", "Fira Code", Consolas, monospace;
  font-size: .86em;
  background: rgba(180, 83, 9, .09);
  color: #9a3412;
  padding: .14em .38em;
  border-radius: 5px;
}
[data-theme="dark"] code { color: #fbbf24; background: rgba(251, 191, 36, .1); }
[data-theme="dark"] pre code { color: var(--code-text); background: transparent; }
pre {
  position: relative;
  margin: 1.25em 0;
  padding: 18px 18px 16px;
  background: var(--code-bg);
  color: var(--code-text);
  border-radius: 12px;
  overflow-x: auto;
  box-shadow: var(--shadow);
  line-height: 1.62;
}
pre code {
  display: block;
  background: transparent;
  color: inherit;
  padding: 0;
  font-size: .83rem;
  white-space: pre;
}
.copy-btn {
  position: absolute;
  top: 9px; right: 9px;
  border: 1px solid rgba(255,255,255,.16);
  background: rgba(255,255,255,.08);
  color: #cbd5e1;
  border-radius: 7px;
  padding: 4px 8px;
  font-size: 11px;
  cursor: pointer;
  opacity: 0;
  transition: .15s ease;
}
pre:hover .copy-btn { opacity: 1; }
.copy-btn:hover { background: rgba(255,255,255,.16); color: #fff; }
.table-wrap { overflow-x: auto; margin: 1.2em 0; border-radius: 10px; border: 1px solid var(--border); }
table {
  width: 100%;
  border-collapse: collapse;
  font-size: .9rem;
  line-height: 1.65;
  background: var(--surface);
}
th, td { padding: 9px 11px; border-bottom: 1px solid var(--border); text-align: left; vertical-align: top; }
th { background: var(--surface-2); font-weight: 650; white-space: nowrap; }
tr:last-child td { border-bottom: none; }
tbody tr:nth-child(even) { background: color-mix(in srgb, var(--surface-2) 55%, transparent); }
img { max-width: 100%; border-radius: 10px; }

/* 移动端 */
.mobile-bar {
  display: none;
  position: fixed;
  top: 0; left: 0; right: 0;
  height: 52px;
  background: color-mix(in srgb, var(--bg) 88%, transparent);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--border);
  z-index: 60;
  align-items: center;
  justify-content: space-between;
  padding: 0 12px;
}
.mobile-title { font-size: 13px; font-weight: 650; }
.menu-btn { display: inline-flex; }
.sidebar-overlay {
  display: none;
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,.35);
  z-index: 40;
}
.sidebar-overlay.show { display: block; }

#backtop {
  position: fixed;
  right: 22px; bottom: 22px;
  width: 42px; height: 42px;
  border-radius: 50%;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
  box-shadow: var(--shadow);
  cursor: pointer;
  display: none;
  z-index: 70;
  font-size: 18px;
}
#backtop.show { display: block; }

@media (max-width: 1080px) {
  main { padding: 54px 40px 120px; }
}
@media (max-width: 900px) {
  .sidebar { transform: translateX(-100%); box-shadow: var(--shadow); }
  .sidebar.open { transform: none; }
  main { margin-left: 0; padding: 78px 22px 100px; }
  .mobile-bar { display: flex; }
  h1 { font-size: 1.65rem; }
  h2 { font-size: 1.25rem; }
  pre { border-radius: 10px; }
}
@media (hover: none) {
  .copy-btn { opacity: 1; }
}
/* 页脚 */
.book-footer {
  margin-top: 72px;
  padding-top: 22px;
  border-top: 1px solid var(--border);
  color: var(--muted);
  font-size: 13px;
  line-height: 1.7;
}
.book-footer p { margin: 0 0 4px; }
.book-footer a { color: var(--accent); }

@media print {
  #progress, .sidebar, .mobile-bar, #backtop, .copy-btn, .search-results { display: none !important; }
  main { margin: 0; max-width: none; padding: 0; }
  body { background: #fff; color: #000; font-size: 11pt; }
  a { color: #000; }
  h1, h2 { break-after: avoid; }
  pre, table, blockquote { break-inside: avoid; }
  pre { background: #f5f5f5; color: #111; border: 1px solid #ddd; box-shadow: none; }
  pre code { color: #111; }
  code { background: #f0f0f0; color: #111; }
}
${fs.readFileSync(path.join(__dirname, 'labs.css'), 'utf8')}</style>
</head>
<body>
<div id="progress"></div>

<div class="mobile-bar">
  <button class="btn menu-btn" id="menuBtn" aria-label="打开目录">☰ 目录</button>
  <div class="mobile-title">AI 入门到实战</div>
  <button class="btn" id="themeBtnMobile" aria-label="切换主题">◐</button>
</div>

<div class="sidebar-overlay" id="overlay"></div>

<aside class="sidebar" id="sidebar">
  <div class="sidebar-head">
    <div class="sidebar-kicker">AI · 实战档</div>
    <div class="sidebar-title">AI 入门到实战</div>
    <div class="sidebar-sub">从三节课到独立开发者</div>
    <div class="sidebar-meta">
      <span>14 章</span>
      <span>约 ${(charCount / 10000).toFixed(1)} 万字</span>
      <span>约 ${readHours} 小时</span>
      <span>作者 ${author}</span>
      <span>v${version} · ${updated}</span>
    </div>
  </div>

  <div class="search-wrap">
    <span class="search-icon">⌕</span>
    <input id="search" type="search" placeholder="搜索章节、概念、代码…  /" autocomplete="off">
    <div class="search-results" id="results"></div>
  </div>

  <nav class="toc" id="toc">
    ${tocHtml}
  </nav>

  <div class="sidebar-foot">
    <div class="sidebar-copy">© 2026 ${author} · 文字 CC BY-NC-SA 4.0 · 代码 MIT</div>
    <button class="btn" id="themeBtn">◐ 深色</button>
    <button class="btn" id="printBtn">打印 / PDF</button>
    <a class="btn" href="AI入门到实战-独立开发者版.md" download>编辑 Markdown</a>
  </div>
</aside>

<main>
${body}
<footer class="book-footer">
  <p><strong>AI 入门到实战 · 独立开发者版</strong> · v${version}</p>
  <p>作者：${author} · © 2026 ${author}</p>
  <p>文字采用 <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/" target="_blank" rel="noopener noreferrer">CC BY-NC-SA 4.0</a>；代码采用 MIT。付费内容（实战交付包 / 专业版）按单独商业许可提供。</p>
</footer>
</main>

<button id="backtop" title="回到顶部">↑</button>

<script>
${fs.readFileSync(path.join(__dirname, 'labs.js'), 'utf8')}</script>
<script>
(function () {
  'use strict';

  var root = document.documentElement;
  var sidebar = document.getElementById('sidebar');
  var overlay = document.getElementById('overlay');
  var menuBtn = document.getElementById('menuBtn');
  var themeBtn = document.getElementById('themeBtn');
  var themeBtnMobile = document.getElementById('themeBtnMobile');
  var printBtn = document.getElementById('printBtn');
  var backtop = document.getElementById('backtop');
  var progress = document.getElementById('progress');
  var search = document.getElementById('search');
  var results = document.getElementById('results');

  // ---------- 主题 ----------
  function applyTheme(theme) {
    root.setAttribute('data-theme', theme);
    try { localStorage.setItem('ai-book-theme', theme); } catch (e) {}
    var label = theme === 'dark' ? '◐ 浅色' : '◐ 深色';
    if (themeBtn) themeBtn.textContent = label;
  }
  var savedTheme = null;
  try { savedTheme = localStorage.getItem('ai-book-theme'); } catch (e) {}
  if (savedTheme) {
    applyTheme(savedTheme);
  } else if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
    applyTheme('dark');
  }
  function toggleTheme() {
    applyTheme(root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark');
  }
  if (themeBtn) themeBtn.addEventListener('click', toggleTheme);
  if (themeBtnMobile) themeBtnMobile.addEventListener('click', toggleTheme);
  if (printBtn) printBtn.addEventListener('click', function () { window.print(); });

  // ---------- 移动端目录 ----------
  function openSidebar(open) {
    sidebar.classList.toggle('open', open);
    overlay.classList.toggle('show', open);
  }
  if (menuBtn) menuBtn.addEventListener('click', function () { openSidebar(!sidebar.classList.contains('open')); });
  if (overlay) overlay.addEventListener('click', function () { openSidebar(false); });
  sidebar.addEventListener('click', function (e) {
    if (e.target.tagName === 'A') openSidebar(false);
  });

  // ---------- 点击章节标题：展开并跳转 ----------
  document.querySelectorAll('.toc-chapter > summary').forEach(function (summary) {
    summary.addEventListener('click', function () {
      var id = summary.parentElement.getAttribute('data-target');
      var target = id ? document.getElementById(id) : null;
      if (target) {
        target.scrollIntoView({ behavior: 'smooth', block: 'start' });
        openSidebar(false);
      }
    });
  });

  // ---------- 表格横向滚动 ----------
  document.querySelectorAll('main table').forEach(function (table) {
    var wrap = document.createElement('div');
    wrap.className = 'table-wrap';
    table.parentNode.insertBefore(wrap, table);
    wrap.appendChild(table);
  });

  // ---------- 代码复制 ----------
  document.querySelectorAll('main pre').forEach(function (pre) {
    var btn = document.createElement('button');
    btn.className = 'copy-btn';
    btn.type = 'button';
    btn.textContent = '复制';
    btn.addEventListener('click', function () {
      var text = pre.innerText.replace(/^复制\\n?/, '');
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () {
          btn.textContent = '已复制';
          setTimeout(function () { btn.textContent = '复制'; }, 1400);
        });
      } else {
        var ta = document.createElement('textarea');
        ta.value = text;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand('copy');
        document.body.removeChild(ta);
        btn.textContent = '已复制';
        setTimeout(function () { btn.textContent = '复制'; }, 1400);
      }
    });
    pre.appendChild(btn);
  });

  // ---------- 搜索索引 ----------
  var index = [];

  document.querySelectorAll('main h1').forEach(function (h) {
    var text = '';
    var el = h.nextElementSibling;
    while (el && el.tagName !== 'H1' && el.tagName !== 'H2') {
      text += ' ' + (el.innerText || '');
      el = el.nextElementSibling;
    }
    index.push({
      id: h.id,
      title: h.innerText.trim(),
      text: text.replace(/\\s+/g, ' ').trim()
    });
  });

  document.querySelectorAll('main h2').forEach(function (h) {
    var text = '';
    var el = h.nextElementSibling;
    while (el && el.tagName !== 'H1' && el.tagName !== 'H2') {
      text += ' ' + (el.innerText || '');
      el = el.nextElementSibling;
    }
    index.push({
      id: h.id,
      title: h.innerText.trim(),
      text: text.replace(/\\s+/g, ' ').trim()
    });
  });

  function escapeHtml(s) {
    return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  function snippet(text, q) {
    var i = text.toLowerCase().indexOf(q.toLowerCase());
    if (i < 0) return text.slice(0, 110);
    var start = Math.max(0, i - 45);
    var end = Math.min(text.length, i + q.length + 70);
    return (start > 0 ? '…' : '') + text.slice(start, end) + (end < text.length ? '…' : '');
  }

  function renderResults(q) {
    results.innerHTML = '';
    if (!q || q.length < 1) {
      results.classList.remove('show');
      return;
    }
    var ql = q.toLowerCase();
    var hits = [];
    for (var i = 0; i < index.length; i++) {
      var item = index[i];
      var inTitle = item.title.toLowerCase().indexOf(ql) >= 0;
      var inText = item.text.toLowerCase().indexOf(ql) >= 0;
      if (inTitle || inText) {
        hits.push({ item: item, score: inTitle ? 2 : 1 });
        if (hits.length >= 40) break;
      }
    }
    hits.sort(function (a, b) { return b.score - a.score; });
    if (!hits.length) {
      results.innerHTML = '<div class="search-empty">没有找到。试试更短的关键词。</div>';
      results.classList.add('show');
      return;
    }
    hits.slice(0, 12).forEach(function (hit) {
      var a = document.createElement('a');
      a.className = 'search-item';
      a.href = '#' + hit.item.id;
      var t = document.createElement('div');
      t.className = 'st';
      t.textContent = hit.item.title;
      var s = document.createElement('div');
      s.className = 'ss';
      s.textContent = snippet(hit.item.text, q);
      a.appendChild(t);
      a.appendChild(s);
      a.addEventListener('click', function () {
        results.classList.remove('show');
        search.value = '';
        openSidebar(false);
      });
      results.appendChild(a);
    });
    results.classList.add('show');
  }

  if (search) {
    search.addEventListener('input', function () { renderResults(search.value.trim()); });
    search.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { results.classList.remove('show'); search.blur(); }
      if (e.key === 'Enter') {
        var first = results.querySelector('.search-item');
        if (first) first.click();
      }
    });
    document.addEventListener('click', function (e) {
      if (!e.target.closest('.search-wrap')) results.classList.remove('show');
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === '/' && document.activeElement.tagName !== 'INPUT' && document.activeElement.tagName !== 'TEXTAREA') {
        e.preventDefault();
        search.focus();
      }
    });
  }

  // ---------- 滚动：进度、当前章节、返回顶部 ----------
  var chapters = Array.prototype.slice.call(document.querySelectorAll('.toc-chapter'));
  var chapterTargets = chapters.map(function (c) {
    return document.getElementById(c.getAttribute('data-target'));
  }).filter(Boolean);
  var subLinks = Array.prototype.slice.call(document.querySelectorAll('.toc-sub a'));
  var subTargets = subLinks.map(function (a) {
    return document.getElementById(a.getAttribute('href').slice(1));
  });

  var ticking = false;
  function updateScroll() {
    var y = window.scrollY || document.documentElement.scrollTop;
    var h = document.documentElement.scrollHeight - window.innerHeight;
    if (progress) progress.style.width = (h > 0 ? (y / h) * 100 : 0) + '%';
    if (backtop) backtop.classList.toggle('show', y > 700);

    var probe = y + 130;
    var activeChapter = null;
    for (var i = 0; i < chapterTargets.length; i++) {
      var top = chapterTargets[i].getBoundingClientRect().top + y;
      if (top <= probe) activeChapter = chapters[i];
    }
    chapters.forEach(function (c) { c.classList.toggle('active', c === activeChapter); });

    var activeSub = null;
    for (var j = 0; j < subTargets.length; j++) {
      if (!subTargets[j]) continue;
      var st = subTargets[j].getBoundingClientRect().top + y;
      if (st <= probe) activeSub = subLinks[j];
    }
    subLinks.forEach(function (a) { a.classList.toggle('active', a === activeSub); });

    ticking = false;
  }
  window.addEventListener('scroll', function () {
    if (!ticking) { window.requestAnimationFrame(updateScroll); ticking = true; }
  }, { passive: true });
  updateScroll();

  if (backtop) {
    backtop.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });
  }
})();
</script>
</body>
</html>`;

fs.writeFileSync(OUT, html, 'utf8');
console.log('OK');
console.log('src chars:', src.length);
console.log('headings:', headings.length, 'rendered:', hi);
console.log('groups:', groups.length);
console.log('out:', OUT);
