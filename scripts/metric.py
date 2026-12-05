# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Plain Ask dataset score.   uv run --script metric.py -i rewards.jsonl -o score.json
Each input line is one task's reward dict (or null when the task errored; that counts as 0).
  reward        mean craft score over all tasks (the headline)
  craft_*       mean of each craft category;  c_* share of pages passing each single check
  range         how different the pages for unrelated businesses are from each other (0 = one template),
                from the spread of the fp_* fingerprint values across tasks
  built_share   share of tasks that produced a page
  defects       mean number of scored checks a page fails (lower is better);  clean_share  share of pages that fail none"""
import argparse, json, math, statistics as st

ap = argparse.ArgumentParser(); ap.add_argument("-i", required=True); ap.add_argument("-o", required=True); a = ap.parse_args()
rows = [json.loads(l) for l in open(a.i) if l.strip()]
n = len(rows) or 1
out = {"reward": sum((r or {}).get("reward", 0.0) for r in rows) / n, "built_share": sum((r or {}).get("built", 0.0) for r in rows) / n}
for k in sorted({k for r in rows if r for k in r if k.startswith(("craft_", "c_", "x_")) or k in ("low_contrast_share", "tiny_text_share")}):
    v = [r[k] for r in rows if r and k in r]; out[k] = sum(v) / len(v)
fails = [sum(1 for k, v in (r or {}).items() if k.startswith("c_") and v < 1) for r in rows if r and r.get("built")]
if fails: out["defects"] = sum(fails) / len(fails); out["clean_share"] = sum(1 for f in fails if f == 0) / n
# Range: spread of each fingerprint dimension across tasks, scaled by the spread a designer-briefed set shows.
SCALE = {"fp_chroma": 0.15, "fp_light": 0.25, "fp_radius": 9.0, "fp_h1_weight": 220.0, "fp_h1_size": 35.0, "fp_density": 30.0, "fp_rot": 5.0}
fps = [r for r in rows if r and "fp_chroma" in r]
if len(fps) >= 4:
    parts = {k: min(1.0, st.pstdev([r[k] for r in fps]) / s) for k, s in SCALE.items()}
    kinds = [("serif" if r["fp_serif"] else "heavy" if r["fp_heavy"] else "playful" if r["fp_playful"] else "mono" if r["fp_mono"] else "sans") for r in fps]
    ent = -sum((kinds.count(k) / len(kinds)) * math.log(kinds.count(k) / len(kinds)) for k in set(kinds)) / math.log(5)
    parts["heading_kinds"] = ent
    for k, v in parts.items(): out["range_" + k.replace("fp_", "")] = v
    out["range"] = sum(parts.values()) / len(parts)
    out["pale_share"] = sum(1 for r in fps if r["fp_light"] > 0.7 and r["fp_chroma"] < 0.1) / len(fps)
json.dump(out, open(a.o, "w"), indent=1)
