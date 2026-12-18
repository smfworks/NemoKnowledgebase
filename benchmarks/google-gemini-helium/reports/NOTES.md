# Google Gemini Helium, 18 December 2026

OpenRouter slug `google/gemini-helium`. Catalog row created 1797612338 (18 Dec 2026, 16:45 UTC).
Context 1,048,576. Max completion 65,536. Prompt $1.50/M, completion $7.50/M.
Reasoning mandatory true. Supported efforts xhigh/high/medium/low/minimal. Default effort medium.

## One-shot, four briefs

The effort was left unset (`reasoning_effort: null` in every meta). Temperature 0.7,
max_tokens 65536. The four briefs are copied byte for byte from
`gpt-6.3-astra-tests/01–04` (cmp ok; 81, 1835, 1252, 2713 bytes).

| dir | generation | finish | wall s | completion | reasoning | cost | html bytes |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 01-most-beautiful-html | `gen-1797616729-jvFwaN1HWBSJIISpNTxT` | stop | 83.64 | 31,655 | 3,386 | 0.237483 | 77,008 |
| 02-living-blade | `gen-1797616729-x0lHpKkhms7w2MWsbvf9` | stop | 71.15 | 25,318 | 3,507 | 0.190512 | 63,537 |
| 03-attractor-swarm | `gen-1797616729-1Ipo2Hvlnfv6grlprFk3` | stop | 91.31 | 31,657 | 10,912 | 0.237879 | 60,877 |
| 04-flower-of-life | `gen-1797616729-p5EW3DdfGypuzaqRgKRG` | stop | 56.93 | 20,000 | 3,724 | 0.150858 | 47,322 |

One-shot sum $0.816732. Inline JavaScript: `node --check` passed on every inline
script in all four pages. Stills: headless Chromium with SwiftShader, 1440x900,
5 s for aether, 8 s for attractor (it is still integrating at 5 s).

## Cold Iron, two arms, n=1 each

- off sent `reasoning.effort=minimal` and popped `chat_template_kwargs`.
  149/157, 0 errors, 405.1 s, $0.9283005, 117,284 completion tokens, 84,230 reasoning tokens.
  87 of 157 items still thought. Not a true off: the card rejects `none` and `enabled=false`
  with HTTP 400 ("Reasoning is mandatory for this endpoint and cannot be disabled.").
  Probes at minimal: 0 rt on 2+2, fib, bat-and-ball.
- medium sent `reasoning.effort=medium` and floors sub-4096 YAML caps to 4096.
  144/157, 0 errors, 853.4 s, $2.1639405, 282,036 completion tokens, 242,933 reasoning tokens.
  10 items finished length at 4096. All 157 thought.

Files: `stage1_cal-gemini-helium-or-strict-v01-off_20261218_175849.json`,
`stage1_cal-gemini-helium-or-strict-v01-medium_20261218_175849.json`.

payload_check:

```text
payload_check reasoning={"effort": "minimal"} reasoning_effort=null ctk=null model=google/gemini-helium max_tokens=4096
payload_check reasoning={"effort": "medium"} reasoning_effort=null ctk=null model=google/gemini-helium max_tokens=4096
```

The helium exact-slug branch lives in the workspace copy of `smf-bench/run_stage1.py`
(see `scripts/run_stage1_workspace.diff`), before `gemini-4-argon` and the generic
`gemini` branch. Do not add `gemini` to `reasoning_indicators` — that branch sends
effort=low. `chat_template_kwargs` is popped: ctk alone burned 73 reasoning tokens on
2+2 and minimal+ctk 60.

Total key usage delta: 469.098808416 -> 473.007781416 = $3.908973, matches the six
session bills. Probes $0.011808 separate.
