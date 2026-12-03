# MiniMax M4 artifacts, 2026-12-03

Cold Iron files:

- `results/stage1_cal-minimax-m4-effort-low-strict-v01_20261203_174825.json` — effort low, launcher `--thinking off`, 143/157, not a true off.
- `results/stage1_cal-minimax-m4-effort-max-strict-v01_20261203_174825.json` — effort max, launcher `--thinking on`, 139/157. `writing_creative` used a raised cap.

`scripts/run_stage1.py` is the runner copy that contains the `minimax/minimax-m4` exact-slug branch. The live smf-bench remote may not have that commit yet. Use this copy for the payload.

`scripts/stream_openrouter_oneshot.py` records an SSE `error` field. The page calls used `MAX_TOKENS=262144` after the catalog cap of 524288 was rejected.
