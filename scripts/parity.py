#!/usr/bin/env python3
"""Does the grader give the same answer in the Valkyrie sandbox as on a laptop?   Usage: parity.py <grades tag> <run label> [...]
For each hosted run it compares the reward the verifier wrote in the Modal sandbox (runs/valk/<label>/files/<task>/verifier_output/...)
with the local re-grade of the same page by the same grade.mjs (runs/grades/<tag>/<arm>/<model>/<task>/reward.json).
Writes results/parity.json."""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
tag, labels = sys.argv[1], sys.argv[2:]; rows = []; flips = {}
for label in labels:
    arm, _, model = label.partition("-")
    for f in sorted((ROOT / "runs/valk" / label / "files").glob("*/verifier_output/**/reward.json")):
        task = f.relative_to(ROOT / "runs/valk" / label / "files").parts[0]; loc = ROOT / "runs/grades" / tag / arm / model / task / "reward.json"
        if not loc.exists(): continue
        h, l = json.loads(f.read_text()), json.loads(loc.read_text())
        ks = sorted(k for k in set(h) | set(l) if k.startswith("c_")); diff = [k[2:] for k in ks if h.get(k) != l.get(k)]
        for k in diff: flips[k] = flips.get(k, 0) + 1
        rows.append({"run": label, "task": task, "hosted": round(h.get("reward", 0), 4), "local": round(l.get("reward", 0), 4), "checks": len(ks), "checks_that_differ": diff})
n = len(rows) or 1; d = [abs(r["hosted"] - r["local"]) for r in rows]; nc = sum(r["checks"] for r in rows); nd = sum(len(r["checks_that_differ"]) for r in rows)
out = {"pages": len(rows), "mean_hosted": round(sum(r["hosted"] for r in rows) / n, 4), "mean_local": round(sum(r["local"] for r in rows) / n, 4), "mean_abs_difference": round(sum(d) / n, 4), "max_abs_difference": round(max(d or [0]), 4),
       "pages_identical": sum(1 for r in rows if not r["checks_that_differ"]), "check_results": nc, "check_results_that_differ": nd, "which_checks_differ": dict(sorted(flips.items(), key=lambda x: -x[1])), "rows": rows}
(ROOT / "results").mkdir(exist_ok=True); (ROOT / "results/parity.json").write_text(json.dumps(out, indent=1) + "\n")
print({k: v for k, v in out.items() if k != "rows"})
