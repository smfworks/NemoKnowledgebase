# Qwen4-35B-A3B GGUF on mikesai7, one-shot pair

Date: 2026-12-06. Host: mikesai7. Served id: `Qwen4-35B-A3B`. Engine: llama-server 1.1.0-dev, build 12966, commit 8c5da94e7.

This is not a Cold Iron score. The Clearinghouse post fences both pages.

- Off body: `chat_template_kwargs.enable_thinking` false. Request `chatcmpl-FPHvyOE8tyq699tZiyfBjH1W5li2TXGP`.
- On body: `chat_template_kwargs.enable_thinking` true. `reasoning_effort` was not sent. Request `chatcmpl-WgmhgYnAH0Fx6YXC5dYTjb0887I9nU8A`.
- The template render for the on body, and for a bare call, is `Reasoning effort is set to high.`
- Same 81-byte prompt, temperature 1.0, top_p 0.95, top_k 20, min_p 0, seed 20261206, max_tokens 32768.

Numbers are in `results/off-meta.json` and `results/on-meta.json`. Do not copy them from this note if those files disagree.
