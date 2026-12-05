#!/usr/bin/env python3
"""Agreement between a person's blind picks and the code score.  Usage: score_picks.py '<PLAIN-ASK-PICKS {...}>' [grades tag]"""
import json, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
picks = json.loads(sys.argv[1].split("PLAIN-ASK-PICKS", 1)[-1].strip()); key = {str(k["pair"]): k for k in json.loads((ROOT / "validation/key.json").read_text())}
if len(sys.argv) > 2:   # optional grades tag: take the scores from the current grader, not from when the pairs were drawn
    for k in key.values():
        for side in ("left", "right"):
            f = ROOT / "runs/grades" / sys.argv[2] / "plain" / k[side]["model"] / k["task"] / "reward.json"
            if f.exists(): k[side]["score"] = json.loads(f.read_text())["reward"]
        k["gap"] = abs(k["left"]["score"] - k["right"]["score"])
rows = []
for n, v in picks.items():
    k = key[n]; code = "left" if k["left"]["score"] > k["right"]["score"] else "right"; rows.append((k["gap"], v, code, k))
dec = [r for r in rows if r[1] != "tie"]; agree = sum(1 for r in dec if r[1] == r[2])
print(f"pairs {len(rows)}, ties {len(rows) - len(dec)}, agreement {agree}/{len(dec)} = {agree / max(1, len(dec)):.0%}")
for lo, hi, name in ((0.2, 9, "gap >= 0.20"), (0.1, 0.2, "gap 0.10-0.20"), (0, 0.1, "gap < 0.10")):
    b = [r for r in dec if lo <= r[0] < hi]; print(f"  {name}: {sum(1 for r in b if r[1] == r[2])}/{len(b)}")
for g, v, c, k in sorted(rows, key=lambda r: -r[0]):
    if v != c: print(f"  disagree: pair {k['pair']} {k['task']} gap {g:.2f} picked {v} ({k[v]['model'] if v != 'tie' else '-'}), code prefers {c} ({k[c]['model']})")
json.dump({"pairs": len(rows), "ties": len(rows) - len(dec), "agree": agree, "decided": len(dec)}, open(ROOT / "validation/result.json", "w"))
