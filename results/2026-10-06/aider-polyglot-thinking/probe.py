#!/usr/bin/env python3
"""Preflight one model on the :8080 router with THINKING ON, using the polyglot request body.

Loads the model (the router swaps it in), sends one short coding request, and reports load
time, decode rate, thinking length and whether a final answer came out. Exit 0 only if the
model both reasoned (reasoning_content non-empty) and produced content.

    probe.py <router-model-id> [max_tokens]
"""
import json
import sys
import time
import urllib.request

URL = "http://127.0.0.1:8080/v1/chat/completions"
model = sys.argv[1]
max_tokens = int(sys.argv[2]) if len(sys.argv) > 2 else 12288

body = {
    "model": model,
    "temperature": 0,
    "max_tokens": max_tokens,
    "messages": [{"role": "user", "content":
                  "Write a Python function `run_length(s: str) -> str` that run-length encodes "
                  "a string. Reply with only the code."}],
    "chat_template_kwargs": {"enable_thinking": True},
}

t0 = time.time()
try:
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    resp = json.load(urllib.request.urlopen(req, timeout=1800))
except Exception as exc:  # noqa: BLE001
    print(json.dumps({"model": model, "ok": False, "error": str(exc)[:300], "secs": round(time.time() - t0, 1)}))
    sys.exit(1)

msg = resp["choices"][0]["message"]
tim = resp.get("timings", {})
out = {
    "model": model,
    "wall_s": round(time.time() - t0, 1),
    "completion_tokens": resp.get("usage", {}).get("completion_tokens"),
    "reasoning_chars": len(msg.get("reasoning_content") or ""),
    "content_chars": len(msg.get("content") or ""),
    "gen_tok_s": round(tim.get("predicted_per_second", 0), 2),
    "prefill_tok_s": round(tim.get("prompt_per_second", 0), 2),
    "finish": resp["choices"][0].get("finish_reason"),
}
out["ok"] = bool(out["reasoning_chars"] and (msg.get("content") or "").strip())
print(json.dumps(out))
sys.exit(0 if out["ok"] else 1)
