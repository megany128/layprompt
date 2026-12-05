#!/usr/bin/env python3
"""Build report/index.html (the progress page) from report/content.json and whatever scores exist on disk."""
import json, pathlib, html, datetime, glob
ROOT = pathlib.Path(__file__).resolve().parent.parent
C = json.loads((ROOT / "report/content.json").read_text())
e = html.escape
COLS = [("reward", "Craft"), ("defects", "Defects per page"), ("craft_legibility", "Legible"), ("craft_touch", "Touch"), ("craft_keyboard", "Keyboard"),
        ("craft_integrity", "Integrity"), ("craft_function", "Function"), ("craft_resilience", "Resilience"),
        ("range", "Range"), ]
NAMES = C.get("model_names", {})

GRADES = C.get("grades_tag", "v3")
def rows(rnd=2):
    out = []
    if rnd == 2:   # current grader on the revised tasks, re-scored from saved pages
        for s in sorted(ROOT.glob(f"runs/grades/{GRADES}/*/*/score.json")):
            d = json.loads(s.read_text()); n = sum(1 for l in open(s.parent / "rewards.jsonl") if l.strip())
            hosted = (ROOT / "runs/valk" / f"{s.parent.parent.name}-{s.parent.name}").exists()
            if s.parent.parent.name not in ("plain", "savvy"): continue   # control runs are in results/ only
            d.pop("pale_share", None)
            out.append(dict(model=s.parent.name, arm=s.parent.parent.name, where="Valkyrie" if hosted else "this Mac", n=n, d=d, note=""))
        return out
    for s in sorted(ROOT.glob("runs/dev1/local/*/*/score.json")):
        d = json.loads(s.read_text()); n = sum(1 for l in open(s.parent / "rewards.jsonl") if l.strip())
        out.append(dict(model=s.parent.parent.name, arm=s.parent.name, where="this Mac", n=n, d=d, note=""))
    for r in sorted(ROOT.glob("runs/dev1/valk/*/results.json")):
        label = r.parent.name
        try:
            j = json.loads(r.read_text()); d = j["final_evaluation"]["properties"]["metrics"][0]
        except Exception: continue
        arm, _, model = label.partition("-")
        sums = [json.loads(pathlib.Path(p).read_text()) for p in glob.glob(str(r.parent / "files/*/agent_output/logs/one_shot/summary.json"))]
        trunc = sum(1 for s in sums if s.get("truncated")); bad = sum(1 for s in sums if s.get("outcome") != "ok")
        note = "; ".join(x for x in [f"{trunc} cut off" if trunc else "", f"{bad} no page" if bad else ""] if x)
        out.append(dict(model=model, arm=arm, where="Valkyrie", n=len(sums), d=d, note=note))
    return out

def cell(v, key):
    if v is None: return '<td class="na">·</td>'
    if key == "pale_share": return f'<td class="num">{v*100:.0f}%</td>'
    if key == "defects": return f'<td class="num">{v:.1f}</td>'
    lvl = "hi" if v >= 0.9 else "mid" if v >= 0.7 else "lo"
    return f'<td class="num s-{lvl}">{v:.2f}</td>'

def table(rnd=2):
    rs = rows(rnd)
    if not rs: return "<p>No scored runs yet.</p>"
    cols = [(k, l) for k, l in COLS if any(k in r["d"] for r in rs)]
    h = "".join(f"<th>{e(l)}</th>" for _, l in cols)
    body = ""
    for arm in sorted({r["arm"] for r in rs}, key=lambda a: a != "plain"):
        sub = sorted([r for r in rs if r["arm"] == arm], key=lambda r: -r["d"].get("reward", 0))
        body += f'<tr class="grp"><th colspan="{len(cols)+4}">{e({"plain": "Plain ask (the benchmark)", "savvy": "Savvy ask (plain plus one sentence asking for care)", "designer": "Designer brief (control)"}.get(arm, arm))}</th></tr>'
        for r in sub:
            body += (f'<tr><th scope="row">{e(NAMES.get(r["model"], r["model"]))}</th><td>{e(r["where"])}</td><td class="num">{r["n"]}</td>'
                     + "".join(cell(r["d"].get(k), k) for k, _ in cols) + f'<td class="note">{e(r["note"])}</td></tr>')
    return f'<div class="scroll"><table><thead><tr><th>Model</th><th>Run on</th><th>Pages</th>{h}<th></th></tr></thead><tbody>{body}</tbody></table></div>'

def items(xs, cls=""):
    return f'<ul class="{cls}">' + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"

def log():
    out = ""
    for it in reversed(C["log"]):
        out += f'<article class="entry"><div class="when">{e(it["time"])}</div><div><h3>{e(it["title"])}</h3><p>{it["body"]}</p>' + (f'<p class="verdict"><span>Decision</span> {it["decision"]}</p>' if it.get("decision") else "") + "</div></article>"
    return out

now = datetime.datetime.now().strftime("%-I:%M %p")
chips = "".join(f'<li class="chip {c.get("state","run")}">{e(c["text"])}</li>' for c in C["running"])
changes = "".join(f'<article class="change"><h3>{e(c["title"])}</h3><p>{c["body"]}</p></article>' for c in C["changes"]) or "<p>None so far. The concept is still craft first, range second, on plain-language requests.</p>"
page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>LayPrompt progress</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:wght@400;700&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
/* layout: one reading column, summary first, scoreboard full width, log newest first */
:root {{ --bg:#f6f7f5; --panel:#ffffff; --ink:#18201f; --soft:#55615f; --line:#d9dedb; --accent:#0d6b62; --hi:#d7efe2; --mid:#f6ecc6; --lo:#f8d6d0; --run:#0d6b62; --wait:#8a6200; --done:#55615f;
  --body:"Atkinson Hyperlegible", system-ui, -apple-system, "Segoe UI", sans-serif; --mono:"IBM Plex Mono", ui-monospace, Menlo, monospace; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ color-scheme:dark; --bg:#121716; --panel:#1a2120; --ink:#e8eeec; --soft:#a3b0ad; --line:#2e3937; --accent:#6fd0c2; --hi:#1d4636; --mid:#4a4117; --lo:#5a2a25; --run:#6fd0c2; --wait:#e0b84a; --done:#a3b0ad; }} }}
:root[data-theme="dark"] {{ color-scheme:dark; --bg:#121716; --panel:#1a2120; --ink:#e8eeec; --soft:#a3b0ad; --line:#2e3937; --accent:#6fd0c2; --hi:#1d4636; --mid:#4a4117; --lo:#5a2a25; --run:#6fd0c2; --wait:#e0b84a; --done:#a3b0ad; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--bg); color:var(--ink); font:17px/1.55 var(--body); }}
main {{ max-width:1040px; margin:0 auto; padding:40px 20px 80px; display:flex; flex-direction:column; gap:44px; }}
header p, section > p, .entry p, .change p, li {{ max-width:68ch; }}
h1 {{ font-size:34px; line-height:1.15; margin:0 0 6px; text-wrap:balance; }}
h2 {{ font-size:22px; margin:0 0 14px; text-wrap:balance; }}
h3 {{ font-size:17px; margin:0 0 4px; }}
p {{ margin:0 0 10px; }}
.meta {{ color:var(--soft); font:14px var(--mono); }}
.chips {{ list-style:none; padding:0; margin:16px 0 0; display:flex; flex-wrap:wrap; gap:8px; }}
.chip {{ font:13px var(--mono); padding:5px 10px; border:1px solid var(--line); border-radius:999px; background:var(--panel); max-width:none; }}
.chip::before {{ content:""; display:inline-block; width:8px; height:8px; border-radius:50%; margin-right:7px; background:var(--run); }}
.chip.wait::before {{ background:var(--wait); }} .chip.done::before {{ background:var(--done); }}
ul {{ margin:0; padding-left:20px; display:flex; flex-direction:column; gap:8px; }}
.scroll {{ overflow-x:auto; border:1px solid var(--line); border-radius:8px; background:var(--panel); }}
table {{ border-collapse:collapse; width:100%; font-size:15px; }}
th, td {{ padding:8px 12px; text-align:left; border-bottom:1px solid var(--line); white-space:nowrap; }}
thead th {{ font:500 12px var(--mono); color:var(--soft); text-transform:uppercase; letter-spacing:.04em; }}
tr.grp th {{ background:var(--bg); font:500 13px var(--mono); color:var(--soft); }}
td.num {{ font:15px var(--mono); font-variant-numeric:tabular-nums; text-align:right; }}
td.na {{ text-align:right; color:var(--soft); }} td.note {{ color:var(--soft); font-size:13px; }}
.s-hi {{ background:var(--hi); }} .s-mid {{ background:var(--mid); }} .s-lo {{ background:var(--lo); }}
tbody tr:last-child td, tbody tr:last-child th {{ border-bottom:0; }}
.key {{ color:var(--soft); font-size:14px; margin-top:10px; }}
.change, .ask {{ border-left:4px solid var(--accent); background:var(--panel); padding:14px 18px; border-radius:0 8px 8px 0; margin-bottom:12px; }}
.entry {{ display:grid; grid-template-columns:86px 1fr; gap:16px; padding:16px 0; border-top:1px solid var(--line); }}
.when {{ font:13px var(--mono); color:var(--soft); padding-top:3px; }}
.verdict span {{ font:500 12px var(--mono); text-transform:uppercase; letter-spacing:.04em; color:var(--accent); margin-right:6px; }}
code {{ font:14px var(--mono); background:var(--panel); border:1px solid var(--line); border-radius:4px; padding:1px 5px; }}
a {{ color:var(--accent); }}
@media (max-width:560px) {{ .entry {{ grid-template-columns:1fr; gap:4px; }} h1 {{ font-size:28px; }} }}
</style></head><body><main>
<header><p class="meta">Updated {now}, Sat 5 Dec · submission due 6:00 PM</p><h1>LayPrompt progress</h1><p>{C["headline"]}</p><ul class="chips">{chips}</ul></header>
<section><h2>Where it stands</h2>{items(C["standing"])}</section>
<section><h2>Scores: round 2</h2><p>Revised tasks (every request asks for a form), current grader. Every page is re-scored from the saved model output with one copy of the grader, so all rows are comparable.</p>{table(2)}<h2 style="margin-top:28px">Scores: round 1 (development)</h2><p>Earlier wording, first-generation grader with 17 checks.</p>{table(1)}<p class="key">Craft is the mean of the category columns, each 0 to 1. Range is how far apart a model's pages for different businesses are, 0 to 1. {C.get("score_note","")}</p></section>
<section><h2>Changes to the concept</h2>{changes}</section>
<section><h2>What I need from you</h2>{"".join(f'<div class="ask"><h3>{e(a["title"])}</h3><p>{a["body"]}</p></div>' for a in C["asks"])}</section>
<section><h2>Findings</h2>{items(C["findings"])}</section>
<section><h2>Work log</h2>{log()}</section>
<section><h2>Queue</h2>{items(C["queue"])}</section>
</main></body></html>"""
(ROOT / "report/index.html").write_text(page)

# The same content as a Markdown log for the repository.
import re
def plain(t): return re.sub(r"<[^>]+>", "", t.replace("<code>", "`").replace("</code>", "`"))
def md_table(rnd=2):
    rs = rows(rnd)
    if not rs: return "No scored runs yet.\n"
    cols = [(k, l) for k, l in COLS if any(k in r["d"] for r in rs)]
    out = "| Brief | Model | Run on | Pages | " + " | ".join(l for _, l in cols) + " |\n|" + " --- |" * (len(cols) + 4) + "\n"
    for r in sorted(rs, key=lambda r: (r["arm"] != "plain", -r["d"].get("reward", 0))):
        out += f'| {r["arm"]} | {NAMES.get(r["model"], r["model"])} | {r["where"]} | {r["n"]} | ' + " | ".join(("" if r["d"].get(k) is None else f'{r["d"][k]*100:.0f}%' if k == "pale_share" else f'{r["d"][k]:.2f}') for k, _ in cols) + " |\n"
    return out
doc = f"# LayPrompt progress log\n\nUpdated {now}, Sat 5 Dec 2026. {plain(C['headline'])}\n\n## Where it stands\n\n" + "".join(f"- {plain(x)}\n" for x in C["standing"])
doc += "\n## Scores: round 2 (revised tasks, current grader)\n\n" + md_table(2) + "\n## Scores: round 1 (development: earlier wording, first-generation grader)\n\n" + md_table(1) + "\n" + plain(C.get("score_note", "")) + "\n\n## Changes to the concept\n\n" + ("".join(f"### {c['title']}\n\n{plain(c['body'])}\n\n" for c in C["changes"]) or "None so far.\n\n")
doc += "## Findings\n\n" + "".join(f"- {plain(x)}\n" for x in C["findings"]) + "\n## Work log (newest first)\n\n" + "".join(f"### {it['time']}: {it['title']}\n\n{plain(it['body'])}\n\n" + (f"Decision: {plain(it['decision'])}\n\n" if it.get("decision") else "") for it in C["log"])
doc += "## Queue\n\n" + "".join(f"- {plain(x)}\n" for x in C["queue"])
(ROOT / "PROGRESS.md").write_text(doc)

print("report built", now)
