#!/bin/bash
# Local single-session runs with the Claude Code CLI (no skills, no MCP), for development and calibration.
# Usage: scripts/local_run.sh <model> <arm: plain|savvy|designer> [rev]  -> runs/local/<model>/<arm>/<task>/index.html
# Resumable; a task folder that already exists is skipped, so two chains (one with `rev`) can share a model.
set -u
MODEL="$1"; ARM="$2"; ORDER="${3:-}"; ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LIST=$(ls -d "$ROOT/tasks/$ARM"/*/); [ "$ORDER" = "rev" ] && LIST=$(echo "$LIST" | sort -r)
echo "$LIST" | while read -r T; do
  ID="$(basename "$T")"; OUT="$ROOT/runs/local/$MODEL/$ARM/$ID"
  mkdir -p "$(dirname "$OUT")"; mkdir "$OUT" 2>/dev/null || continue
  ( cd "$OUT" && perl -e 'alarm 900; exec @ARGV' claude -p "$(cat "$T/instruction.md")" --model "$MODEL" \
      --tools "Read,Write,Edit,Glob,Grep" --permission-mode acceptEdits \
      --disable-slash-commands --strict-mcp-config --no-session-persistence > "$OUT/.log" 2>&1 < /dev/null )
  echo "$ID exit=$? $(date +%H:%M:%S)"
done
