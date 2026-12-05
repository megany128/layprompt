#!/usr/bin/env python3
"""How often a person's blind pick was the page built from the designer brief.  Usage: score_taste.py '<PLAIN-ASK-TASTE {...}>'
Writes validation/taste-result.json. One rater, a small number of pairs: a side study, never part of the score."""
import json, sys, pathlib, math
ROOT = pathlib.Path(__file__).resolve().parent.parent
picks = json.loads(sys.argv[1].split("PLAIN-ASK-TASTE", 1)[-1].strip()); key = {str(k["pair"]): k for k in json.loads((ROOT / "validation/taste-key.json").read_text())}
rows = [(key[n], v) for n, v in picks.items() if n in key]; dec = [(k, v) for k, v in rows if v != "tie"]
des = sum(1 for k, v in dec if k[v] == "designer"); n = len(dec)
p = min(1.0, 2 * sum(math.comb(n, i) for i in range(max(des, n - des), n + 1)) / 2 ** n) if n else 1.0   # two-sided sign test
print(f"pairs {len(rows)}, ties {len(rows) - n}; designer-brief page picked in {des} of {n} decided pairs; sign test p = {p:.3f}")
by = {}
for k, v in dec: by.setdefault(k["model"], [0, 0]); by[k["model"]][0] += k[v] == "designer"; by[k["model"]][1] += 1
print("  by model:", ", ".join(f"{m} {a}/{b}" for m, (a, b) in sorted(by.items())))
json.dump({"pairs": len(rows), "ties": len(rows) - n, "decided": n, "designer_picked": des, "plain_picked": n - des, "sign_test_p": round(p, 4), "by_model": by}, open(ROOT / "validation/taste-result.json", "w"), indent=1)
