#!/usr/bin/env python3
"""Stream a local OpenAI-compatible chat completion into a workspace directory.

Usage:
  OUT_DIR must contain prompt.txt.
  ENDPOINT=http://10.0.0.19:8888/v1 MODEL=NemoChonk-Nano python3 stream_local_oneshot.py
"""
import json
import os
import signal
import time
import urllib.request
from pathlib import Path

out_dir = Path(os.environ.get("OUT_DIR", ".")).resolve()
model = os.environ.get("MODEL", "NemoChonk-Nano")
endpoint = os.environ.get("ENDPOINT", "http://10.0.0.19:8888/v1")
title = os.environ.get("X_TITLE", f"Local one-shot {out_dir.name}")

prompt = (out_dir / "prompt.txt").read_text()
messages = [{"role": "user", "content": prompt}]

payload = {
    "model": model,
    "messages": messages,
    "max_tokens": int(os.environ.get("MAX_TOKENS", "32768")),
    "temperature": float(os.environ.get("TEMPERATURE", "0.7")),
    "stream": True,
    "chat_template_kwargs": {"enable_thinking": False},
}

req = urllib.request.Request(
    f"{endpoint}/chat/completions",
    data=json.dumps(payload).encode(),
    headers={
        "Content-Type": "application/json",
        "Accept": "text/event-stream",
    },
    method="POST",
)

t0 = time.perf_counter()
content_parts, reasoning_parts = [], []
usage = finish_reason = model_returned = gen_id = http_status = err = None
last_flush = 0.0


def flush(progress=False):
    content = "".join(content_parts)
    reasoning = "".join(reasoning_parts)
    (out_dir / "content.md").write_text(content)
    if reasoning:
        (out_dir / "reasoning.md").write_text(reasoning)
    prog = {
        "model_requested": model,
        "http_status": http_status,
        "elapsed_s": time.perf_counter() - t0,
        "id": gen_id,
        "model_returned": model_returned,
        "finish_reason": finish_reason,
        "content_chars": len(content),
        "reasoning_chars": len(reasoning),
        "progress": progress,
    }
    (out_dir / "progress.json").write_text(json.dumps(prog, indent=2))
    return content, reasoning


def _on_signal(signum, _frame):
    global err
    err = {"type": "Signal", "str": f"signum={signum}"}
    content, reasoning = flush(progress=False)
    meta = {
        "model_requested": model,
        "http_status": http_status,
        "elapsed_s": time.perf_counter() - t0,
        "error": err,
        "usage": usage,
        "id": gen_id,
        "model_returned": model_returned,
        "finish_reason": finish_reason,
        "content_chars": len(content),
        "reasoning_chars": len(reasoning),
        "killed": True,
    }
    (out_dir / "meta.json").write_text(json.dumps(meta, indent=2))
    raise SystemExit(128 + signum)


signal.signal(signal.SIGTERM, _on_signal)
signal.signal(signal.SIGINT, _on_signal)

try:
    with urllib.request.urlopen(req, timeout=int(os.environ.get("TIMEOUT_S", "1800"))) as r:
        http_status = r.status
        buf = b""
        while True:
            chunk = r.read(4096)
            if not chunk:
                break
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
                if obj.get("usage"):
                    usage = obj["usage"]
                chs = obj.get("choices") or []
                if not chs:
                    continue
                ch = chs[0]
                finish_reason = ch.get("finish_reason") or finish_reason
                delta = ch.get("delta") or {}
                if delta.get("content"):
                    content_parts.append(delta["content"])
                if delta.get("reasoning") or delta.get("reasoning_content"):
                    reasoning_parts.append(
                        delta.get("reasoning") or delta.get("reasoning_content")
                    )
                now = time.perf_counter()
                if now - last_flush >= 5.0:
                    flush(progress=True)
                    last_flush = now
except Exception as e:
    err = {"type": type(e).__name__, "str": str(e)}
    if hasattr(e, "read"):
        try:
            err["body"] = e.read().decode()[:8000]
        except Exception:
            pass
    if hasattr(e, "code"):
        http_status = e.code

content, reasoning = flush(progress=False)
meta = {
    "model_requested": model,
    "http_status": http_status,
    "elapsed_s": time.perf_counter() - t0,
    "error": err,
    "usage": usage,
    "id": gen_id,
    "model_returned": model_returned,
    "finish_reason": finish_reason,
    "content_chars": len(content),
    "reasoning_chars": len(reasoning),
}
(out_dir / "meta.json").write_text(json.dumps(meta, indent=2))
print(json.dumps(meta, indent=2)[:2500])
if not content:
    raise SystemExit(1)
