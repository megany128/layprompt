// Small desktop screenshots of every published page, for the explorer's "Looks" section.
// Usage (from a folder with playwright installed): node thumbs.mjs <repo>/docs      -> docs/t/<arm>/<model>/<task>.jpg
// Skips thumbnails that already exist. Pages are loaded from disk with the network blocked.
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os';
let chromium; try { ({ chromium } = await import('playwright')); } catch { ({ chromium } = await import('playwright-core')); }
const docs = path.resolve(process.argv[2]); const todo = [];
for (const arm of fs.readdirSync(path.join(docs, 'p'))) for (const model of fs.readdirSync(path.join(docs, 'p', arm))) for (const f of fs.readdirSync(path.join(docs, 'p', arm, model))) {
  const out = path.join(docs, 't', arm, model, f.replace(/\.html$/, '.jpg')); if (!fs.existsSync(out)) todo.push([path.join(docs, 'p', arm, model, f), out]); }
let exe; const base = path.join(os.homedir(), 'Library/Caches/ms-playwright');
if (fs.existsSync(base)) for (const d of fs.readdirSync(base).filter((x) => x.startsWith('chromium_headless_shell-')).sort().reverse()) for (const s of fs.readdirSync(path.join(base, d))) { const p = path.join(base, d, s, 'chrome-headless-shell'); if (fs.existsSync(p) && !exe) exe = p; }
const b = await chromium.launch(exe ? { executablePath: exe } : {});
const ctx = await b.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 0.25, javaScriptEnabled: true }); await ctx.route(/^https?:/, (r) => r.abort());
let i = 0; const work = async () => { for (;;) { const job = todo[i++]; if (!job) return; const pg = await ctx.newPage();
  try { await pg.goto('file://' + job[0], { waitUntil: 'load', timeout: 15000 }); await pg.waitForTimeout(900); fs.mkdirSync(path.dirname(job[1]), { recursive: true }); await pg.screenshot({ path: job[1], type: 'jpeg', quality: 72 }); } catch (e) { console.log('skip', job[0], String(e).slice(0, 80)); }
  await pg.close(); } };
await Promise.all([work(), work()]); await b.close(); console.log(todo.length, 'thumbnails');
