#!/usr/bin/env python3
"""Stream one local llama.cpp chat completion. Not the OpenRouter script.

Reads prompt.txt from OUT_DIR. ARM is off or on.
off sends chat_template_kwargs.enable_thinking false.
on sends chat_template_kwargs.enable_thinking true and does not send reasoning_effort.
"""
import json
import os
import time
import urllib.request
from pathlib import Path

out_dir = Path(os.environ["OUT_DIR"]).resolve()
arm = os.environ["ARM"]
prompt = (out_dir / "prompt.txt").read_text()
url = os.environ.get("SERVE_URL", "http://100.124.193.49:8080/v1/chat/completions")

if arm == "off":
    ctk = {"enable_thinking": False}
elif arm == "on":
    ctk = {"enable_thinking": True}
else:
    raise SystemExit(f"ARM must be off or on, got {arm}")

payload = {
    "model": "Qwen4-35B-A3B",
    "messages": [{"role": "user", "content": prompt}],
    "max_tokens": int(os.environ.get("MAX_TOKENS", "32768")),
    "temperature": 1.0,
    "top_p": 0.95,
    "top_k": 20,
    "min_p": 0.0,
    "seed": int(os.environ.get("SEED", "20261206")),
    "stream": True,
    "stream_options": {"include_usage": True},
    "chat_template_kwargs": ctk,
}
(out_dir / "request.json").write_text(json.dumps(payload, indent=2) + "\n")

t0 = time.perf_counter()
first_byte = None
content_parts, reasoning_parts = [], []
usage = timings = finish_reason = model_returned = gen_id = http_status = err = None
fingerprint = None

req = urllib.request.Request(
    url,
    data=json.dumps(payload).encode(),
    headers={"Content-Type": "application/json", "Accept": "text/event-stream"},
    method="POST",
)

try:
    with urllib.request.urlopen(req, timeout=int(os.environ.get("TIMEOUT_S", "1800"))) as r:
        http_status = r.status
        buf = b""
        while True:
            chunk = r.read(4096)
            if not chunk:
                break
            if first_byte is None:
                first_byte = time.perf_counter() - t0
            buf += chunk
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                line = line.strip()
                if not line or not line.startswith(b"data:"):
                    continue
                data = line[5:].strip()
                if data == b"[DONE]":
                    buf = b""
                    break
                try:
                    obj = json.loads(data.decode())
                except json.JSONDecodeError:
                    continue
                gen_id = obj.get("id") or gen_id
                model_returned = obj.get("model") or model_returned
                fingerprint = obj.get("system_fingerprint") or fingerprint
                if obj.get("usage"):
                    usage = obj["usage"]
                if obj.get("timings"):
                    timings = obj["timings"]
                if obj.get("error") and not err:
                    err = obj["error"]
                chs = obj.get("choices") or []
                if not chs:
                    continue
                ch = chs[0]
                finish_reason = ch.get("finish_reason") or finish_reason
                delta = ch.get("delta") or {}
                piece = delta.get("reasoning") or delta.get("reasoning_content")
                if piece:
                    reasoning_parts.append(piece)
                if delta.get("content"):
                    content_parts.append(delta["content"])
                n = len(content_parts) + len(reasoning_parts)
                if n and n % 20 == 0:
                    (out_dir / "content.md").write_text("".join(content_parts))
                    (out_dir / "reasoning.md").write_text("".join(reasoning_parts))
except Exception as e:
    err = {"type": type(e).__name__, "str": str(e)}
    if hasattr(e, "read"):
        try:
            err["body"] = e.read().decode()[:8000]
        except Exception:
            pass
    if hasattr(e, "code"):
        http_status = e.code

content = "".join(content_parts)
reasoning = "".join(reasoning_parts)
(out_dir / "content.md").write_text(content)
(out_dir / "reasoning.md").write_text(reasoning)
meta = {
    "arm": arm,
    "model_requested": payload["model"],
    "url": url,
    "http_status": http_status,
    "elapsed_s": time.perf_counter() - t0,
    "first_byte_s": first_byte,
    "error": err,
    "usage": usage,
    "timings": timings,
    "id": gen_id,
    "model_returned": model_returned,
    "system_fingerprint": fingerprint,
    "finish_reason": finish_reason,
    "content_chars": len(content),
    "reasoning_chars": len(reasoning),
    "stream": True,
    "chat_template_kwargs": ctk,
    "reasoning_effort_sent": None,
    "temperature": payload["temperature"],
    "top_p": payload["top_p"],
    "top_k": payload["top_k"],
    "min_p": payload["min_p"],
    "seed": payload["seed"],
    "max_tokens": payload["max_tokens"],
    "prompt_bytes": len(prompt.encode()),
}
(out_dir / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")
print(json.dumps(meta, indent=2)[:4000])
if not content and not reasoning:
    raise SystemExit(1)
