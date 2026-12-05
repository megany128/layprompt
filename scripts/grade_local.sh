#!/bin/bash
# Grade every locally generated page and print the dataset metric per model and arm.
# Usage: scripts/grade_local.sh [runsDir=runs/local]     (needs `npm i playwright` in grader/, or PLAIN_ASK_NODE_DIR)
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; RUNS="${1:-$ROOT/runs/local}"; NODE_DIR="${PLAIN_ASK_NODE_DIR:-$ROOT/grader}"
cp "$ROOT/grader/grade.mjs" "$NODE_DIR/.pa-grade.mjs"
for M in "$RUNS"/*/; do for A in "$M"*/; do
  : > "$A/rewards.jsonl"
  for T in "$A"*/; do
    [ -s "$T/index.html" ] || continue
    [ -s "$T/reward.json" ] && [ "$T/reward.json" -nt "$ROOT/grader/grade.mjs" ] || (cd "$NODE_DIR" && node .pa-grade.mjs "$T" "$T/reward.json" > "$T/grade.out" 2>&1)
    cat "$T/reward.json" >> "$A/rewards.jsonl"; echo >> "$A/rewards.jsonl"
  done
  python3 "$ROOT/scripts/metric.py" -i "$A/rewards.jsonl" -o "$A/score.json"
done; done
python3 - "$RUNS" <<'PY'
import json,sys,pathlib
R=pathlib.Path(sys.argv[1]); cols=['reward','craft_legibility','craft_touch','craft_keyboard','craft_motion','craft_integrity','range','pale_share']
print('model/arm'.ljust(22)+'n'.ljust(4)+''.join(c.replace('craft_','')[:10].ljust(11) for c in cols))
for s in sorted(R.glob('*/*/score.json')):
    d=json.loads(s.read_text()); n=sum(1 for l in open(s.parent/'rewards.jsonl') if l.strip())
    print(f"{s.parent.parent.name}/{s.parent.name}".ljust(22)+str(n).ljust(4)+''.join((f"{d[c]:.2f}" if c in d else '-').ljust(11) for c in cols))
PY
