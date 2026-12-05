#!/usr/bin/env python3
"""Write the results tables from the graded runs.   Usage: build_results.py <grades tag>
Reads runs/grades/<tag>/<arm>/<model>/<task>/reward.json. Writes results/tables.md and puts the same text between the
RESULTS markers in README.md. Intervals are 95% bootstrap intervals over the 24 businesses (10,000 resamples, fixed seed)."""
import json, pathlib, random, sys, statistics as st
ROOT = pathlib.Path(__file__).resolve().parent.parent
tag = sys.argv[1]; G = ROOT / "runs/grades" / tag
NAMES = json.loads((ROOT / "report/content.json").read_text()).get("model_names", {})
LOCAL = {"sonnet", "haiku", "opus", "fable"}
R = {}
for f in G.glob("*/*/*/reward.json"):
    try: R.setdefault((f.parts[-4], f.parts[-3]), {})[f.parts[-2]] = json.loads(f.read_text())
    except Exception: pass
S = {k: json.loads((G / k[0] / k[1] / "score.json").read_text()) for k in R if (G / k[0] / k[1] / "score.json").exists()}
rnd = random.Random(7)
def ci(xs, B=10000):
    if len(xs) < 2: return (float("nan"), float("nan"))
    ms = sorted(sum(rnd.choices(xs, k=len(xs))) / len(xs) for _ in range(B)); return ms[int(0.025 * B)], ms[int(0.975 * B)]
models = sorted({m for a, m in R if a == "plain"}, key=lambda m: -S[("plain", m)]["reward"])
name = lambda m: NAMES.get(m, m)
CATS = [("craft_legibility", "Legible"), ("craft_touch", "Touch"), ("craft_keyboard", "Keyboard"), ("craft_integrity", "Integrity"), ("craft_function", "Function"), ("craft_resilience", "Resilience")]
out = "### Plain ask: the benchmark\n\nCraft is the mean score over 24 pages (1.00 = the page fails nothing). The interval is a 95% bootstrap interval over businesses. Defects is the mean number of checks a page fails.\n\n"
out += "| Model | Craft | 95% interval | Defects per page | Clean pages | " + " | ".join(l for _, l in CATS) + " |\n|" + " --- |" * (5 + len(CATS)) + "\n"
for m in models:
    p = R[("plain", m)]; s = S[("plain", m)]; lo, hi = ci([r.get("reward", 0) for r in p.values()])
    clean = sum(1 for r in p.values() if r.get("built") and all(v == 1 for k, v in r.items() if k.startswith("c_")))
    out += f"| {name(m)}{'' if m not in LOCAL else ' †'} | **{s['reward']:.2f}** | {lo:.2f} to {hi:.2f} | {s.get('defects', float('nan')):.1f} | {clean} of {len(p)} | " + " | ".join(f"{s.get(k, float('nan')):.2f}" for k, _ in CATS) + " |\n"
out += "\n† Run with the Claude Code command line on a laptop (no API key for Valkyrie); same tasks, same grader. All other models ran on Valkyrie with Modal.\n"
if any(a == "savvy" for a, _ in R):
    out += "\n### What knowing to ask buys: plain against savvy\n\nThe savvy ask adds one sentence asking for accessibility, phones and tested edge cases. The gap is paired by business; an interval that excludes zero is marked.\n\n"
    out += "| Model | Plain | Savvy | Gap | 95% interval | Defects per page, plain to savvy |\n| --- | --- | --- | --- | --- | --- |\n"
    for m in models:
        if ("savvy", m) not in R: continue
        p, s = R[("plain", m)], R[("savvy", m)]; both = sorted(set(p) & set(s)); d = [s[t].get("reward", 0) - p[t].get("reward", 0) for t in both]
        if not d: continue
        lo, hi = ci(d); g = sum(d) / len(d); mark = " *" if lo > 0 or hi < 0 else ""
        out += f"| {name(m)} | {sum(p[t].get('reward', 0) for t in both) / len(both):.2f} | {sum(s[t].get('reward', 0) for t in both) / len(both):.2f} | {g:+.2f}{mark} | {lo:+.2f} to {hi:+.2f} | {S[('plain', m)].get('defects', float('nan')):.1f} to {S[('savvy', m)].get('defects', float('nan')):.1f} |\n"
if any(a == "designer" for a, _ in R):
    out += "\n### What taste words buy: plain against a designer brief\n\nRange is how different a model's pages for unrelated businesses are from one another (0 = one template, 1 = as varied as designer-briefed pages). Pale pages are light, low-colour pages.\n\n"
    out += "| Model | Craft, plain | Craft, designer | Range, plain | Range, designer | Pale pages, plain | Pale pages, designer |\n| --- | --- | --- | --- | --- | --- | --- |\n"
    for m in models:
        if ("designer", m) not in S: continue
        a, b = S[("plain", m)], S[("designer", m)]
        out += f"| {name(m)} | {a['reward']:.2f} | {b['reward']:.2f} | {a.get('range', float('nan')):.2f} | {b.get('range', float('nan')):.2f} | {a.get('pale_share', 0) * 100:.0f}% | {b.get('pale_share', 0) * 100:.0f}% |\n"
(ROOT / "results").mkdir(exist_ok=True); (ROOT / "results/tables.md").write_text(out)
rd = ROOT / "README.md"; s = rd.read_text(); a, b = "<!-- RESULTS:START -->", "<!-- RESULTS:END -->"
if a in s and b in s:
    extra = (ROOT / "results/findings.md").read_text() if (ROOT / "results/findings.md").exists() else ""
    rd.write_text(s[:s.index(a) + len(a)] + "\n## Results\n\n" + extra + out + "\nEvery number opens to its page and its reasons in the explorer: `docs/index.html`.\n\n" + s[s.index(b):])
print(out)
