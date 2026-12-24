const fs = require('fs');
const path = require('path');
const p = path.join(__dirname, '..', 'AI入门到实战-独立开发者版.md');
const lines = fs.readFileSync(p, 'utf8').split(/\r?\n/);

let inFence = false;
let table = [];
let tableStart = 0;
const issues = [];

function flush() {
  if (table.length < 2) { table = []; return; }
  const counts = table.map((l) => (l.match(/\|/g) || []).length);
  const first = counts[0];
  const bad = counts.map((c, i) => ({ c, i })).filter((x) => x.c !== first);
  if (bad.length) {
    issues.push({ line: tableStart, expected: first, rows: bad.slice(0, 5) });
  }
  table = [];
}

for (let i = 0; i < lines.length; i++) {
  const line = lines[i];
  if (/^\s*(```+|~~~+)/.test(line)) {
    flush();
    inFence = !inFence;
    continue;
  }
  if (inFence) continue;
  if (/^\s*\|/.test(line)) {
    if (!table.length) tableStart = i + 1;
    table.push(line);
  } else {
    flush();
  }
}
flush();

console.log('table issues:', issues.length);
issues.slice(0, 20).forEach((x) => console.log(x));

const ids = [...fs.readFileSync(p, 'utf8').matchAll(/<a id="([^"]+)"><\/a>/g)].map((m) => m[1]);
const dup = ids.filter((v, i) => ids.indexOf(v) !== i);
console.log('anchor ids:', ids.length, 'dups:', [...new Set(dup)]);
const mdLinks = [...fs.readFileSync(p, 'utf8').matchAll(/\]\(#([^)]+)\)/g)].map((m) => m[1]);
const missing = mdLinks.filter((x) => !ids.includes(x));
console.log('md internal links:', mdLinks.length, 'missing:', [...new Set(missing)]);

const fences = lines.filter((l) => /^\s*(```+|~~~+)/.test(l)).length;
console.log('fence markers:', fences, fences % 2 === 0 ? 'balanced' : 'UNBALANCED');
if (issues.length || dup.length || missing.length || fences % 2 !== 0) process.exitCode = 1;
