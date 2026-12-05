#!/bin/bash
# Run one hosted model on a published Plain Ask dataset through Valkyrie.
# usage: hosted_run.sh <label> <model-id> <openai-compatible base url> [dataset] [concurrency] [extra valk args...]
# The model key is read from the Valkyrie secret named in $PLAIN_ASK_KEY_SECRET (default modal-model-key).
set -u
LABEL="$1"; MODEL="$2"; BASE="$3"; DATASET="${4:-plain-ask/plain}"; CONC="${5:-6}"; shift 5 2>/dev/null || shift $#
SECRET="${PLAIN_ASK_KEY_SECRET:-modal-model-key}"
OUT="runs/valk/$LABEL"; mkdir -p "$OUT"
valk run start --agent one_shot --dataset "$DATASET" --provider modal --model "$MODEL" \
  -k base_url "$BASE" -s OPENAI_API_KEY "$SECRET" --concurrency "$CONC" --label "$LABEL" --follow "$@" 2>&1 \
  | grep -v "in progress" > "$OUT/follow.log"
RUN=$(grep -oE 'run results [0-9a-f-]{36}' "$OUT/follow.log" | awk '{print $3}' | tail -1)
[ -z "$RUN" ] && { echo "$LABEL: no run id (see $OUT/follow.log)"; exit 1; }
echo "$RUN" > "$OUT/run_id"
rm -rf "$OUT/results.json" "$OUT/files"
valk run results "$RUN" --output "$OUT/results.json" >/dev/null 2>&1
valk run download "$RUN" --output "$OUT/files" >/dev/null 2>&1
echo "$LABEL done: $RUN"
