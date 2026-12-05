// Evidence for the top finding. Runs the grader's own craftChecks() on real model pages twice:
//   as shipped, and with one change: scrollIntoView(..., behavior: 'instant').
// Shows how much text contrast_aa really judged, and which pages flip from pass to fail once it can see below the fold.
// Usage (from a folder with playwright installed): node smooth-scroll-impact.mjs <grader.mjs> <page dir>...
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os';
async function launch() {
  try { const { chromium } = await import('playwright'); return await chromium.launch({ args: ['--no-sandbox'] }); } catch {}
  const { chromium } = await import('playwright-core');
  const base = path.join(os.homedir(), 'Library/Caches/ms-playwright');
  for (const d of fs.readdirSync(base).filter((x) => x.startsWith('chromium_headless_shell-')).sort().reverse())
    for (const s of fs.readdirSync(path.join(base, d))) { const p = path.join(base, d, s, 'chrome-headless-shell'); if (fs.existsSync(p)) return chromium.launch({ executablePath: p }); }
  throw new Error('no chromium');
}
const src = fs.readFileSync(process.argv[2], 'utf8');
const body = src.slice(src.indexOf('function craftChecks()'), src.indexOf('async function focusRing'));
// expose how many characters were judged (the grader computes it but does not report it)
const instrument = (s) => s.replace('info.low_contrast_examples = lowEx;', 'info.low_contrast_examples = lowEx; info.chars = chars; info.checkedChars = checkedChars;');
const wrap = (s) => '(() => { ' + s + '; return craftChecks(); })()';
const asShipped = wrap(instrument(body));
const needle = "el.scrollIntoView({ block: 'center', inline: 'nearest' })";
if (!body.includes(needle)) throw new Error('grader changed: scrollIntoView call not found');
const instant = wrap(instrument(body.replace(needle, "el.scrollIntoView({ block: 'center', inline: 'nearest', behavior: 'instant' })")));
const browser = await launch();
console.log(['page', 'smooth_scroll_css', 'judged_share_shipped', 'contrast_shipped', 'judged_share_instant', 'contrast_instant', 'low_share_instant', 'examples_instant'].join('\t'));
for (const dir of process.argv.slice(3)) {
  if (!fs.existsSync(path.join(dir, 'index.html'))) continue;
  const html = fs.readFileSync(path.join(dir, 'index.html'));
  const run = async (code) => {
    const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, reducedMotion: 'no-preference' });
    await ctx.route('**/*', (route) => { const u = new URL(route.request().url()); if (u.origin !== 'http://site.test') return route.abort(); return route.fulfill({ status: 200, contentType: 'text/html; charset=utf-8', body: html }); });
    const page = await ctx.newPage(); await page.goto('http://site.test/', { waitUntil: 'load' }); await page.waitForTimeout(600);
    const r = await page.evaluate(code); await ctx.close(); return r;
  };
  const a = await run(asShipped), b = await run(instant);
  const share = (r) => (r.info.chars ? r.info.checkedChars / r.info.chars : 0).toFixed(2);
  console.log([dir.split('/').filter(Boolean).slice(-3).join('/').replace('/plain/', '/'), /scroll-behavior:\s*smooth/.test(html) ? 'smooth' : '-', share(a), a.out.contrast_aa, share(b), b.out.contrast_aa, b.info.low_contrast_share.toFixed(3), b.info.low_contrast_examples.slice(0, 3).join(' | ')].join('\t'));
}
await browser.close();
