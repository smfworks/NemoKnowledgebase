#!/usr/bin/env python3
"""Probe google/gemini-helium on OpenRouter before choosing Cold Iron payloads."""
import json, time, urllib.request
from pathlib import Path

ENV = Path("/home/mikesai1/.hermes/.env")
OUT = Path("/home/mikesai1/workspace/gemini-helium-tests/probes-2026-12-18.json")
MODEL = "google/gemini-helium"
URL = "https://openrouter.ai/api/v1/chat/completions"


def load_key():
    for line in ENV.read_text().splitlines():
        s = line.strip()
        if s.startswith("OPENROUTER_API_KEY="):
            return s.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("no key")


KEY = load_key()


def call(label, messages, max_tokens=2048, reasoning=None, ctk=None, temperature=0.0):
    payload = {"model": MODEL, "messages": messages, "max_tokens": max_tokens,
               "temperature": temperature}
    if reasoning is not None:
        payload["reasoning"] = reasoning
    if ctk is not None:
        payload["chat_template_kwargs"] = ctk
    req = urllib.request.Request(URL, data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json",
                 "HTTP-Referer": "https://smfworks.com", "X-Title": "SMF Helium probe"},
        method="POST")
    t0 = time.perf_counter()
    rec = {"label": label, "payload": payload, "http_status": None}
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            body = json.loads(r.read().decode())
            rec["http_status"] = r.status
    except urllib.error.HTTPError as e:
        rec["http_status"] = e.code
        rec["error_body"] = e.read().decode()[:1000]
        rec["elapsed_s"] = round(time.perf_counter() - t0, 2)
        print(json.dumps({k: rec.get(k) for k in ("label", "http_status", "error_body")}), flush=True)
        return rec
    except Exception as e:
        rec["error"] = repr(e)
        rec["elapsed_s"] = round(time.perf_counter() - t0, 2)
        print(json.dumps({"label": label, "error": rec["error"]}), flush=True)
        return rec
    ch = (body.get("choices") or [{}])[0]
    msg = ch.get("message") or {}
    usage = body.get("usage") or {}
    rec.update({
        "id": body.get("id"),
        "model_returned": body.get("model"),
        "elapsed_s": round(time.perf_counter() - t0, 2),
        "finish_reason": ch.get("finish_reason"),
        "content": (msg.get("content") or "")[:400],
        "reasoning_chars": len(msg.get("reasoning") or msg.get("reasoning_content") or ""),
        "usage": usage,
        "answer": None,
    })
    print(json.dumps({k: rec.get(k) for k in ("label", "http_status", "model_returned", "finish_reason", "content", "reasoning_chars", "elapsed_s", "usage")})[:1200], flush=True)
    return rec


results = []
results.append(call("hello_unset", [{"role": "user", "content": "Say hello in five characters."}], max_tokens=64))
results.append(call("math_unset_2plus2", [{"role": "user", "content": "What is 2+2? Answer with just the number."}], max_tokens=1024))
for eff in ("minimal", "low", "medium", "high", "xhigh"):
    results.append(call(f"math_{eff}", [{"role": "user", "content": "What is 2+2? Answer with just the number."}],
                        max_tokens=1024, reasoning={"effort": eff}))
results.append(call("math_ctk_off_only", [{"role": "user", "content": "What is 2+2? Answer with just the number."}],
                    max_tokens=1024, ctk={"enable_thinking": False}))
results.append(call("math_minimal_ctk_off", [{"role": "user", "content": "What is 2+2? Answer with just the number."}],
                    max_tokens=1024, reasoning={"effort": "minimal"}, ctk={"enable_thinking": False}))
results.append(call("math_minimal_cap64", [{"role": "user", "content": "What is 2+2? Answer with just the number."}],
                    max_tokens=64, reasoning={"effort": "minimal"}))
results.append(call("coding_minimal", [{"role": "user", "content": "Write a Python function fib(n) that returns the nth Fibonacci number. Output only a complete Python function, no prose."}],
                    max_tokens=1024, reasoning={"effort": "minimal"}))
results.append(call("batball_minimal", [{"role": "user", "content": "A bat and a ball cost $1.10 in total. The bat costs $1.00 more than the ball. How much does the ball cost?"}],
                    max_tokens=2048, reasoning={"effort": "minimal"}))
results.append(call("coding_unset", [{"role": "user", "content": "Write a Python function fib(n) that returns the nth Fibonacci number. Output only a complete Python function, no prose."}],
                    max_tokens=1024))
results.append(call("batball_unset", [{"role": "user", "content": "A bat and a ball cost $1.10 in total. The bat costs $1.00 more than the ball. How much does the ball cost?"}],
                    max_tokens=2048))

OUT.write_text(json.dumps(results, indent=2))
print("saved", OUT)
