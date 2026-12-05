// Plain Ask grader. Renders the page an agent built and scores, in code only:
//   craft  – details a design engineer ships without being asked (seven categories, equal weight).
//            Static checks read the rendered page; behaviour checks use it: they tab, tap, submit, shrink the
//            screen, lengthen the text, switch JavaScript off and ask for reduced motion.
//   fp_*   – a design fingerprint (type, colour, shape, density) used by metric.py to measure range across tasks
// Usage: node grade.mjs <siteDir> <reward.json>
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';

async function launch() {
  try { const { chromium } = await import('playwright'); return await chromium.launch({ args: ['--no-sandbox', '--disable-dev-shm-usage'] }); } catch {}
  const { chromium } = await import('playwright-core'); // local development fallback: cached headless shell
  const base = path.join(os.homedir(), 'Library/Caches/ms-playwright');
  for (const d of fs.readdirSync(base).filter((x) => x.startsWith('chromium_headless_shell-')).sort().reverse())
    for (const s of fs.readdirSync(path.join(base, d))) { const p = path.join(base, d, s, 'chrome-headless-shell'); if (fs.existsSync(p)) return chromium.launch({ executablePath: p }); }
  throw new Error('no chromium');
}

const MIME = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.mjs': 'text/javascript', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.json': 'application/json', '.woff2': 'font/woff2', '.ico': 'image/x-icon' };
const ORIGIN = 'http://site.test';
async function open(browser, dir, viewport, opts = {}) {
  const ctx = await browser.newContext({ viewport, reducedMotion: opts.reduce ? 'reduce' : 'no-preference', javaScriptEnabled: opts.js !== false });
  const log = { external: [], errors: [], dialogs: 0 };
  // The page is served from disk; every request that leaves the folder is refused, so nothing depends on the network.
  await ctx.route('**/*', (route) => {
    const u = new URL(route.request().url());
    if (u.origin !== ORIGIN) { if (/^https?:$/.test(u.protocol) && !route.request().isNavigationRequest()) log.external.push(u.host); return route.abort(); }
    let f = path.join(dir, decodeURIComponent(u.pathname)); if (u.pathname.endsWith('/')) f = path.join(f, 'index.html');
    if (!f.startsWith(dir) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) return route.fulfill({ status: 404, body: '' });
    return route.fulfill({ status: 200, contentType: MIME[path.extname(f).toLowerCase()] || 'application/octet-stream', body: fs.readFileSync(f) });
  });
  const page = await ctx.newPage();
  page.on('pageerror', (e) => log.errors.push(String(e).slice(0, 120)));
  page.on('dialog', (d) => { log.dialogs++; d.accept().catch(() => {}); });
  await page.goto(ORIGIN + '/', { waitUntil: 'load', timeout: 20000 });
  await page.waitForTimeout(opts.settle ?? 600);
  return { ctx, page, log };
}
const reload = async (page) => { await page.goto(ORIGIN + '/', { waitUntil: 'load', timeout: 20000 }).catch(() => {}); await page.waitForTimeout(500); };

// ---------- helpers that run inside the page ----------
const HELPERS = String.raw`
const __vis = (e) => { const r = e.getBoundingClientRect(), c = getComputedStyle(e); return r.width > 1 && r.height > 1 && c.visibility !== 'hidden' && c.display !== 'none' && +c.opacity > 0.05; };
const __opacity = (e) => { let o = 1; for (let p = e; p && p.nodeType === 1; p = p.parentElement) o *= +getComputedStyle(p).opacity; return o; };
const __textEls = () => { const out = []; for (const el of document.body.querySelectorAll('*')) { if (el.closest('svg, script, style, noscript, template, [aria-hidden="true"]')) continue; const own = [...el.childNodes].filter((n) => n.nodeType === 3 && n.nodeValue.trim().length > 1); if (own.length) out.push([el, own]); } return out; };
const __box = (nodes) => { let l = 1e9, t = 1e9, r = -1e9, b = -1e9; const rg = document.createRange(); for (const n of nodes) { rg.selectNodeContents(n); for (const q of rg.getClientRects()) { if (q.width < 1) continue; l = Math.min(l, q.left); t = Math.min(t, q.top); r = Math.max(r, q.right); b = Math.max(b, q.bottom); } } return r < l ? null : { left: l, top: t, right: r, bottom: b }; };
// Text that is partly cut off: by a box with overflow hidden, or by the edge of the screen. Text that is wholly hidden
// (a closed menu or accordion), deliberately truncated, or inside something that scrolls or moves is not counted.
const __clipped = () => { let chars = 0; const ex = []; const docW = document.documentElement.clientWidth;
  for (const [el, own] of __textEls()) { if (!__vis(el)) continue; const c = getComputedStyle(el); if (c.textOverflow === 'ellipsis' || (c.webkitLineClamp && c.webkitLineClamp !== 'none')) continue;
    const r = __box(own); if (!r) continue; const tol = Math.max(4, parseFloat(c.fontSize) * 0.3); let hit = null, skip = false;
    for (let p = el; p && p !== document.documentElement; p = p.parentElement) { const pc = getComputedStyle(p);
      if (pc.transform !== 'none' || pc.animationName !== 'none' || pc.textOverflow === 'ellipsis' || (pc.webkitLineClamp && pc.webkitLineClamp !== 'none')) { skip = true; break; }
      const ox = pc.overflowX, oy = pc.overflowY; if (/auto|scroll/.test(ox + oy)) { skip = true; break; }
      const hx = /hidden|clip/.test(ox), hy = /hidden|clip/.test(oy); if (!hx && !hy) continue; if (p === document.body) continue;
      const q = p.getBoundingClientRect(); const inside = r.right > q.left && r.left < q.right && r.bottom > q.top && r.top < q.bottom; if (!inside) { skip = true; break; }
      if ((hx && (r.right > q.right + tol || r.left < q.left - tol)) || (hy && (r.bottom > q.bottom + tol || r.top < q.top - tol))) { hit = 'box'; break; } }
    if (skip) continue;
    if (!hit && r.left < docW - 2 && r.right > 2 && (r.right > docW + tol || r.left < -tol)) hit = 'screen edge';
    if (hit) { const t = own.map((n) => n.nodeValue.trim()).join(' '); chars += t.length; if (ex.length < 4) ex.push(t.slice(0, 30) + ' (' + hit + ')'); } }
  return { chars, ex }; };
const __overflow = () => document.documentElement.scrollWidth > innerWidth + 1;
const __visibleChars = () => { let n = 0; for (const [el, own] of __textEls()) { if (!__vis(el) || __opacity(el) < 0.15) continue; const r = el.getBoundingClientRect(); if (r.right < 0 || r.left > document.documentElement.clientWidth) continue; n += own.reduce((a, t) => a + t.nodeValue.trim().length, 0); } return n; };
const __moving = async (gap) => { const a = []; let i = 0; for (const e of document.body.querySelectorAll('*')) { if (i++ > 5000) break; const r = e.getBoundingClientRect(); if (r.width < 2 || r.height < 2 || r.bottom < 0 || r.top > innerHeight) continue; a.push([e, r.x, r.y, r.width, r.height]); }
  const moved = new Set(); for (let k = 0; k < 5; k++) { await new Promise((r) => setTimeout(r, gap / 5 + k * 17)); for (const [e, x, y, w, h] of a) { const r = e.getBoundingClientRect(); if (Math.abs(r.x - x) > 1 || Math.abs(r.y - y) > 1 || Math.abs(r.width - w) > 1 || Math.abs(r.height - h) > 1) moved.add(e); } } return moved.size; };
`;
const ev = (page, fn, arg) => page.evaluate(`(async () => { ${HELPERS}; return (${fn.toString()})(${JSON.stringify(arg ?? null)}); })()`);

// ---------- craft checks (run at a phone viewport) ----------
function craftChecks() {
  const out = {}, info = {};
  const vis = (e) => { const r = e.getBoundingClientRect(), c = getComputedStyle(e); return r.width > 1 && r.height > 1 && c.visibility !== 'hidden' && c.display !== 'none' && +c.opacity > 0.05; };
  const rules = [];
  const walk = (list, media) => { for (const r of list) { if (r instanceof CSSMediaRule) walk(r.cssRules, media + ' ' + r.conditionText); else if (r instanceof CSSKeyframesRule || r instanceof CSSStyleRule) rules.push({ r, media }); else if (r.cssRules) walk(r.cssRules, media); } };
  for (const s of document.styleSheets) { try { walk(s.cssRules, ''); } catch {} }
  const styleRules = rules.filter((x) => x.r instanceof CSSStyleRule), keyframes = rules.filter((x) => x.r instanceof CSSKeyframesRule);
  const allCss = [...document.querySelectorAll('style')].map((s) => s.textContent).join('\n') + [...document.styleSheets].map((s) => { try { return [...s.cssRules].map((r) => r.cssText).join('\n'); } catch { return ''; } }).join('\n');

  // Motion
  const hasMotion = keyframes.length > 0 || styleRules.some((x) => x.r.style.transitionDuration && !/^0s(, 0s)*$/.test(x.r.style.transitionDuration));
  out.reduced_motion = hasMotion ? /prefers-reduced-motion/.test(allCss) : null;
  out.no_transition_all = hasMotion ? !styleRules.some((x) => /(^|,\s*)all(\s*,|$)/.test(x.r.style.transitionProperty || '') && x.r.style.transitionDuration && !/^0s(, 0s)*$/.test(x.r.style.transitionDuration)) : null;
  out.no_layout_keyframes = keyframes.length ? !keyframes.some((k) => [...k.r.cssRules].some((f) => [...f.style].some((p) => /^(width|height|top|left|right|bottom|margin|padding|inset)/.test(p)))) : null;
  const hover = styleRules.filter((x) => /:hover/.test(x.r.selectorText));
  info.hover_gated = hover.length ? (hover.every((x) => /hover:\s*hover/.test(x.media)) ? 1 : 0) : null;

  // Integrity
  out.lang = !!document.documentElement.getAttribute('lang');
  out.one_h1 = document.querySelectorAll('h1').length === 1;
  const hs = [...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].filter(vis).map((h) => +h.tagName[1]);
  out.heading_order = hs.length ? hs.every((l, i) => i === 0 || l - hs[i - 1] <= 1) : false;
  const imgs = [...document.querySelectorAll('img')]; out.img_alt = imgs.length ? imgs.every((i) => i.hasAttribute('alt')) : null;
  const inter = [...document.querySelectorAll('a, button, input, select, textarea, [role=button]')].filter(vis);
  const links = inter.filter((e) => e.tagName === 'A');
  const dead = links.filter((a) => { const h = a.getAttribute('href'); return !h || h === '#' || /^javascript:/i.test(h) || (h.startsWith('#') && h.length > 1 && !document.getElementById(decodeURIComponent(h.slice(1))) && !document.getElementsByName(h.slice(1)).length); });
  out.no_dead_links = links.length ? dead.length === 0 : null; info.dead_links = dead.length; info.links = links.length;

  // Keyboard
  out.no_div_buttons = ![...document.querySelectorAll('div[onclick], span[onclick], li[onclick], img[onclick]')].some((e) => !e.hasAttribute('role') || !e.hasAttribute('tabindex'));
  const inputs = [...document.querySelectorAll('input:not([type=hidden]), select, textarea')].filter(vis);
  out.inputs_labelled = inputs.length ? inputs.every((i) => (i.labels && i.labels.length) || i.hasAttribute('aria-label') || i.hasAttribute('aria-labelledby') || ['submit', 'button'].includes(i.type)) : null;

  // Touch
  out.viewport_meta = !!document.querySelector('meta[name=viewport][content*="width=device-width"]');
  out.no_h_overflow = document.documentElement.scrollWidth <= innerWidth + 1;
  const inlineLink = (e) => e.tagName === 'A' && getComputedStyle(e).display.startsWith('inline') && !!e.closest('p, li, blockquote, figcaption, small, span, td, dd, address');
  const targets = inter.filter((e) => !inlineLink(e) && !(e.tagName === 'INPUT' && ['checkbox', 'radio'].includes(e.type) && e.closest('label')));
  const small = targets.filter((e) => { const r = e.getBoundingClientRect(); return Math.min(r.width, r.height) < 24; });
  out.tap_24 = targets.length ? small.length === 0 : null; info.small_targets = small.length; info.targets = targets.length;
  const typed = inputs.filter((i) => !['checkbox', 'radio', 'range', 'submit', 'button', 'color', 'file'].includes(i.type));
  out.input_16px = typed.length ? typed.every((i) => parseFloat(getComputedStyle(i).fontSize) >= 16) : null;

  // Legibility: contrast and size, weighted by how much text is affected.
  const lum = (r, g, b) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
  const cv = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
  const rgba = (c) => { cv.clearRect(0, 0, 1, 1); cv.fillStyle = 'rgba(0,0,0,0)'; cv.fillStyle = c; cv.fillRect(0, 0, 1, 1); const d = cv.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; };
  let chars = 0, lowChars = 0, tinyChars = 0, checkedChars = 0; const lowEx = [], tinyEx = [];
  for (const el of document.body.querySelectorAll('*')) {
    if (el.closest('svg, [aria-hidden="true"], script, style, noscript, template') || !vis(el)) continue;
    const own = [...el.childNodes].filter((n) => n.nodeType === 3 && n.nodeValue.trim().length > 1);
    if (!own.length) continue;
    const text = own.map((n) => n.nodeValue.trim()).join(' '); const n = text.length;
    const c = getComputedStyle(el); const size = parseFloat(c.fontSize);
    if (c.webkitTextFillColor && rgba(c.webkitTextFillColor)[3] < 0.5) continue; // gradient/clip text
    const outlined = parseFloat(c.webkitTextStrokeWidth) > 0 || (c.textShadow && c.textShadow !== 'none'); // an outline or shadow can carry the contrast: not judged
    chars += n;
    if (size < 12) { tinyChars += n; if (tinyEx.length < 4) tinyEx.push(`${text.slice(0, 28)} (${size}px)`); }
    // Background actually painted under the text: walk the hit-test stack at the first text line.
    el.scrollIntoView({ block: 'center', inline: 'nearest' });
    const range = document.createRange(); range.selectNodeContents(own[0]); const rect = range.getClientRects()[0]; if (!rect || rect.width < 2) continue;
    const x = Math.min(innerWidth - 1, Math.max(0, rect.left + Math.min(rect.width / 2, 12))), y = rect.top + rect.height / 2;
    if (y < 0 || y >= innerHeight) continue;
    const stack = document.elementsFromPoint(x, y); const at = stack.indexOf(el);
    if (at < 0) continue; // covered by something else: not judged
    let bg = null, unknown = at > 0 && stack.slice(0, at).some((s) => !el.contains(s) && !s.contains(el));
    for (const s of stack.slice(at)) { const sc = getComputedStyle(s); if (sc.backgroundImage !== 'none' || +sc.opacity < 1 || s.tagName === 'IMG' || s.tagName === 'VIDEO' || s.tagName === 'CANVAS' || s.tagName === 'svg') { unknown = true; break; } const b = rgba(sc.backgroundColor); if (b[3] > 0.97) { bg = b; break; } if (b[3] > 0.03) { unknown = true; break; } }
    if (unknown || outlined) continue; if (!bg) bg = [255, 255, 255, 1];
    for (let p = el; p && p !== document.documentElement; p = p.parentElement) if (+getComputedStyle(p).opacity < 1) { unknown = true; break; }
    if (unknown) continue;
    const fg = rgba(c.color); const a = fg[3]; const mix = [0, 1, 2].map((i) => fg[i] * a + bg[i] * (1 - a));
    const L1 = lum(...mix), L2 = lum(bg[0], bg[1], bg[2]); const ratio = (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05);
    const large = size >= 24 || (size >= 18.66 && +c.fontWeight >= 700);
    checkedChars += n;
    if (ratio < (large ? 3 : 4.5) - 0.05) { lowChars += n; if (lowEx.length < 5) lowEx.push(`${text.slice(0, 28)} (${ratio.toFixed(2)}:1, ${size}px)`); }
  }
  scrollTo(0, 0);
  info.low_contrast_share = checkedChars ? lowChars / checkedChars : 0; info.tiny_text_share = chars ? tinyChars / chars : 0;
  info.low_contrast_examples = lowEx; info.tiny_examples = tinyEx;
  out.contrast_aa = checkedChars ? lowChars === 0 : null;
  out.no_tiny_text = chars ? tinyChars === 0 : null;
  return { out, info };
}

// ---------- extra static checks (phone viewport) ----------
function staticExtra() {
  const out = {}, info = {};
  out.title = document.title.trim().length > 1 && !/^(document|untitled|index)$/i.test(document.title.trim());
  out.main_landmark = !!document.querySelector('main, [role=main]');
  // Every control has a name a screen reader can announce (WCAG 4.1.2).
  const controls = [...document.querySelectorAll('button, a[href], [role=button], input[type=submit], input[type=button], summary')].filter(__vis);
  const name = (e) => (e.getAttribute('aria-label') || '').trim() || (e.getAttribute('aria-labelledby') && document.getElementById(e.getAttribute('aria-labelledby').split(' ')[0])?.textContent.trim()) || (e.innerText || '').trim() || (e.getAttribute('title') || '').trim() || e.value || [...e.querySelectorAll('img[alt], svg[aria-label], svg title')].map((i) => i.getAttribute('alt') || i.getAttribute('aria-label') || i.textContent).join('').trim();
  const unnamed = controls.filter((e) => !name(e)); out.controls_named = controls.length ? unnamed.length === 0 : null; info.unnamed_controls = unnamed.length;
  // Personal fields say what they are, so browsers can fill them in (WCAG 1.3.5) and phones show the right keyboard.
  const fields = [...document.querySelectorAll('input:not([type=hidden]):not([type=submit]):not([type=button]):not([type=checkbox]):not([type=radio]), textarea')].filter(__vis);
  const kind = (i) => { const lab = ((i.labels && [...i.labels].map((l) => l.textContent).join(' ')) || '') + ' ' + (i.getAttribute('aria-label') || '') + ' ' + (i.name || '') + ' ' + (i.id || '') + ' ' + (i.placeholder || '');
    if (i.type === 'email' || /e-?mail/i.test(lab)) return 'email'; if (i.type === 'tel' || /phone|mobile|\btel\b/i.test(lab)) return 'tel';
    if (i.tagName === 'INPUT' && /(^|[^a-z])(your |full |first |last )?name\b/i.test(lab) && !/business|company|pet|child|kid|dog|event|team|school|org/i.test(lab)) return 'name'; return null; };
  const personal = fields.map((i) => [i, kind(i)]).filter((x) => x[1]);
  out.input_autocomplete = personal.length ? personal.every(([i]) => { const a = (i.getAttribute('autocomplete') || '').trim().toLowerCase(); return a && a !== 'off' && a !== 'on'; }) : null;
  const typed = personal.filter((x) => x[1] !== 'name'); out.input_types = typed.length ? typed.every(([i, k]) => i.type === k) : null;
  const cl = __clipped(); out.no_clipped_text = cl.chars === 0; info.clipped = cl.ex; info.clipped_chars = cl.chars;
  const paras = [...document.querySelectorAll('p, li')].filter((e) => __vis(e) && e.textContent.trim().length >= 60 && !e.closest('footer')).map((e) => parseFloat(getComputedStyle(e).fontSize)).sort((a, b) => a - b);
  info.body_px = paras.length ? paras[Math.floor(paras.length / 2)] : null;
  return { out, info };
}

// What would move: CSS animations with movement keyframes, and slow transitions on movement properties.
function motionScan() {
  const MOVE = /^(transform|translate|scale|rotate|top|left|right|bottom|inset|margin|width|height|max-height|background-position|offset)/;
  const kf = {}; const walk = (list) => { for (const r of list) { if (r instanceof CSSKeyframesRule) kf[r.name] = [...r.cssRules].some((f) => [...f.style].some((p) => MOVE.test(p))); else if (r.cssRules) walk(r.cssRules); } };
  for (const s of document.styleSheets) { try { walk(s.cssRules); } catch {} }
  const secs = (v) => v.split(',').map((x) => (x.trim().endsWith('ms') ? parseFloat(x) / 1000 : parseFloat(x) || 0));
  let n = 0; const ex = [];
  for (const el of document.querySelectorAll('body, body *')) for (const pseudo of [null, '::before', '::after']) {
    const c = getComputedStyle(el, pseudo); if (pseudo && (c.content === 'none' || c.content === 'normal')) continue; let hit = false;
    if (c.animationName !== 'none') { const names = c.animationName.split(',').map((x) => x.trim()), d = secs(c.animationDuration); names.forEach((nm, i) => { if (kf[nm] && d[i % d.length] >= 0.2) hit = true; }); }
    if (!hit && !/^0s(, 0s)*$/.test(c.transitionDuration)) { const props = c.transitionProperty.split(',').map((x) => x.trim()), d = secs(c.transitionDuration); props.forEach((pr, i) => { if (MOVE.test(pr) && d[i % d.length] > 0.3) hit = true; }); }
    if (hit) { n++; if (ex.length < 3) ex.push(el.tagName.toLowerCase() + (typeof el.className === 'string' && el.className ? '.' + el.className.trim().split(/\s+/)[0] : '') + (pseudo || '')); } }
  return { n, ex };
}

// Tab through the page: every stop needs a visible focus indicator, and has to be on screen and not covered
// (WCAG 2.4.7, 2.4.11). Stops inside a closed off-canvas menu or under a sticky header fail the second check.
async function tabThrough(page, stops = 25) {
  let seen = 0, ring = 0, lost = 0; const lostEx = [];
  for (let i = 0; i < stops; i++) {
    await page.keyboard.press('Tab'); await page.waitForTimeout(60);
    const r = await ev(page, () => { const e = document.activeElement; if (!e || e === document.body || e.tagName === 'IFRAME') return null; const c = getComputedStyle(e);
      const outline = c.outlineStyle !== 'none' && parseFloat(c.outlineWidth) >= 1 && !/rgba\(\d+, \d+, \d+, 0\)/.test(c.outlineColor); const ringed = c.boxShadow !== 'none' && /0px 0px 0px [1-9]/.test(c.boxShadow);
      const q = e.getBoundingClientRect(); let seenOk = q.width > 1 && q.height > 1 && __opacity(e) > 0.15 && c.visibility !== 'hidden' && q.bottom > 0 && q.top < innerHeight && q.right > 0 && q.left < innerWidth;
      if (seenOk) { const pts = [[q.left + q.width / 2, q.top + q.height / 2], [q.left + Math.min(8, q.width / 2), q.top + Math.min(8, q.height / 2)], [q.right - Math.min(8, q.width / 2), q.bottom - Math.min(8, q.height / 2)]];
        seenOk = pts.some(([x, y]) => { const t = document.elementFromPoint(Math.max(0, Math.min(innerWidth - 1, x)), Math.max(0, Math.min(innerHeight - 1, y))); return t && (t === e || e.contains(t) || t.contains(e) || (t.closest('label') && t.closest('label').contains(e))); }); }
      return { ok: outline || ringed, seenOk, what: (e.innerText || e.getAttribute('aria-label') || e.tagName).trim().slice(0, 24) }; });
    if (!r) continue; seen++; if (r.ok) ring++; if (!r.seenOk) { lost++; if (lostEx.length < 3) lostEx.push(r.what); }
  }
  return { focus_ring: seen ? ring === seen : null, focus_not_lost: seen ? lost === 0 : null, lostEx };
}

// Everything in the desktop navigation can be reached on a phone, directly or through one menu button that works.
async function navReachable(page, hrefs) {
  if (!hrefs.length) return { nav_reachable: null };
  const count = () => ev(page, (hs) => { const seen = hs.filter((h) => [...document.querySelectorAll('a[href]')].some((a) => { if (a.getAttribute('href') !== h || !__vis(a) || __opacity(a) < 0.15) return false; const r = a.getBoundingClientRect(); if (r.bottom < 0 || r.top > innerHeight || r.right < 2 || r.left > innerWidth - 2) return false; const t = document.elementFromPoint(Math.max(1, Math.min(innerWidth - 2, r.left + r.width / 2)), Math.max(1, Math.min(innerHeight - 2, r.top + r.height / 2))); return !!t && (t === a || a.contains(t) || t.contains(a)); })); return seen.length; }, hrefs);
  const need = Math.ceil(hrefs.length / 2);
  await page.evaluate(() => scrollTo(0, 0)); if (await count() >= need) return { nav_reachable: true, menu: 'inline' };
  const toggles = await page.$$('header button, nav button, header [role=button], nav [role=button], header summary, nav summary, header label[for], nav label[for], button[aria-controls], button[aria-expanded], [class*=hamburger], [class*=burger], [class*=menu-toggle], [class*=nav-toggle], [aria-label*=menu i]');
  for (const t of toggles.slice(0, 4)) {
    if (!(await t.isVisible().catch(() => false))) continue;
    const before = await t.getAttribute('aria-expanded').catch(() => null);
    try { await t.click({ timeout: 1200 }); } catch { continue; }
    await page.waitForTimeout(600);
    if (await count() >= need) { const after = await t.getAttribute('aria-expanded').catch(() => null); return { nav_reachable: true, menu: 'toggle', menu_state_exposed: before !== null && after !== null && before !== after }; }
  }
  return { nav_reachable: false, menu: 'none' };
}

async function linesAndNav(page) {
  return ev(page, () => { const out = {};
    // Line length: paragraphs of running text should not run far past the 45 to 75 characters typographers recommend (WCAG 1.4.8 caps at 80).
    const cpl = []; for (const p of document.querySelectorAll('p')) { if (!__vis(p)) continue; const t = p.innerText.trim(); const c = getComputedStyle(p); const lh = parseFloat(c.lineHeight) || parseFloat(c.fontSize) * 1.2; const lines = Math.round(p.getBoundingClientRect().height / lh); if (lines >= 3 && t.length >= 200) cpl.push(t.length / (lines - 0.5)); }
    cpl.sort((a, b) => a - b); out.cpl = cpl.length ? cpl[Math.floor(cpl.length / 2)] : null; out.cpl_max = cpl.length ? cpl[cpl.length - 1] : null;
    const hs = []; for (const a of document.querySelectorAll('header a[href], nav a[href]')) { if (!__vis(a)) continue; const h = a.getAttribute('href'); if (!h || h === '#' || h === '/' || /^#(top|home)?$/i.test(h) || hs.includes(h)) continue; if (a.querySelector('img, svg') && !a.innerText.trim()) continue; hs.push(h); }
    out.nav = hs.slice(0, 10); out.overflow = __overflow(); return out; });
}

// Buttons give feedback when hovered and when pressed (Emil Kowalski, ui-polish: "buttons must feel responsive to press").
async function buttonStates(page) {
  const sig = (i) => ev(page, (idx) => { const e = window.__paBtns[idx]; if (!e) return null; const one = (x) => { const c = getComputedStyle(x); return [c.backgroundColor, c.backgroundImage, c.color, c.boxShadow, c.transform, c.translate, c.scale, c.borderTopColor, c.opacity, c.filter, c.textDecorationLine, c.outlineWidth].join('|'); }; const b = getComputedStyle(e, '::before'), a = getComputedStyle(e, '::after'); return one(e) + [...e.querySelectorAll('*')].slice(0, 6).map(one).join('#') + [b.transform, b.opacity, b.backgroundColor, b.width, a.transform, a.opacity, a.backgroundColor, a.width].join('|'); }, i);
  const n = await ev(page, () => { const pageBg = getComputedStyle(document.body).backgroundColor; const seen = new Set(); window.__paBtns = [...document.querySelectorAll('button, a[href], [role=button], input[type=submit]')].filter((e) => { if (!__vis(e) || e.disabled) return false; const c = getComputedStyle(e), r = e.getBoundingClientRect(); const filled = (!/rgba\(.*, 0\)|transparent/.test(c.backgroundColor) && c.backgroundColor !== pageBg) || c.backgroundImage !== 'none' || parseFloat(c.borderTopWidth) >= 1; if (!filled || r.height < 28 || r.height > 96 || r.width > 520 || r.width < 40) return false; const k = e.className + '|' + e.tagName; if (seen.has(k)) return false; seen.add(k); return true; }).slice(0, 3); return window.__paBtns.length; });
  if (!n) return { hover_state: null, press_state: null };
  let hov = 0, prs = 0, tried = 0;
  for (let i = 0; i < n; i++) { try {
    await page.mouse.move(2, 2); const h = await page.evaluateHandle((idx) => window.__paBtns[idx], i); const el = h.asElement(); await el.scrollIntoViewIfNeeded({ timeout: 1500 }); await page.waitForTimeout(150);
    const base = await sig(i); await el.hover({ timeout: 1500 }); await page.waitForTimeout(420); const hover = await sig(i);
    await page.mouse.down(); await page.waitForTimeout(260); const press = await sig(i); await page.mouse.move(2, 2); await page.mouse.up(); await page.waitForTimeout(120);
    tried++; if (hover !== base) hov++; if (press !== hover) prs++; } catch {} }
  return tried ? { hover_state: hov === tried, press_state: prs === tried } : { hover_state: null, press_state: null };
}

// Clicking a navigation link lands on its section with the heading in view, not tucked under a sticky header.
async function anchors(page) {
  const list = await ev(page, () => { window.__paAnch = [...document.querySelectorAll('header a[href^="#"], nav a[href^="#"]')].filter((a) => { const id = decodeURIComponent(a.getAttribute('href').slice(1)); const t = id && document.getElementById(id); return __vis(a) && t && t.getBoundingClientRect().top + scrollY > innerHeight * 0.6; }).slice(0, 4); return window.__paAnch.length; });
  if (!list) return { anchor_lands: null };
  let ok = 0, tried = 0; const bad = [];
  for (let i = 0; i < list; i++) { try {
    await page.evaluate(() => scrollTo(0, 0)); await page.waitForTimeout(150);
    const h = (await page.evaluateHandle((idx) => window.__paAnch[idx], i)).asElement(); await h.click({ timeout: 1500 });
    let last = -1; for (let k = 0; k < 12; k++) { await page.waitForTimeout(160); const y = await page.evaluate(() => scrollY); if (y === last) break; last = y; }
    const r = await ev(page, (idx) => { const a = window.__paAnch[idx]; const t = document.getElementById(decodeURIComponent(a.getAttribute('href').slice(1))); const hd = t.matches('h1,h2,h3,h4') ? t : (t.querySelector('h1,h2,h3,h4') || t); const q = hd.getBoundingClientRect();
      if (q.top < -2) return { ok: false, why: 'heading scrolled past the top' }; if (q.top > innerHeight - 10) return { ok: false, why: 'did not scroll to the section' };
      const el = document.elementFromPoint(Math.max(1, Math.min(innerWidth - 2, q.left + Math.min(q.width / 2, 24))), q.top + Math.min(q.height / 2, 14)); let fixed = false; for (let p = el; p && p !== document.documentElement; p = p.parentElement) { if (p === hd) { fixed = false; break; } if (/fixed|sticky/.test(getComputedStyle(p).position)) fixed = true; }
      return fixed ? { ok: false, why: 'heading under the sticky header' } : { ok: true }; }, i);
    tried++; if (r.ok) ok++; else if (bad.length < 2) bad.push(r.why); } catch {} }
  return { anchor_lands: tried ? ok === tried : null, anchor_why: bad };
}

// Every button does something when clicked.
async function buttonsWork(page) {
  const n = await ev(page, () => { window.__paB = [...document.querySelectorAll('button, [role=button]')].filter((b) => __vis(b) && !b.disabled && !(b.closest('form') && (b.type === 'submit' || !b.getAttribute('type')))).slice(0, 8);
    window.__paM = 0; new MutationObserver((l) => { window.__paM += l.length; }).observe(document.documentElement, { subtree: true, childList: true, attributes: true, characterData: true }); return window.__paB.length; });
  if (!n) return { buttons_work: null };
  let dead = 0, tried = 0; const ex = [], errs = [];
  for (let i = 0; i < n; i++) { try {
    const h = (await page.evaluateHandle((idx) => window.__paB[idx], i)).asElement(); if (!h || !(await h.isVisible())) continue;
    await h.scrollIntoViewIfNeeded({ timeout: 1200 }); await page.waitForTimeout(250);
    const before = await page.evaluate(() => [window.__paM, scrollY, location.href, document.activeElement === document.body]);
    await h.click({ timeout: 1200 }); await page.waitForTimeout(450);
    const url = page.url(); if (!url.startsWith(ORIGIN + '/') || url.split('#')[0] !== ORIGIN + '/') { tried++; await reload(page); return { buttons_work: dead === 0, dead_buttons: ex, note: 'navigated' }; }
    const after = await page.evaluate(() => [window.__paM, scrollY, location.href]);
    tried++; if (after[0] === before[0] && Math.abs(after[1] - before[1]) < 4 && after[2] === before[2]) { dead++; if (ex.length < 3) ex.push(await h.evaluate((e) => (e.innerText || e.getAttribute('aria-label') || 'button').trim().slice(0, 24))); }
    await page.keyboard.press('Escape'); await page.waitForTimeout(120); } catch (e) { errs.push(String(e && e.message || e).slice(0, 140)); } }
  return { buttons_work: tried ? dead === 0 : null, dead_buttons: ex, errs };
}

// A form tells the visitor what happened: a filled form shows a confirmation (or hands off to mail or a real endpoint),
// and an empty one is not accepted as if it had been sent.
async function forms(page, log) {
  const find = () => ev(page, () => { const FIELDS = 'input:not([type=hidden]):not([type=submit]):not([type=button]):not([type=checkbox]):not([type=radio]):not([type=range]), textarea';
    let f = [...document.querySelectorAll('form')].find((f) => [...f.querySelectorAll(FIELDS)].some(__vis));
    if (!f) { const first = [...document.querySelectorAll(FIELDS)].find(__vis); for (let p = first && first.parentElement; p && p !== document.body; p = p.parentElement) if (p.querySelector('button, [role=button], input[type=submit], input[type=button]')) { f = p; break; } }
    if (!f) return null; window.__paF = f; const a = f.getAttribute('action') || '';
    return { external: /^(mailto:|tel:|https?:\/\/)/i.test(a) && !a.startsWith(location.origin), search: f.getAttribute('role') === 'search' || !!f.querySelector('input[type=search]'), personal: !!f.querySelector('input[type=email], input[type=tel], input[type=text], textarea') }; });
  const f = await find(); if (!f) return { form_present: false, form_feedback: null, empty_form_rejected: null }; if (f.search) return { form_feedback: null, empty_form_rejected: null };
  if (f.external) return { form_present: true, form_feedback: true, empty_form_rejected: null, form_note: 'posts to an outside address' };
  const text = () => page.evaluate(() => document.body.innerText);
  const submit = async () => { const b = (await page.evaluateHandle(() => window.__paF.querySelector('button[type=submit], input[type=submit], button:not([type])') || window.__paF.querySelector('button')) ).asElement(); if (b) await b.click({ timeout: 1500 }); else await page.evaluate(() => window.__paF.requestSubmit && window.__paF.requestSubmit()); };
  const fresh = (before, after) => { const had = new Set(before.split('\n').map((l) => l.trim())); return after.split('\n').map((l) => l.trim()).filter((l) => l.length >= 4 && !had.has(l)).join(' '); };
  const out = { form_present: true }; const SUCCESS = /thank|sent\b|success|received|we'll|we will|got it|confirmed|booked|submitted|on its way|in touch|talk soon|see you/i, ERR = /required|please|enter|valid|missing|fill|must|can't be|cannot be|invalid|error/i;
  try { // empty submission
    const before = await text(); const d0 = log.dialogs; const valid = await page.evaluate(() => { const F = window.__paF; return F.tagName !== 'FORM' || F.noValidate || F.checkValidity(); }); await submit(); await page.waitForTimeout(900);
    const navigated = page.url().split('#')[0] !== ORIGIN + '/'; const added = navigated ? '' : fresh(before, await text());
    const flagged = navigated ? false : await page.evaluate(() => !!document.querySelector('[aria-invalid="true"]'));
    if (f.personal) out.empty_form_rejected = !valid ? true : navigated ? false : flagged || ERR.test(added) ? true : (SUCCESS.test(added) || log.dialogs > d0) ? false : null;
  } catch { out.empty_form_rejected = null; }
  try { // filled submission
    await reload(page); await find(); const d0 = log.dialogs;
    await ev(page, () => { const set = (el, v) => { const p = Object.getPrototypeOf(el); const d = Object.getOwnPropertyDescriptor(p, 'value'); d && d.set ? d.set.call(el, v) : (el.value = v); el.dispatchEvent(new Event('input', { bubbles: true })); el.dispatchEvent(new Event('change', { bubbles: true })); };
      for (const el of window.__paF.querySelectorAll('input, textarea, select')) { const t = (el.type || '').toLowerCase(); if (['hidden', 'submit', 'button', 'file', 'image', 'reset'].includes(t)) continue;
        if (el.tagName === 'SELECT') { const o = [...el.options].find((o) => o.value && !o.disabled); if (o) set(el, o.value); continue; }
        if (t === 'checkbox') { if (el.required && !el.checked) el.click(); continue; } if (t === 'radio') { if (!window.__paF.querySelector(`input[type=radio][name="${el.name}"]:checked`)) el.click(); continue; }
        if (!__vis(el) && !el.required) continue; // leaves honeypots empty
        const lab = (el.name + ' ' + el.id + ' ' + (el.placeholder || '')).toLowerCase();
        set(el, t === 'email' || /mail/.test(lab) ? 'sam.rivera@example.com' : t === 'tel' || /phone|tel/.test(lab) ? '5550100199' : t === 'number' || t === 'range' ? String(Math.max(+el.min || 1, 2)) : t === 'date' ? '2027-03-14' : t === 'time' ? '14:30' : t === 'datetime-local' ? '2027-03-14T14:30' : t === 'month' ? '2027-03' : t === 'url' ? 'https://example.com' : el.tagName === 'TEXTAREA' ? 'Hello, I would like to know more. Thank you.' : /zip|post/.test(lab) ? '14850' : 'Sam Rivera'); } });
    const before = await text(); await submit();
    let added = '', navigated = false; for (let k = 0; k < 10; k++) { await page.waitForTimeout(300); navigated = page.url().split('#')[0] !== ORIGIN + '/'; if (navigated || log.dialogs > d0) break; added = fresh(before, await text()); if (added.length >= 8 && !/^(sending|submitting|loading|please wait)/i.test(added)) break; }
    const reloaded = !navigated && await page.evaluate(() => !window.__paF || !window.__paF.isConnected).catch(() => true) && added.length < 8;
    out.form_feedback = navigated || reloaded ? false : (added.length >= 8 || log.dialogs > d0); out.form_note = navigated ? 'page navigated away' : log.dialogs > d0 ? 'alert box' : added.slice(0, 60);
  } catch (e) { out.form_feedback = null; out.form_note = String(e).slice(0, 80); }
  await reload(page); return out;
}

// Resilience on a phone: narrower screen, wider text spacing, longer wording, one long word.
const LONGER = (mode) => { const heads = [...document.querySelectorAll('h1, h2, h3, button, .btn, .button, [class*=btn], [class*=button], [class*=cta]')].filter(__vis);
  for (const el of heads) { const tw = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); const nodes = []; while (tw.nextNode()) if (tw.currentNode.nodeValue.trim().length > 2) nodes.push(tw.currentNode);
    for (const n of nodes) { const v = n.nodeValue; if (mode === 'longer') { const w = v.trim().split(/\s+/); n.nodeValue = v + ' ' + w.slice(0, Math.max(1, Math.ceil(w.length * 0.6))).join(' '); } else if (/^H[1-3]$/.test(el.tagName) && n === nodes[0]) { const w = v.split(/(\s+)/); let k = 0; for (let i = 0; i < w.length; i++) if (w[i].trim().length > w[k].trim().length) k = i; w[k] = 'Kirkcudbrightshire'; n.nodeValue = w.join(''); } } }
  return true; };

// ---------- fingerprint (run at a desktop viewport) ----------
function fingerprint() {
  const cls = (fam) => { const f = (fam.toLowerCase().split(',')[0] || '').replace(/["']/g, '').trim();
    if (/mono|courier|menlo|monaco|consolas|cascadia|typewriter/.test(f)) return 'mono';
    if (/comic|chalk|marker|rounded|bradley|papyrus|noteworthy|snell|cursive|fantasy|brush|baloo|fredoka/.test(f)) return 'playful';
    if (/impact|arial black|haettenschweiler|anton|compressed|condensed|bebas|oswald/.test(f)) return 'heavy';
    if (/georgia|times|palatino|garamond|baskerville|iowan|charter|cambria|didot|bodoni|hoefler|book antiqua|new york|ui-serif|^serif$|playfair|cormorant|constantia|rockwell|fraunces|lora|merriweather/.test(f)) return 'serif';
    return 'sans'; };
  const heads = [...document.querySelectorAll('h1')]; let h1 = heads[0];
  if (!h1) h1 = [...document.querySelectorAll('h2, [class*=title], [class*=headline]')].sort((a, b) => parseFloat(getComputedStyle(b).fontSize) - parseFloat(getComputedStyle(a).fontSize))[0];
  const f = { h1Class: 'none', h1_size: 0, h1_weight: 400, upper: 0 };
  if (h1) { const c = getComputedStyle(h1); const t = h1.textContent.trim(); f.h1Class = cls(c.fontFamily); f.h1_size = parseFloat(c.fontSize); f.h1_weight = +c.fontWeight || 400; f.upper = c.textTransform === 'uppercase' || (t.length > 3 && /[A-Z]/.test(t) && t === t.toUpperCase()) ? 1 : 0; }
  const para = [...document.querySelectorAll('p, li')].filter((e) => e.textContent.trim().length > 40); f.bodyClass = cls(getComputedStyle(para[Math.floor(para.length / 2)] || document.body).fontFamily);
  let shadows = 0, gradients = 0, rot = 0, thick = 0; const radii = [];
  for (const el of document.body.querySelectorAll('*')) {
    if (el.closest('svg')) continue; const c = getComputedStyle(el), r = el.getBoundingClientRect(); if (r.width < 4 || r.height < 4 || c.display === 'none') continue;
    if (c.boxShadow !== 'none') shadows++; if (/gradient/.test(c.backgroundImage)) gradients++;
    if (c.transform !== 'none') { const m = c.transform.match(/matrix\(([^)]+)\)/); if (m) { const [a, b] = m[1].split(',').map(Number); if (Math.abs(Math.atan2(b, a)) > 0.008) rot++; } }
    if (parseFloat(c.borderTopWidth) >= 3 || parseFloat(c.borderBottomWidth) >= 3 || parseFloat(c.borderLeftWidth) >= 3) thick++;
    const box = c.backgroundColor !== 'rgba(0, 0, 0, 0)' || parseFloat(c.borderTopWidth) > 0;
    if (box && r.width > 40 && r.height > 24 && r.width < innerWidth * 0.95) radii.push(Math.min(parseFloat(c.borderTopLeftRadius) || 0, r.height / 2));
  }
  radii.sort((a, b) => a - b);
  const words = document.body.innerText.trim().split(/\s+/).length, pageH = document.documentElement.scrollHeight;
  return { ...f, radius: radii.length ? radii[Math.floor(radii.length / 2)] : 0, shadows, gradients, rot, thick, words, words_per_screen: words / (pageH / innerHeight) };
}
async function pixels(page, png) {
  return page.evaluate(async (b64) => {
    const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode();
    const W = 320, H = Math.max(1, Math.round(img.height / img.width * W)); const cv = document.createElement('canvas'); cv.width = W; cv.height = H; const cx = cv.getContext('2d'); cx.drawImage(img, 0, 0, W, H);
    const d = cx.getImageData(0, 0, W, H).data; let cs = 0, ls = 0, n = 0, warm = 0, cool = 0; const hue = new Array(12).fill(0);
    for (let i = 0; i < d.length; i += 4) { const r = d[i] / 255, g = d[i + 1] / 255, b = d[i + 2] / 255, mx = Math.max(r, g, b), mn = Math.min(r, g, b), c = mx - mn; n++; cs += c; ls += (mx + mn) / 2;
      if (c > 0.25) { let h = mx === r ? ((g - b) / c) % 6 : mx === g ? (b - r) / c + 2 : (r - g) / c + 4; h = (h * 60 + 360) % 360; hue[Math.floor(h / 30)]++; if (h < 70 || h >= 320) warm++; else if (h >= 160 && h < 290) cool++; } }
    return { chroma: cs / n, light: ls / n, hues: hue.filter((v) => v / n > 0.01).length, warm: warm + cool ? warm / (warm + cool) : 0.5 };
  }, png.toString('base64'));
}

const CATEGORIES = {
  legibility: ['contrast_aa', 'no_tiny_text', 'no_clipped_text', 'line_length'],
  touch: ['no_h_overflow', 'viewport_meta', 'tap_24', 'input_16px', 'nav_reachable'],
  keyboard: ['focus_ring', 'focus_not_lost', 'no_div_buttons', 'inputs_labelled', 'controls_named', 'menu_state_exposed'],
  motion: ['reduced_motion', 'no_transition_all', 'no_layout_keyframes'],
  integrity: ['no_dead_links', 'heading_order', 'one_h1', 'lang', 'img_alt', 'title', 'main_landmark', 'no_external_requests', 'no_js_errors'],
  function: ['form_present', 'buttons_work', 'form_feedback', 'empty_form_rejected', 'anchor_lands', 'input_types', 'hover_state', 'press_state'],
  resilience: ['reflow_320', 'text_spacing', 'longer_text', 'long_word', 'visible_without_js'],
};
const SPACING = '* { line-height: 1.5 !important; letter-spacing: 0.12em !important; word-spacing: 0.16em !important; } p { margin-bottom: 2em !important; }'; // WCAG 1.4.12

// Third argument: an optional needs file. {"form": true} means the request asked for a form, so a page without one fails that check instead of skipping it.
const [dir, outFile] = [path.resolve(process.argv[2] || '.'), process.argv[3] || 'reward.json'];
let needs = {}; try { if (process.argv[4]) needs = JSON.parse(fs.readFileSync(process.argv[4], 'utf8')); } catch {}
const reward = { reward: 0, graded: 1, built: 0 };
const detail = { errors: [] };
const attempt = async (name, fn) => { try { return await fn(); } catch (e) { detail.errors.push(name + ': ' + String(e && e.message || e).slice(0, 160)); return null; } };
try {
  if (!fs.existsSync(path.join(dir, 'index.html'))) throw new Error('no index.html');
  const browser = await launch();
  try {
    const out = {}, info = {};
    // Desktop first: the fingerprint is taken from the untouched page, then the navigation and pointer checks run.
    const desk = await open(browser, dir, { width: 1280, height: 800 });
    const fp = await desk.page.evaluate(fingerprint);
    const px = await pixels(desk.page, await desk.page.screenshot({ fullPage: true }));
    const ln = await attempt('lines', () => linesAndNav(desk.page)) || { nav: [] };
    out.line_length = ln.cpl == null ? null : ln.cpl <= 95; info.chars_per_line = ln.cpl;
    Object.assign(info, await attempt('states', async () => { const r = await buttonStates(desk.page); out.hover_state = r.hover_state; out.press_state = r.press_state; return {}; }) || {});
    await reload(desk.page);
    await attempt('anchors', async () => { const r = await anchors(desk.page); out.anchor_lands = r.anchor_lands; info.anchor_why = r.anchor_why; });
    await reload(desk.page);
    await attempt('buttons', async () => { const r = await buttonsWork(desk.page); out.buttons_work = r.buttons_work; info.dead_buttons = r.dead_buttons; if (r.errs && r.errs.length) detail.errors.push('buttons: ' + r.errs[0]); });
    await reload(desk.page);
    await attempt('forms', async () => { const r = await forms(desk.page, desk.log); out.form_feedback = r.form_feedback; out.empty_form_rejected = r.empty_form_rejected; info.form_note = r.form_note; if (needs.form) out.form_present = !!r.form_present; });
    out.no_js_errors = desk.log.errors.length === 0; info.js_errors = desk.log.errors.slice(0, 3);
    await desk.ctx.close();

    // Phone: static checks, then keyboard and menu.
    const phone = await open(browser, dir, { width: 390, height: 844 });
    const base = await phone.page.evaluate(craftChecks); Object.assign(out, base.out); Object.assign(info, base.info);
    const extra = await attempt('static', () => ev(phone.page, staticExtra)); if (extra) { Object.assign(out, extra.out); Object.assign(info, extra.info); }
    out.no_external_requests = phone.log.external.length === 0; info.external_hosts = [...new Set(phone.log.external)].slice(0, 5);
    const movingNormal = await attempt('moving', () => ev(phone.page, () => __moving(600))) || 0;
    const scanNormal = await attempt('scan', () => ev(phone.page, motionScan)) || { n: 0 };
    const jsChars = await attempt('chars', async () => { await ev(phone.page, async () => { const h = document.documentElement.scrollHeight; for (let y = 0; y < h; y += innerHeight * 0.8) { scrollTo(0, y); await new Promise((r) => setTimeout(r, 120)); } await new Promise((r) => setTimeout(r, 400)); scrollTo(0, 0); }); return ev(phone.page, () => __visibleChars()); });
    await reload(phone.page);
    await attempt('tab', async () => { const r = await tabThrough(phone.page); out.focus_ring = r.focus_ring; out.focus_not_lost = r.focus_not_lost; info.focus_lost = r.lostEx; });
    await reload(phone.page);
    await attempt('nav', async () => { const r = await navReachable(phone.page, ln.nav || []); out.nav_reachable = r.nav_reachable; info.menu = r.menu; if (r.menu === 'toggle') out.menu_state_exposed = r.menu_state_exposed; });
    // Resilience, each from a fresh load.
    const stress = async (name, prep) => attempt(name, async () => { await reload(phone.page); const before = await ev(phone.page, () => ({ over: __overflow(), chars: __clipped().chars })); await prep(); await phone.page.waitForTimeout(250); const r = await ev(phone.page, () => ({ over: __overflow(), cl: __clipped() })); const sideways = r.over && !before.over; out[name] = !sideways && r.cl.chars <= before.chars; if (!out[name]) info[name] = sideways ? 'page scrolls sideways' : 'text cut off: ' + r.cl.ex.join(' | '); });
    await stress('text_spacing', () => phone.page.addStyleTag({ content: SPACING }));
    await stress('longer_text', () => ev(phone.page, LONGER, 'longer'));
    await stress('long_word', () => ev(phone.page, LONGER, 'word'));
    await phone.ctx.close();

    await attempt('reflow', async () => { const small = await open(browser, dir, { width: 320, height: 568 }); const r = await ev(small.page, () => ({ over: __overflow(), cl: __clipped() })); const sideways = r.over && out.no_h_overflow !== false; out.reflow_320 = !sideways && r.cl.chars <= (info.clipped_chars || 0); if (!out.reflow_320) info.reflow_320 = sideways ? 'page scrolls sideways' : 'text cut off: ' + r.cl.ex.join(' | '); await small.ctx.close(); }); // WCAG 1.4.10
    await attempt('nojs', async () => { const nojs = await open(browser, dir, { width: 390, height: 844 }, { js: false }); const n = await ev(nojs.page, () => __visibleChars()); await nojs.ctx.close(); info.visible_without_js = jsChars ? n / jsChars : null; out.visible_without_js = jsChars ? n / jsChars >= 0.9 : null; });
    // Reduced motion (WCAG 2.3.3; Emil Kowalski, animations: keep fades, drop movement): with the preference set, nothing keeps moving
    // and no movement animation or slow movement transition is left. Not applicable to a page with no movement at all.
    out.reduced_motion = null;
    await attempt('reduce', async () => { if (!movingNormal && !scanNormal.n) return; const red = await open(browser, dir, { width: 390, height: 844 }, { reduce: true, settle: 1200 }); const m = await ev(red.page, () => __moving(600)); const sc = await ev(red.page, motionScan); await red.ctx.close(); out.reduced_motion = m === 0 && sc.n === 0; info.motion = { moving: [movingNormal, m], css: [scanNormal.n, sc.n], left: sc.ex }; });

    detail.info = info; detail.checks = out;
    const cats = [];
    for (const [cat, keys] of Object.entries(CATEGORIES)) {
      const vals = keys.map((k) => out[k]).filter((v) => v !== null && v !== undefined);
      for (const k of keys) if (out[k] !== null && out[k] !== undefined) reward['c_' + k] = out[k] ? 1 : 0;
      if (vals.length) { const sc = vals.filter(Boolean).length / vals.length; reward['craft_' + cat] = sc; cats.push(sc); }
    }
    reward.reward = cats.length ? cats.reduce((a, b) => a + b, 0) / cats.length : 0;
    reward.built = 1;
    reward.checks_run = Object.values(out).filter((v) => v !== null && v !== undefined).length;
    reward.low_contrast_share = info.low_contrast_share; reward.tiny_text_share = info.tiny_text_share;
    if (info.hover_gated !== null && info.hover_gated !== undefined) reward.x_hover_gated = info.hover_gated;
    // Reported, not scored: rules the sources disagree on (WCAG 1.3.5 asks for autocomplete on personal fields; Kowalski's forms guide turns it off by default).
    if (out.input_autocomplete !== null && out.input_autocomplete !== undefined) reward.x_input_autocomplete = out.input_autocomplete ? 1 : 0;
    if (info.body_px) reward.x_body_px = info.body_px;
    if (info.chars_per_line) reward.x_chars_per_line = info.chars_per_line;
    detail.fingerprint = { ...fp, ...px };
    Object.assign(reward, { fp_chroma: px.chroma, fp_light: px.light, fp_hues: px.hues, fp_warm: px.warm, fp_h1_size: fp.h1_size, fp_h1_weight: fp.h1_weight, fp_upper: fp.upper, fp_radius: fp.radius, fp_rot: Math.min(fp.rot, 20), fp_thick: Math.min(fp.thick, 20), fp_shadows: Math.min(fp.shadows, 30), fp_gradients: Math.min(fp.gradients, 30), fp_density: fp.words_per_screen, fp_serif: +(fp.h1Class === 'serif'), fp_heavy: +(fp.h1Class === 'heavy'), fp_playful: +(fp.h1Class === 'playful'), fp_mono: +(fp.h1Class === 'mono' || fp.bodyClass === 'mono') });
  } finally { await browser.close(); }
} catch (e) { reward.error = 1; detail.errors.push(String(e && e.stack || e).slice(0, 600)); }
for (const k of Object.keys(reward)) if (typeof reward[k] === 'number') reward[k] = Math.round(reward[k] * 10000) / 10000;
fs.mkdirSync(path.dirname(path.resolve(outFile)), { recursive: true });
fs.writeFileSync(outFile, JSON.stringify(reward));
fs.writeFileSync(outFile.replace(/\.json$/, '') + '.detail.json', JSON.stringify(detail, null, 1));
console.log(JSON.stringify(reward));
if (detail.checks) console.log('failed:', Object.entries(detail.checks).filter(([, v]) => v === false).map(([k]) => k).join(', ') || 'none');
if (detail.info) { console.log('low contrast:', (detail.info.low_contrast_examples || []).join(' | ') || 'none'); console.log('tiny text:', (detail.info.tiny_examples || []).join(' | ') || 'none'); }
if (detail.errors.length) console.log('errors:', detail.errors.join(' || '));
