#!/usr/bin/env python3
"""Build the blind-pick page: pairs of pages for the same request from two different models, sides shuffled.
A person picks the better-built page in each pair without seeing scores; scripts/score_picks.py then reports
how often the code score agrees.   Usage: build_pairs.py <grades tag> [n pairs=16] [seed=7]
Reads runs/grades/<tag>/plain/<model>/<task>/{index.html,reward.json}. Writes validation/site/ (publishable) and
validation/key.json (the answer key; keep it away from the person picking)."""
import json, pathlib, random, shutil, sys, html
ROOT = pathlib.Path(__file__).resolve().parent.parent
tag = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 16; rnd = random.Random(int(sys.argv[3]) if len(sys.argv) > 3 else 7)
G = ROOT / "runs/grades" / tag / "plain"
by_task = {}
for f in G.glob("*/*/reward.json"):
    r = json.loads(f.read_text())
    if r.get("built") and not r.get("thin_page"): by_task.setdefault(f.parts[-2], []).append((f.parts[-3], r["reward"]))
# Spread the pairs over score gaps: a third large (>= 0.2), a third medium (0.1 to 0.2), a third small (0.03 to 0.1).
cands = []
for task, ms in by_task.items():
    for i in range(len(ms)):
        for j in range(i + 1, len(ms)):
            gap = abs(ms[i][1] - ms[j][1])
            if gap >= 0.03: cands.append((task, ms[i], ms[j], gap))
rnd.shuffle(cands)
bands = [[c for c in cands if c[3] >= 0.2], [c for c in cands if 0.1 <= c[3] < 0.2], [c for c in cands if c[3] < 0.1]]
picked, used_tasks, model_count = [], set(), {}
for k in range(N * 4):
    band = bands[k % 3]
    for c in band:
        if c[0] in used_tasks or c in picked: continue
        if max(model_count.get(c[1][0], 0), model_count.get(c[2][0], 0)) >= max(3, N * 2 // max(1, len({m for ms in by_task.values() for m, _ in ms})) + 1): continue
        picked.append(c); used_tasks.add(c[0]); model_count[c[1][0]] = model_count.get(c[1][0], 0) + 1; model_count[c[2][0]] = model_count.get(c[2][0], 0) + 1; break
    if len(picked) >= N: break
    if k > N * 2: used_tasks.clear()   # allow a task twice if needed
site = ROOT / "validation/site"; shutil.rmtree(site, ignore_errors=True); (site / "p").mkdir(parents=True)
biz = {b["id"]: b for b in json.loads((ROOT / "briefs/businesses.json").read_text())}
key, pairs = [], []
for n, (task, a, b, gap) in enumerate(picked, 1):
    left, right = (a, b) if rnd.random() < 0.5 else (b, a)
    for side, (model, _) in (("a", left), ("b", right)): shutil.copy(G / model / task / "index.html", site / "p" / f"{n:02d}{side}.html")
    key.append({"pair": n, "task": task, "left": {"model": left[0], "score": left[1]}, "right": {"model": right[0], "score": right[1]}, "gap": round(gap, 4)})
    pairs.append({"n": n, "ask": biz[task]["plain"] + " " + biz[task].get("need", "")})
(ROOT / "validation/key.json").write_text(json.dumps(key, indent=1))
page = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Plain Ask blind picks</title>
<style>
:root { --bg:#f4f5f3; --panel:#fff; --ink:#18201f; --soft:#55615f; --line:#d5dbd8; --accent:#0d6b62; --on:#fff; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { color-scheme:dark; --bg:#121716; --panel:#1b2221; --ink:#e8eeec; --soft:#a3b0ad; --line:#2f3a38; --accent:#6fd0c2; --on:#0c1413; } }
:root[data-theme="dark"] { color-scheme:dark; --bg:#121716; --panel:#1b2221; --ink:#e8eeec; --soft:#a3b0ad; --line:#2f3a38; --accent:#6fd0c2; --on:#0c1413; }
* { box-sizing:border-box; } body { margin:0; background:var(--bg); color:var(--ink); font:16px/1.5 system-ui, -apple-system, "Segoe UI", sans-serif; }
main { max-width:960px; margin:0 auto; padding:20px 16px 48px; }
h1 { font-size:24px; margin:0 0 6px; } p { margin:0 0 10px; max-width:70ch; } .soft { color:var(--soft); font-size:14px; }
.ask { background:var(--panel); border:1px solid var(--line); border-radius:8px; padding:12px 14px; margin:14px 0; }
.frames { display:flex; gap:20px; flex-wrap:wrap; justify-content:center; }
.frame { display:flex; flex-direction:column; gap:8px; align-items:center; }
iframe { width:390px; max-width:92vw; height:640px; border:1px solid var(--line); border-radius:12px; background:#fff; }
button { font:inherit; font-weight:600; min-height:44px; padding:10px 18px; border-radius:8px; border:1px solid var(--accent); background:var(--accent); color:var(--on); cursor:pointer; }
button.ghost { background:transparent; color:var(--accent); } button:focus-visible, textarea:focus-visible { outline:3px solid var(--ink); outline-offset:2px; }
.row { display:flex; gap:10px; justify-content:center; margin-top:14px; flex-wrap:wrap; }
textarea { width:100%; height:120px; font:13px ui-monospace, Menlo, monospace; padding:10px; border-radius:8px; border:1px solid var(--line); background:var(--panel); color:var(--ink); }
</style></head><body><main>
<h1>Which page is better built?</h1>
<p>Each pair shows two pages made from the same request. Use both for about 20 seconds as if on a phone: scroll, open the menu, tap the buttons, try the form. Pick the one that is <strong>better built</strong> (readable, nothing broken or cut off, everything works), not the one whose style you prefer.</p>
<p class="soft" id="count"></p>
<div id="stage"><div class="ask"><span class="soft">The request</span><br><span id="ask"></span></div>
<div class="frames"><div class="frame"><iframe id="fa" title="Left page" sandbox="allow-scripts allow-forms"></iframe><button id="ba">Left is better built</button></div><div class="frame"><iframe id="fb" title="Right page" sandbox="allow-scripts allow-forms"></iframe><button id="bb">Right is better built</button></div></div>
<div class="row"><button class="ghost" id="tie">Cannot tell</button><button class="ghost" id="back">Back one pair</button></div></div>
<div id="done" hidden><p><strong>Done. Thank you.</strong> Copy the text below and paste it into the chat.</p><textarea id="out" readonly aria-label="Your picks"></textarea><div class="row"><button id="copy">Copy picks</button></div><p class="soft" id="copied" role="status"></p></div>
</main><script>
const PAIRS = __PAIRS__; let i = 0; let picks = {};
try { const s = JSON.parse(localStorage.getItem('pa-picks') || '{}'); if (s && typeof s === 'object') picks = s; } catch (e) {}
const $ = (id) => document.getElementById(id);
function show() { while (i < PAIRS.length && picks[PAIRS[i].n]) i++;
  if (i >= PAIRS.length) { $('stage').hidden = true; $('done').hidden = false; $('out').value = 'PLAIN-ASK-PICKS ' + JSON.stringify(picks); $('count').textContent = PAIRS.length + ' of ' + PAIRS.length + ' pairs done'; return; }
  $('stage').hidden = false; $('done').hidden = true; const p = PAIRS[i]; const id = String(p.n).padStart(2, '0'); $('ask').textContent = p.ask; $('fa').src = 'p/' + id + 'a.html'; $('fb').src = 'p/' + id + 'b.html'; $('count').textContent = 'Pair ' + (i + 1) + ' of ' + PAIRS.length; scrollTo(0, 0); }
function pick(v) { picks[PAIRS[i].n] = v; try { localStorage.setItem('pa-picks', JSON.stringify(picks)); } catch (e) {} i++; show(); }
$('ba').onclick = () => pick('left'); $('bb').onclick = () => pick('right'); $('tie').onclick = () => pick('tie');
$('back').onclick = () => { if (i > 0) { i--; delete picks[PAIRS[i].n]; show(); } };
$('copy').onclick = async () => { try { await navigator.clipboard.writeText($('out').value); $('copied').textContent = 'Copied.'; } catch (e) { $('out').select(); $('copied').textContent = 'Select the text and copy it by hand.'; } };
show();
</script></body></html>""".replace("__PAIRS__", json.dumps(pairs))
(site / "index.html").write_text(page)
print(len(picked), "pairs;", "models:", model_count)
