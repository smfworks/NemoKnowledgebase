#!/usr/bin/env python3
"""Launch Cold Iron for deepseek/deepseek-v4.1-flash-1214 on OpenRouter.

Thinking-off arm is reasoning.effort=none. Smoke 2026-12-14: content lands,
reasoning_tokens=0 on 2+2, a short coding prompt, and the bat-and-ball item.
Exact slug branch sits before the generic v4.1-flash branch. Do not add a
broader token.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("/home/mikesai1/workspace/smf-bench")
ENV = Path("/home/mikesai1/.hermes/.env")
TAG = "cal-dsv41-flash-1214-or-strict-v01-off"
MODEL = "deepseek/deepseek-v4.1-flash-1214"
ENDPOINT = "https://openrouter.ai/api/v1"
OUT = Path("/home/mikesai1/workspace/deepseek-v4.1-flash-1214-tests")


def load_key() -> str:
    for line in ENV.read_text().splitlines():
        s = line.strip()
        if s.startswith("OPENROUTER_API_KEY="):
            return s.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("OPENROUTER_API_KEY missing from ~/.hermes/.env")


def snapshot_usage(key: str, path: Path) -> None:
    req = urllib.request.Request(
        f"{ENDPOINT}/key",
        headers={"Authorization": f"Bearer {key}"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    body = data.get("data") or data
    payload = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "usage": body.get("usage"),
    }
    path.write_text(json.dumps(payload, indent=2) + "\n")
    print(f"usage_before={payload['usage']}", flush=True)


def main() -> None:
    key = load_key()
    os.environ["OPENROUTER_API_KEY"] = key
    os.environ["SMF_SERVE_RECIPE_ID"] = "OpenRouter-cloud"
    os.environ["SMF_REASONING_EFFORT"] = "none"
    os.chdir(ROOT)
    OUT.mkdir(exist_ok=True)
    snapshot_usage(key, OUT / f"{TAG}.usage_before.json")
    cmd = [
        sys.executable,
        "-u",
        str(ROOT / "run_stage1.py"),
        "--endpoint",
        ENDPOINT,
        "--model",
        MODEL,
        "--tag",
        TAG,
        "--core-profile",
        "strict_v01",
        "--thinking",
        "off",
        "--timeout",
        "600",
        "--api-key",
        key,
    ]
    os.execvp(cmd[0], cmd)


if __name__ == "__main__":
    main()
