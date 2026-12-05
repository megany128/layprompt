#!/usr/bin/env python3
"""Re-grade every page on disk with the current grader and print a per-check pass-rate table by model.
Pages come from runs/local/<model>/<arm>/<task>/index.html and, for hosted runs, from the model reply saved by the
one_shot agent (runs/valk/<arm>-<model>/files/<task>/agent_output/logs/one_shot/response.md).
Usage: scripts/regrade.py <tag> [--only substring[,substring...]]   -> runs/grades/<tag>/<arm>/<model>/<task>/{index.html,reward.json}
Needs PLAIN_ASK_NODE_DIR (a folder with playwright installed) or `npm i playwright` in grader/."""
import json, os, pathlib, re, shutil, subprocess, sys, collections
ROOT = pathlib.Path(__file__).resolve().parent.parent
NODE = pathlib.Path(os.environ.get("PLAIN_ASK_NODE_DIR", ROOT / "grader"))
tag = sys.argv[1]; only = sys.argv[3] if len(sys.argv) > 3 and sys.argv[2] == "--only" else ""
OUT = ROOT / "runs/grades" / tag
shutil.copy(ROOT / "grader/grade.mjs", NODE / f".pa-{tag}.mjs")
def html_from(md):
    m = re.findall(r"```(?:html)?\s*\n(.*?)```", md, re.S)
    if m: return max(m, key=len)
    i = md.lower().find("<!doctype"); return md[i:] if i >= 0 else (md if "<html" in md.lower() else "")
pages = []
SRC = os.environ.get("PLAIN_ASK_SRC", "runs").split(":")   # run folders to read, each holding local/ and/or valk/
loc = [f for s in SRC for f in sorted(ROOT.glob(s + "/local/*/*/*/index.html"))]; hosted = [f for s in SRC for f in sorted(ROOT.glob(s + "/valk/*/files/*/agent_output/logs/one_shot/response.md"))]
for f in loc: pages.append((f.parts[-3], f.parts[-4], f.parts[-2], f.read_text(errors="replace")))
for f in hosted:
    label = f.parts[-7]
    if "smoke" in label: continue
    arm, _, model = label.partition("-"); h = html_from(f.read_text(errors="replace"))
    if h.strip(): pages.append((arm, model, f.parts[-5], h))
pages.sort(key=lambda x: {"plain": 0, "savvy": 1}.get(x[0], 2))   # the benchmark arm first
def one(item):
    arm, model, task, h = item
    if only and not any(o in f"{arm}/{model}/{task}" for o in only.split(",")): return
    d = OUT / arm / model / task; d.mkdir(parents=True, exist_ok=True)
    if (d / "reward.json").exists() and (d / "index.html").exists() and (d / "index.html").read_text(errors="replace") == h: return
    (d / "index.html").write_text(h)
    try:
        r = subprocess.run(["node", f".pa-{tag}.mjs", str(d), str(d / "reward.json")] + ([os.environ["PLAIN_ASK_NEEDS"]] if os.environ.get("PLAIN_ASK_NEEDS") else []), cwd=NODE, capture_output=True, text=True, timeout=300)
        (d / "grade.out").write_text(r.stdout + r.stderr)
    except subprocess.TimeoutExpired: (d / "grade.out").write_text("timeout")
import concurrent.futures
with concurrent.futures.ThreadPoolExecutor(int(os.environ.get("PLAIN_ASK_JOBS", "1"))) as ex: list(ex.map(one, pages))   # PLAIN_ASK_JOBS = browsers at once
# table
by = collections.defaultdict(list)
for f in sorted(OUT.glob("*/*/*/reward.json")):
    try: by[(f.parts[-4], f.parts[-3])].append(json.loads(f.read_text()))
    except Exception: pass
keys = sorted({k for rs in by.values() for r in rs for k in r if k.startswith(("c_", "craft_"))}, key=lambda k: (not k.startswith("craft_"), k))
cols = sorted(by, key=lambda k: (k[0], -sum(r.get("reward", 0) for r in by[k]) / len(by[k])))
print("".ljust(26) + "".join(f"{m[:9]:>10}" for _, m in cols)); print("pages".ljust(26) + "".join(f"{len(by[c]):>10}" for c in cols))
print("reward".ljust(26) + "".join(f"{sum(r.get('reward',0) for r in by[c])/len(by[c]):>10.3f}" for c in cols))
summary = {}
for k in keys:
    row = k.ljust(26)
    for c in cols:
        v = [r[k] for r in by[c] if k in r]; row += f"{(sum(v)/len(v) if v else float('nan')):>7.2f}/{len(v):<2}"
        summary.setdefault(f"{c[0]}/{c[1]}", {})[k] = [sum(v) / len(v) if v else None, len(v)]
    print(row)
for c in cols:
    lines = [json.dumps(r) for r in by[c]]; d = OUT / c[0] / c[1]; (d / "rewards.jsonl").write_text("\n".join(lines) + "\n")
    subprocess.run([sys.executable, str(ROOT / "scripts/metric.py"), "-i", str(d / "rewards.jsonl"), "-o", str(d / "score.json")])
(OUT / "summary.json").write_text(json.dumps(summary, indent=1))
