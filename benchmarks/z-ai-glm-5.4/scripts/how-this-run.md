# GLM-5.4 unset effort, 2026-12-23

OpenRouter model `z-ai/glm-5.4`. Reasoning effort was left unset on every call. The catalog default effort is max. That word was not sent.

## Pages

Script: `stream_openrouter_oneshot.py`.

- `REASONING_EFFORT` unset
- `TEMPERATURE` unset, so the script sent 0.7
- `top_p` omitted
- `MAX_TOKENS=943718`
- `MODEL=z-ai/glm-5.4`

Prompts are the four files `prompt-03.txt` through `prompt-06.txt`, copied from the Gemini Helium set. Receipts are `meta-03-beauty.json` through `meta-06-flower.json`. Beauty finished `length` at 65,536 completion tokens and was not shipped.

## Cold Iron

```bash
SMF_SERVE_RECIPE_ID=OpenRouter-cloud python3 run_stage1.py \
  --endpoint https://openrouter.ai/api/v1 \
  --model z-ai/glm-5.4 \
  --tag cal-glm-5.4-effort-unset-strict-v01 \
  --core-profile strict_v01 \
  --thinking on \
  --timeout 600
```

`SMF_REASONING_EFFORT` was unset. The payload check printed `reasoning=null reasoning_effort=null ctk=null`. The results file is `stage1_cal-glm-5.4-effort-unset-strict-v01_20261224_033749.json`. 127 of 157, 0 errors, one run. Not a thinking-off rank.
