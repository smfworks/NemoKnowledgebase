# DeepSeek V4.1 Flash 1214, 14 December 2026

OpenRouter slug `deepseek/deepseek-v4.1-flash-1214`.

One-shot left the effort unset. Generation `gen-1797253380-FuEInCwvhqmNNoLtBdG0`. 44.4 s. $0.0086274. 9,534 reasoning tokens. Page is `test-media/lumen.html`.

Cold Iron off sent `reasoning.effort=none` and dropped `chat_template_kwargs`. 135/157. Zero reasoning tokens. File `stage1_cal-dsv41-flash-1214-or-strict-v01-off_20261214_130300.json`.

Cold Iron high sent `reasoning.effort=high`. 147/157. File `stage1_cal-dsv41-flash-1214-or-strict-v01-high_20261214_130300.json`.

The exact-slug branch that produced the off payload lives in the workspace copy of `smf-bench/run_stage1.py`. Public `smf-bench` main did not have that line when this ran. payload_check:

```text
payload_check reasoning={"effort": "none"} reasoning_effort=null ctk=null model=deepseek/deepseek-v4.1-flash-1214 max_tokens=4096
payload_check reasoning={"effort": "high"} reasoning_effort=null ctk=null model=deepseek/deepseek-v4.1-flash-1214 max_tokens=4096
```

The 4096 on that line is the YAML cap on `v3.math.easy.01`. The high path still floors seven shorter YAML caps to 4096.
