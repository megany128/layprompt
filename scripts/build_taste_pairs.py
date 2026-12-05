#!/usr/bin/env python3
"""Build the blind taste-pick page (human labels, a side study; never part of the score).
Each pair is the same model and the same business: one page built from the plain ask and one from the designer-written
brief, sides shuffled. A person picks the page that looks better designed without knowing which is which;
scripts/score_taste.py then reports how often the designer-brief page was picked.
Usage: build_taste_pairs.py <grades tag> [n pairs=16] [seed=11]
Writes validation/taste/ (the page) and validation/taste-key.json (the answer key; keep it away from the person picking)."""
import json, pathlib, random, shutil, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
tag = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 16; rnd = random.Random(int(sys.argv[3]) if len(sys.argv) > 3 else 11)
G = ROOT / "runs/grades" / tag
def ok(arm, m, t):
    f = G / arm / m / t / "reward.json"
    if not f.exists() or not (f.parent / "index.html").exists(): return False
    r = json.loads(f.read_text()); return bool(r.get("built")) and not r.get("thin_page")
models = sorted(d.name for d in (G / "designer").iterdir() if d.is_dir() and (G / "plain" / d.name).is_dir())
biz = {b["id"]: b for b in json.loads((ROOT / "briefs/businesses.json").read_text())}
tasks = sorted(biz); rnd.shuffle(tasks); order = models[:]; rnd.shuffle(order)
picked, used = [], set()
for k in range(N * 6):                       # every model in turn, a different business each time
    if len(picked) >= N: break
    m = order[k % len(order)]
    for t in tasks:
        if t in used or not (ok("plain", m, t) and ok("designer", m, t)): continue
        picked.append((m, t)); used.add(t); break
site = ROOT / "validation/taste"; shutil.rmtree(site, ignore_errors=True); (site / "p").mkdir(parents=True)
rnd.shuffle(picked); key, pairs = [], []
for n, (m, t) in enumerate(picked, 1):
    left, right = ("plain", "designer") if rnd.random() < 0.5 else ("designer", "plain")
    for side, arm in (("a", left), ("b", right)): shutil.copy(G / arm / m / t / "index.html", site / "p" / f"{n:02d}{side}.html")
    key.append({"pair": n, "model": m, "task": t, "left": left, "right": right})
    pairs.append({"n": n, "ask": biz[t]["plain"] + " " + biz[t].get("need", "")})
(ROOT / "validation/taste-key.json").write_text(json.dumps(key, indent=1))
page = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Plain Ask taste picks</title>
<style>
:root { --bg:#f4f5f3; --panel:#fff; --ink:#18201f; --soft:#55615f; --line:#d5dbd8; --accent:#0d6b62; --on:#fff; }
@media (prefers-color-scheme: dark) { :root { color-scheme:dark; --bg:#121716; --panel:#1b2221; --ink:#e8eeec; --soft:#a3b0ad; --line:#2f3a38; --accent:#6fd0c2; --on:#0c1413; } }
* { box-sizing:border-box; } body { margin:0; background:var(--bg); color:var(--ink); font:16px/1.5 system-ui, -apple-system, "Segoe UI", sans-serif; }
main { max-width:1240px; margin:0 auto; padding:20px 16px 48px; }
h1 { font-size:24px; margin:0 0 6px; } p { margin:0 0 10px; max-width:76ch; } .soft { color:var(--soft); font-size:14px; }
.ask { background:var(--panel); border:1px solid var(--line); border-radius:8px; padding:12px 14px; margin:14px 0; max-width:none; }
.frames { display:grid; grid-template-columns:repeat(2, minmax(0, 1fr)); gap:20px; }
@media (max-width:760px) { .frames { grid-template-columns:minmax(0, 1fr); } }
.frame { display:flex; flex-direction:column; gap:8px; align-items:center; min-width:0; }
.shot { width:100%; overflow:hidden; border:1px solid var(--line); border-radius:12px; background:#fff; position:relative; }
.shot iframe { width:1200px; height:1500px; border:0; transform-origin:0 0; display:block; background:#fff; }
a { color:var(--accent); }
button { font:inherit; font-weight:600; min-height:44px; padding:10px 18px; border-radius:8px; border:1px solid var(--accent); background:var(--accent); color:var(--on); cursor:pointer; transition:transform 0.1s ease; }
button:active { transform:scale(0.97); }
button.ghost { background:transparent; color:var(--accent); } button:focus-visible, textarea:focus-visible, a:focus-visible { outline:3px solid var(--ink); outline-offset:2px; }
.row { display:flex; gap:10px; justify-content:center; margin-top:14px; flex-wrap:wrap; }
textarea { width:100%; height:120px; font:13px ui-monospace, Menlo, monospace; padding:10px; border-radius:8px; border:1px solid var(--line); background:var(--panel); color:var(--ink); }
@media (prefers-reduced-motion: reduce) { button { transition:none; } }
</style></head><body><main>
<h1>Which page looks better designed?</h1>
<p>Each pair shows two pages for the same business, at desktop width. Scroll each one for a few seconds. Pick the one that <strong>looks better designed</strong> to you: type, colour, layout, and whether it suits the business. Ignore whether buttons and forms work; that is measured elsewhere.</p>
<p class="soft" id="count"></p>
<div id="stage"><div class="ask"><span class="soft">The business</span><br><span id="ask"></span></div>
<div class="frames"><div class="frame"><div class="shot"><iframe id="fa" title="Left page" sandbox="allow-scripts"></iframe></div><a id="la" target="_blank" rel="noopener" class="soft">Open left page full size</a><button id="ba">Left looks better</button></div>
<div class="frame"><div class="shot"><iframe id="fb" title="Right page" sandbox="allow-scripts"></iframe></div><a id="lb" target="_blank" rel="noopener" class="soft">Open right page full size</a><button id="bb">Right looks better</button></div></div>
<div class="row"><button class="ghost" id="tie">Cannot tell</button><button class="ghost" id="back">Back one pair</button></div></div>
<div id="done" hidden><p><strong>Done. Thank you.</strong> Copy the text below and paste it into the chat.</p><textarea id="out" readonly aria-label="Your picks"></textarea><div class="row"><button id="copy">Copy picks</button></div><p class="soft" id="copied" role="status"></p></div>
</main><script>
const PAIRS = __PAIRS__; let i = 0; let picks = {};
try { const s = JSON.parse(localStorage.getItem('pa-taste') || '{}'); if (s && typeof s === 'object') picks = s; } catch (e) {}
const $ = (id) => document.getElementById(id);
function fit() { for (const f of [$('fa'), $('fb')]) { const w = f.parentElement.clientWidth, s = w / 1200; f.style.transform = 'scale(' + s + ')'; f.parentElement.style.height = Math.min(1500 * s, Math.max(360, innerHeight - 260)) + 'px'; f.style.height = (parseFloat(f.parentElement.style.height) / s) + 'px'; } }
function show() { while (i < PAIRS.length && picks[PAIRS[i].n]) i++;
  if (i >= PAIRS.length) { $('stage').hidden = true; $('done').hidden = false; $('out').value = 'PLAIN-ASK-TASTE ' + JSON.stringify(picks); $('count').textContent = PAIRS.length + ' of ' + PAIRS.length + ' pairs done'; return; }
  $('stage').hidden = false; $('done').hidden = true; const p = PAIRS[i]; const id = String(p.n).padStart(2, '0'); $('ask').textContent = p.ask;
  $('fa').src = $('la').href = 'p/' + id + 'a.html'; $('fb').src = $('lb').href = 'p/' + id + 'b.html'; $('count').textContent = 'Pair ' + (i + 1) + ' of ' + PAIRS.length; fit(); scrollTo(0, 0); }
function pick(v) { picks[PAIRS[i].n] = v; try { localStorage.setItem('pa-taste', JSON.stringify(picks)); } catch (e) {} i++; show(); }
$('ba').onclick = () => pick('left'); $('bb').onclick = () => pick('right'); $('tie').onclick = () => pick('tie');
$('back').onclick = () => { if (i > 0) { i--; delete picks[PAIRS[i].n]; show(); } };
$('copy').onclick = async () => { try { await navigator.clipboard.writeText($('out').value); $('copied').textContent = 'Copied.'; } catch (e) { $('out').select(); $('copied').textContent = 'Select the text and copy it by hand.'; } };
addEventListener('resize', fit); show();
</script></body></html>""".replace("__PAIRS__", json.dumps(pairs))
(site / "index.html").write_text(page)
from collections import Counter
print(len(picked), "pairs;", dict(Counter(m for m, _ in picked)), "; left is designer in", sum(1 for k in key if k["left"] == "designer"))
