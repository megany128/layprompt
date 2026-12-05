#!/usr/bin/env python3
"""Publish the graded runs into the repository.   Usage: build_explorer.py <grades tag>
Reads runs/grades/<tag>/<arm>/<model>/<task>/{index.html,reward.json,reward.detail.json} and writes
  results/<arm>/<model>/{score.json,rewards.jsonl}   the numbers, one folder per run
  results/summary.json                               every model and arm in one file
  docs/index.html, docs/data.js, docs/p/...          the explorer: every score opens the page and the reasons behind it
The explorer is static; open docs/index.html in a browser."""
import json, pathlib, shutil, sys, html
ROOT = pathlib.Path(__file__).resolve().parent.parent
tag = sys.argv[1]; G = ROOT / "runs/grades" / tag
NAMES = json.loads((ROOT / "report/content.json").read_text()).get("model_names", {})
checks = json.loads((ROOT / "grader/checks.json").read_text())
biz = json.loads((ROOT / "briefs/businesses.json").read_text())
WHY = {"contrast_aa": "low_contrast_examples", "no_tiny_text": "tiny_examples", "no_dead_links": "dead_links", "anchor_lands": "anchor_why", "form_feedback": "form_note",
       "reflow_320": "reflow_320", "text_spacing": "text_spacing", "longer_text": "longer_text", "long_word": "long_word", "focus_not_lost": "focus_lost", "focus_ring": "no_focus_ring",
       "buttons_work": "dead_buttons", "tap_24": "small_targets", "no_js_errors": "js_errors", "no_external_requests": "external_hosts", "no_div_buttons": "fake_buttons", "no_clipped_text": "clipped"}
def why(check, info):
    v = info.get(WHY.get(check, ""), None)
    if check == "visible_without_js" and isinstance(info.get("visible_without_js"), (int, float)): return f"{info['visible_without_js'] * 100:.0f}% of the text is visible with JavaScript off"
    if check == "nav_reachable": return "the navigation links are hidden on a phone and no menu button opens them" if info.get("menu") == "none" else "the menu button does not reveal the links"
    if check == "contrast_aa" and info.get("low_contrast_share") is not None: return f"{info['low_contrast_share'] * 100:.0f}% of the text is below AA contrast, e.g. " + "; ".join(v or [])[:160]
    if check == "no_tiny_text" and info.get("tiny_text_share") is not None: return f"{info['tiny_text_share'] * 100:.0f}% of the text is under 11px, e.g. " + "; ".join(v or [])[:120]
    if isinstance(v, list): return "; ".join(str(x) for x in v)[:200]
    return str(v)[:200] if v else ""
docs = ROOT / "docs"; res = ROOT / "results"
shutil.rmtree(docs / "p", ignore_errors=True); (docs / "p").mkdir(parents=True); res.mkdir(exist_ok=True)
for d in res.iterdir():
    if d.is_dir(): shutil.rmtree(d)   # per-run folders are rebuilt; files such as parity.json are kept
pages, runs = {}, {}
for sc in sorted(G.glob("*/*/score.json")):
    arm, model = sc.parts[-3], sc.parts[-2]; key = f"{arm}/{model}"
    out = res / arm / model; out.mkdir(parents=True); shutil.copy(sc, out / "score.json"); shutil.copy(sc.parent / "rewards.jsonl", out / "rewards.jsonl")
    if arm not in ("plain", "savvy"): continue   # the explorer shows the benchmark and its paired arm; control runs are in results/ only
    s = json.loads(sc.read_text()); runs[key] = {k: round(v, 4) for k, v in s.items() if isinstance(v, (int, float)) and not k.startswith("x_") and k != "pale_share"}
    for f in sorted(sc.parent.glob("*/reward.json")):
        task = f.parts[-2]; r = json.loads(f.read_text()); dt = f.parent / "reward.detail.json"; d = json.loads(dt.read_text()) if dt.exists() else {"info": {}}
        (docs / "p" / arm / model).mkdir(parents=True, exist_ok=True); shutil.copy(f.parent / "index.html", docs / "p" / arm / model / f"{task}.html")
        fails = [[k[2:], why(k[2:], d.get("info", {}))] for k, v in r.items() if k.startswith("c_") and v < 1]
        pages[f"{key}/{task}"] = {"s": round(r.get("reward", 0), 3), "n": r.get("checks_run", 0), "f": fails, "thin": r.get("thin_page", 0), "built": r.get("built", 0),
                                  "c": [round(r.get("craft_" + c, -1), 2) for c in ("legibility", "touch", "keyboard", "integrity", "function", "resilience")]}
import random
rnd = random.Random(7); gaps = {}
for m in sorted({k.split("/")[1] for k in runs}):
    both = [t["id"] for t in [{"id": b["id"]} for b in biz] if f"plain/{m}/{t['id']}" in pages and f"savvy/{m}/{t['id']}" in pages]
    if len(both) < 4: continue
    d = [pages[f"savvy/{m}/{t}"]["s"] - pages[f"plain/{m}/{t}"]["s"] for t in both]; bs = sorted(sum(rnd.choices(d, k=len(d))) / len(d) for _ in range(10000))
    gaps[m] = {"plain": round(sum(pages[f"plain/{m}/{t}"]["s"] for t in both) / len(both), 4), "savvy": round(sum(pages[f"savvy/{m}/{t}"]["s"] for t in both) / len(both), 4), "gap": round(sum(d) / len(d), 4), "lo": round(bs[250], 4), "hi": round(bs[9750], 4), "n": len(both)}
(res / "gaps.json").write_text(json.dumps(gaps, indent=1))
(res / "summary.json").write_text(json.dumps(runs, indent=1))
import os
example = os.environ.get("PLAIN_ASK_EXAMPLE", "kimi-k3/08b-wrestling-promotion")   # the pair the explorer opens on; any other can be picked there
data = {"tag": tag, "example": example, "names": NAMES, "runs": runs, "pages": pages, "gaps": gaps, "checks": {c["id"]: [c["category"], c["what"], c["basis"]] for c in checks},
        "tasks": [{"id": b["id"], "name": b["name"], "plain": b["plain"] + " " + b["need"]} for b in biz]}
(docs / "data.js").write_text("window.PA = " + json.dumps(data) + ";\n")
(docs / "index.html").write_text((ROOT / "scripts/explorer.html").read_text())
print(len(runs), "runs,", len(pages), "pages ->", docs)
