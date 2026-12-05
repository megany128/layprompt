#!/usr/bin/env python3
"""Re-grade the red-team fixtures, one browser at a time, and say which holes are still open.
Usage: python3 regrade.py [fixture dirs...]      (default: _base plus every folder under pass-but-bad/ and fail-but-good/)
Env:   PLAIN_ASK_GRADER = path to the grader .mjs to test (default: ../grade.mjs).
       It is run with its own folder as cwd, so that folder must have playwright installed.
Writes reward.json + reward.detail.json next to each index.html, then rebuilds results.json from all of them.
Every fixture is the page in _base/ with one thing changed, so each is judged against _base's own score:
a pass-but-bad fixture is an open hole while it scores as high as _base; a fail-but-good one while it scores lower.
(_base was written for the first grader and has no press state on its button, so it scores a little under 1 today.)"""
import json, os, pathlib, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent
GRADER = pathlib.Path(os.environ.get("PLAIN_ASK_GRADER", HERE.parent / "grade.mjs"))
ALL = sorted(p.parent for k in ("_base", "pass-but-bad", "fail-but-good") for p in (HERE / k).rglob("index.html"))
def base_score():
    f = HERE / "_base" / "reward.json"; return json.loads(f.read_text())["reward"] if f.exists() else 1
def summarise(d):
    r = json.loads((d / "reward.json").read_text()); det = json.loads((d / "reward.detail.json").read_text()); checks = det.get("checks", {})
    kind = d.parent.name if d.name != "_base" else "_base"
    b = base_score(); open_hole = (r["reward"] >= b - 0.001) if kind == "pass-but-bad" else (r["reward"] < b - 0.001) if kind == "fail-but-good" else False
    return {"score": r["reward"], "failed": sorted(k for k, v in checks.items() if v is False), "not_applicable": sorted(k for k, v in checks.items() if v is None),
            "error": (det.get("error") or "").split("\n")[0] or None, "hole_open": open_hole}
for d in [pathlib.Path(a).resolve() for a in sys.argv[1:]] or ALL:
    subprocess.run(["node", GRADER.name, str(d), str(d / "reward.json")], cwd=GRADER.parent, capture_output=True, text=True, timeout=180)
    s = summarise(d)
    print(f"{d.parent.name + '/' + d.name:60} {s['score']:<7} {('OPEN ' if s['hole_open'] else 'FIXED') if d.name != '_base' else 'BASE  '} failed={s['failed']} n/a={s['not_applicable']}" + (f" ERROR={s['error']}" if s["error"] else ""), flush=True)
results = {f"{d.parent.name}/{d.name}": summarise(d) for d in ALL if (d / "reward.json").exists()}
(HERE / "results.json").write_text(json.dumps({"grader": GRADER.name, "fixtures": results}, indent=1) + "\n")
n_open = sum(v["hole_open"] for k, v in results.items() if not k.endswith("/_base"))
print(f"\n{n_open} of {len(results) - 1} holes open; reference page scores {results.get('redteam/_base', {}).get('score')}")
