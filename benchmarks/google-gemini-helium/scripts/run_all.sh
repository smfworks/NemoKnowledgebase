#!/usr/bin/env bash
# Launch google/gemini-helium Cold Iron (two arms) + four one-shot pages on OpenRouter.
set -u
cd /home/mikesai1/workspace/gemini-helium-tests || exit 1
SCRIPT=/home/mikesai1/.hermes/profiles/nemo/skills/software-development/openrouter-one-shot-page-eval/scripts/stream_openrouter_oneshot.py

python3 run_cold_iron_off.py > cold_iron_off.log 2>&1 &
PIDS=("$!")

python3 run_cold_iron_medium.py > cold_iron_medium.log 2>&1 &
PIDS+=("$!")

for d in 01-most-beautiful-html 02-living-blade 03-attractor-swarm 04-flower-of-life; do
  OUT_DIR="/home/mikesai1/workspace/gemini-helium-tests/$d" \
  MODEL=google/gemini-helium \
  X_TITLE="SMF OpenRouter one-shot gemini-helium $d" \
  MAX_TOKENS=65536 \
  TEMPERATURE=0.7 \
  python3 "$SCRIPT" > "/home/mikesai1/workspace/gemini-helium-tests/$d/run.log" 2>&1 &
  PIDS+=("$!")
done

fail=0
for pid in "${PIDS[@]}"; do
  wait "$pid" || fail=1
done
echo "all done fail=$fail"
exit $fail
