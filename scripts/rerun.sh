#!/bin/bash
# One command to reproduce the results: re-grade every published page (docs/p/, exactly as the models wrote them)
# with the frozen grader, then rebuild the tables in results/tables.md and the README.
# Usage: ./scripts/rerun.sh [browsers at once, default 4] [only: a substring such as plain/kimi-k3]
# Needs node and python3. Installs Playwright into grader/ on first run. 480 pages take roughly an hour at 4 browsers.
set -e; cd "$(dirname "$0")/.."
if [ -z "${PLAIN_ASK_NODE_DIR:-}" ] && [ ! -d grader/node_modules/playwright ]; then (cd grader && npm i --no-save playwright && npx playwright install chromium); fi
rm -rf runs/rerun; for f in docs/p/*/*/*.html; do
  task="$(basename "$f" .html)"; model="$(basename "$(dirname "$f")")"; arm="$(basename "$(dirname "$(dirname "$f")")")"
  mkdir -p "runs/rerun/local/$model/$arm/$task"; cp "$f" "runs/rerun/local/$model/$arm/$task/index.html"; done
echo '{"form": true}' > runs/rerun/needs.json
PLAIN_ASK_SRC=runs/rerun PLAIN_ASK_JOBS="${1:-4}" PLAIN_ASK_NEEDS="$PWD/runs/rerun/needs.json" python3 scripts/regrade.py rerun ${2:+--only "$2"} > runs/rerun/checks.txt
python3 scripts/build_results.py rerun
