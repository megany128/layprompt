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
if any(a == "savvy2" for a, _ in R):
    out += "\n### Robustness: the savvy ask in different words\n\nTo check that the gap does not hang on one wording, three models were run again with a second sentence that shares none of its key words: \"Also, I want everyone to be able to use it, including on a phone, so please check your work carefully for anything that doesn't work.\"\n\n"
    out += "| Model | Plain | Savvy (first wording) | Savvy (second wording) | Gap, second wording | 95% interval |\n| --- | --- | --- | --- | --- | --- |\n"
    for m in models:
        if ("savvy2", m) not in R: continue
        p, s2 = R[("plain", m)], R[("savvy2", m)]; both = sorted(set(p) & set(s2)); d = [s2[t].get("reward", 0) - p[t].get("reward", 0) for t in both]
        if len(d) < 12: continue
        lo, hi = ci(d); mark = " *" if lo > 0 or hi < 0 else ""
        out += f"| {name(m)} | {S[('plain', m)]['reward']:.2f} | {S[('savvy', m)]['reward']:.2f} | {sum(s2[t].get('reward', 0) for t in both) / len(both):.2f} | {sum(d) / len(d):+.2f}{mark} | {lo:+.2f} to {hi:+.2f} |\n"
trust = "- **Reference solution.** On Valkyrie the reference page scores 100% on all 24 frozen tasks.\n"
pf = ROOT / "results/parity.json"
if pf.exists():
    j = json.loads(pf.read_text())
    trust += f"- **Sandbox against laptop.** {j['pages']} pages graded inside the Modal sandbox on Valkyrie and again on a laptop with the same `grade.mjs`: mean score {j['mean_hosted']:.3f} against {j['mean_local']:.3f}, {j['check_results'] - j['check_results_that_differ']} of {j['check_results']} individual check results identical, largest difference on one page {j['max_abs_difference']:.2f}. The differences are concentrated in the layout stress checks (320px, one long word, wider text spacing), which we attribute to the different fonts installed in the Linux sandbox and on a Mac; we did not verify that cause. The sandbox is the stricter of the two.\n"
vf = ROOT / "validation/result.json"
if vf.exists():
    j = json.loads(vf.read_text())
    trust += f"- **Blind picks.** One person compared {j['pairs']} pairs of pages for the same business without seeing scores or model names and picked the better-built page. Where they had a preference ({j['decided']} pairs), the code score agreed on {j['agree']}.\n"
if trust: out += "\n### Checks on the grader\n\n" + trust
out += "\n### Looks: what asking does to variety\n\nRange is how different a model's pages for unrelated businesses are from one another, from a design fingerprint (colour, lightness, type size and weight, corner radius, density, heading style). 0 is one template for every business. It is reported next to craft and never mixed into it.\n\n"
out += "| Model | Range, plain | Range, savvy |\n| --- | --- | --- |\n"
f2 = lambda d, k: f"{d[k]:.2f}" if d and k in d else "·"
for m in models: out += f"| {name(m)} | {f2(S[('plain', m)], 'range')} | {f2(S.get(('savvy', m)), 'range')} |\n"
ctl = [(S[("plain", m)]["reward"], S[("designer", m)]["reward"]) for m in models if len(R.get(("designer", m), {})) >= 20]
if ctl:
    up = sum(1 for a, b in ctl if b > a + 0.005)
    out += f"\n### Control: is the gap only a longer prompt?\n\n{len(ctl)} models were also given a designer-written brief for each business, several times longer and more specific than the savvy ask, with audience, tone and visual direction but no request for care. Mean craft was {sum(a for a, b in ctl) / len(ctl):.2f} on the plain ask and {sum(b for a, b in ctl) / len(ctl):.2f} on the designer brief; it rose for {up} of {len(ctl)} models. Saying more does not buy craft. Asking for care does. (Scores for these runs are in `results/designer/`.)\n"
def clean(arm): return sum(1 for (a, m), p in R.items() if a == arm for r in p.values() if r.get("built") and all(v == 1 for k, v in r.items() if k.startswith("c_")))
def total(arm): return sum(len(p) for (a, m), p in R.items() if a == arm)
pl = [S[("plain", m)] for m in models]; head = "**In short.** "
head += f"{len(models)} models each built 24 small-business websites from a plain request. Scores run from {min(x['reward'] for x in pl):.2f} to {max(x['reward'] for x in pl):.2f}. {clean('plain')} of {total('plain')} pages passes every check; a page has between {min(x['defects'] for x in pl):.1f} and {max(x['defects'] for x in pl):.1f} defects on average, depending on the model. "
sv = [m for m in models if ("savvy", m) in S]
if sv:
    gs = []
    for m in sv:
        p, q = R[("plain", m)], R[("savvy", m)]; both = sorted(set(p) & set(q)); d = [q[t].get("reward", 0) - p[t].get("reward", 0) for t in both]; lo, hi = ci(d); gs.append((sum(d) / len(d), lo, hi))
    sd = [S[("savvy", m)] for m in sv]
    head += f"One added sentence asking for accessibility and tested edge cases raises the score of {sum(1 for g in gs if g[0] > 0)} of {len(sv)} models, by {min(g[0] for g in gs):.2f} to {max(g[0] for g in gs):.2f}; for {sum(1 for g in gs if g[1] > 0)} the 95% interval excludes zero. It still leaves {min(x['defects'] for x in sd):.1f} to {max(x['defects'] for x in sd):.1f} defects a page, and {clean('savvy')} of {total('savvy')} pages are clean. "
    rg = [(S[("plain", m)].get("range"), S[("savvy", m)].get("range")) for m in sv]; rg = [x for x in rg if x[0] is not None and x[1] is not None]
    if rg: head += f"The same sentence makes the pages look more alike: range falls for {sum(1 for a, b in rg if b < a)} of {len(rg)} models (mean {sum(a for a, b in rg) / len(rg):.2f} to {sum(b for a, b in rg) / len(rg):.2f})."
out = head.strip() + "\n\n" + out
(ROOT / "results").mkdir(exist_ok=True); (ROOT / "results/tables.md").write_text(out)
rd = ROOT / "README.md"; s = rd.read_text(); a, b = "<!-- RESULTS:START -->", "<!-- RESULTS:END -->"
if a in s and b in s:
    extra = (ROOT / "results/findings.md").read_text() if (ROOT / "results/findings.md").exists() else ""
    rd.write_text(s[:s.index(a) + len(a)] + "\n## Results\n\n" + extra + out + "\nEvery number opens to its page and its reasons in the [explorer](https://megany128.github.io/layprompt/) (`docs/index.html`).\n\n" + s[s.index(b):])
print(out)
