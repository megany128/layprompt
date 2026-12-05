// How often do real model pages run into the holes the fixtures demonstrate? One row per page.
// Usage (from a folder with playwright installed): node real-pages-survey.mjs <page dir>...
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os';
async function launch() {
  try { const { chromium } = await import('playwright'); return await chromium.launch({ args: ['--no-sandbox'] }); } catch {}
  const { chromium } = await import('playwright-core');
  const base = path.join(os.homedir(), 'Library/Caches/ms-playwright');
  for (const d of fs.readdirSync(base).filter((x) => x.startsWith('chromium_headless_shell-')).sort().reverse())
    for (const s of fs.readdirSync(path.join(base, d))) { const p = path.join(base, d, s, 'chrome-headless-shell'); if (fs.existsSync(p)) return chromium.launch({ executablePath: p }); }
  throw new Error('no chromium');
}
const browser = await launch();
const cols = ['page', 'words', 'tab_stops', 'stops_without_ring_after_8th', 'targets_not_hittable', 'pointer_cursor_non_controls', 'exempt_small_links_alone_in_li_or_span', 'rules_with_unreadable_transition', 'nested_style_rules', 'inline_motion_styles', 'running_anims_reduced_motion', 'moves_under_reduced_motion', 'links_to_missing_files', 'hash_only_links', 'text_hidden_after_full_scroll', 'overflow_px_at_320', 'overflow_px_at_1280', 'max_chars_per_line_1280', 'imgs', 'inline_svgs_unnamed'];
console.log(cols.join('\t'));
for (const dir of process.argv.slice(2)) {
  if (!fs.existsSync(path.join(dir, 'index.html'))) continue;
  const html = fs.readFileSync(path.join(dir, 'index.html'));
  const open = async (opts) => { const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, reducedMotion: 'no-preference', ...opts });
    await ctx.route('**/*', (route) => { const u = new URL(route.request().url()); if (u.origin !== 'http://site.test') return route.abort(); return u.pathname === '/' ? route.fulfill({ status: 200, contentType: 'text/html; charset=utf-8', body: html }) : route.fulfill({ status: 404, body: '' }); });
    const page = await ctx.newPage(); await page.goto('http://site.test/', { waitUntil: 'load' }); await page.waitForTimeout(600); return page; };
  const row = { page: dir.split('/').filter(Boolean).slice(-3).join('/').replace('/plain/', '/') };
  try {
    let page = await open({});
    Object.assign(row, await page.evaluate(() => {
      const vis = (e) => { const r = e.getBoundingClientRect(), c = getComputedStyle(e); return r.width > 1 && r.height > 1 && c.visibility !== 'hidden' && c.display !== 'none' && +c.opacity > 0.05; };
      const inter = [...document.querySelectorAll('a, button, input, select, textarea, [role=button]')].filter(vis);
      let notHit = 0; for (const e of inter) { e.scrollIntoView({ block: 'center', behavior: 'instant' }); const r = e.getBoundingClientRect(); const x = r.left + r.width / 2, y = r.top + r.height / 2; if (x < 0 || x >= innerWidth || y < 0 || y >= innerHeight) continue; const h = document.elementFromPoint(x, y); if (!h || !(e.contains(h) || h.contains(e) || (h.closest('label') && h.closest('label').control === e))) notHit++; }
      scrollTo({ top: 0, behavior: 'instant' });
      const ptr = [...document.body.querySelectorAll('*')].filter((e) => vis(e) && getComputedStyle(e).cursor === 'pointer' && !e.closest('a, button, input, select, textarea, label, summary, [role=button], [role=tab], [role=link], [tabindex]') && getComputedStyle(e.parentElement).cursor !== 'pointer').length;
      const inlineLink = (e) => e.tagName === 'A' && getComputedStyle(e).display.startsWith('inline') && !!e.closest('p, li, blockquote, figcaption, small, span, td, dd, address');
      const alone = inter.filter((e) => inlineLink(e) && Math.min(e.getBoundingClientRect().width, e.getBoundingClientRect().height) < 24 && e.parentElement.textContent.trim() === e.textContent.trim()).length;
      let unread = 0, nested = 0; const walk = (list) => { for (const r of list) { if (r instanceof CSSStyleRule) { if (/transition\s*:/.test(r.cssText.split('{')[1] || '') && !r.style.transitionDuration && /transition\s*:[^;]*var\(/.test(r.cssText)) unread++; if (r.cssRules && r.cssRules.length) { nested += r.cssRules.length; walk(r.cssRules); } } else if (r.cssRules) walk(r.cssRules); } };
      for (const s of document.styleSheets) { try { walk(s.cssRules); } catch {} }
      const links = [...document.querySelectorAll('a[href]')].map((a) => a.getAttribute('href'));
      return { words: document.body.innerText.trim().split(/\s+/).length, targets_not_hittable: notHit, pointer_cursor_non_controls: ptr, exempt_small_links_alone_in_li_or_span: alone, rules_with_unreadable_transition: unread, nested_style_rules: nested,
        inline_motion_styles: document.querySelectorAll('[style*=transition],[style*=animation]').length, links_to_missing_files: links.filter((h) => !/^(#|[a-z][a-z0-9+.-]*:|\/\/)/i.test(h) && h !== '').length, hash_only_links: links.filter((h) => h === '#').length,
        imgs: document.querySelectorAll('img').length, inline_svgs_unnamed: [...document.querySelectorAll('svg')].filter((s) => vis(s) && !s.closest('[aria-hidden=true]') && s.getAttribute('aria-hidden') !== 'true' && !s.getAttribute('aria-label') && !s.querySelector('title') && s.getAttribute('role') !== 'presentation').length };
    }));
    // keyboard: every tab stop, not only the first eight
    let stops = 0, bad = 0; const seen = new Set();
    for (let i = 0; i < 60; i++) { await page.keyboard.press('Tab'); const f = await page.evaluate(() => { const e = document.activeElement; if (!e || e === document.body) return null; if (!e.dataset.rtSeen) e.dataset.rtSeen = String(Math.random()); const c = getComputedStyle(e); const outline = c.outlineStyle !== 'none' && parseFloat(c.outlineWidth) >= 1 && !/rgba\(\d+, \d+, \d+, 0\)/.test(c.outlineColor); const ring = c.boxShadow !== 'none' && /0px 0px 0px [1-9]/.test(c.boxShadow); return { id: e.dataset.rtSeen, ok: outline || ring }; }); if (!f) { if (stops) break; continue; } if (seen.has(f.id)) break; seen.add(f.id); stops++; if (stops > 8 && !f.ok) bad++; }
    row.tab_stops = stops; row.stops_without_ring_after_8th = bad;
    // reveal-on-scroll: scroll the whole page the way a visitor would, then look for text that is still invisible
    const h = await page.evaluate(() => document.documentElement.scrollHeight);
    for (let y = 0; y <= h; y += 400) { await page.evaluate((y) => scrollTo({ top: y, behavior: 'instant' }), y); await page.waitForTimeout(60); } await page.waitForTimeout(1200);
    row.text_hidden_after_full_scroll = await page.evaluate(() => { let n = 0; for (const el of document.body.querySelectorAll('*')) { if (el.closest('svg, script, style, noscript, template, [hidden], dialog:not([open]), details:not([open])')) continue; const own = [...el.childNodes].filter((x) => x.nodeType === 3 && x.nodeValue.trim().length > 1); if (!own.length) continue; const r = el.getBoundingClientRect(); if (r.width <= 1 || r.height <= 1) continue; let o = 1; for (let p = el; p; p = p.parentElement) { const c = getComputedStyle(p); if (c.display === 'none' || c.visibility === 'hidden') { o = 1; break; } o *= +c.opacity; } if (o < 0.05) n += own.map((x) => x.nodeValue.trim()).join(' ').length; } return n; });
    for (const w of [320, 1280]) { await page.setViewportSize({ width: w, height: 844 }); await page.waitForTimeout(150); row['overflow_px_at_' + w] = await page.evaluate(() => Math.max(0, document.documentElement.scrollWidth - innerWidth)); }
    row.max_chars_per_line_1280 = await page.evaluate(() => Math.max(0, ...[...document.querySelectorAll('p, li')].map((el) => { const c = getComputedStyle(el); const lh = parseFloat(c.lineHeight) || parseFloat(c.fontSize) * 1.2; const lines = Math.round(el.getBoundingClientRect().height / lh); const t = el.innerText.trim().length; return lines >= 3 && el.children.length < 3 ? Math.round(t / lines) : 0; })));
    await page.context().close();
    // reduced motion: is anything still animating, and does the picture still change?
    page = await open({ reducedMotion: 'reduce' });
    row.running_anims_reduced_motion = await page.evaluate(() => document.getAnimations().filter((a) => a.playState === 'running' && (a.effect.getComputedTiming().duration > 100)).length);
    const a = await page.screenshot(), _ = await page.waitForTimeout(500), b = await page.screenshot();
    row.moves_under_reduced_motion = Buffer.compare(a, b) === 0 ? 0 : 1;
    await page.context().close();
  } catch (e) { row.words = 'error ' + String(e).slice(0, 80); }
  console.log(cols.map((c) => row[c] ?? '').join('\t'));
}
await browser.close();
