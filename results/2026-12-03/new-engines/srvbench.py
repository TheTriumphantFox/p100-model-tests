#!/usr/bin/env python3
"""Server-level decode/prefill at depth, same for llama.cpp and Strata (OpenAI streaming API).
usage: srvbench.py PORT LABEL [depths_k...]   e.g. srvbench.py 8091 strata-2card 0 32 64
Filler is C/C++ source (filler.txt). Depth is approximate; the real prompt_tokens is recorded."""
import json, sys, time, urllib.request, os
port, label = sys.argv[1], sys.argv[2]
depths = [int(x) for x in sys.argv[3:]] or [0, 32, 64]
here = os.path.dirname(os.path.abspath(__file__))
filler = open(os.path.join(here, "filler.txt"), encoding="utf-8", errors="replace").read()
CH_PER_TOK = 3.2   # rough for code; the server's prompt_tokens is what gets reported
def run(depth_k, rep):
    text = filler[: int(depth_k * 1024 * CH_PER_TOK)] if depth_k else ""
    q = "Explain in detail, section by section, what the code above does." if text else "Explain in detail how a hash map handles collisions, with examples."
    body = {"model": "inkling-2-mini", "stream": True, "stream_options": {"include_usage": True},
            "messages": [{"role": "user", "content": (text + "\n\n" + q) if text else q}],
            "max_tokens": 512, "temperature": 1.0, "top_p": 1.0}
    req = urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    t0 = time.time(); t_first = t_last = None; n_chunks = 0; usage = None
    with urllib.request.urlopen(req, timeout=7200) as r:
        for line in r:
            line = line.strip()
            if not line.startswith(b"data:") or line == b"data: [DONE]":
                continue
            d = json.loads(line[5:])
            if d.get("usage"): usage = d["usage"]
            for ch in d.get("choices", []):
                delta = ch.get("delta", {})
                if delta.get("content") or delta.get("reasoning_content") or delta.get("reasoning"):
                    now = time.time(); t_first = t_first or now; t_last = now; n_chunks += 1
    ntok = (usage or {}).get("completion_tokens") or n_chunks
    ptok = (usage or {}).get("prompt_tokens")
    res = {"label": label, "depth_k": depth_k, "rep": rep, "prompt_tokens": ptok, "completion_tokens": ntok, "chunks": n_chunks,
           "ttft_s": round(t_first - t0, 2) if t_first else None,
           "prefill_tps": round(ptok / (t_first - t0), 1) if (ptok and t_first) else None,
           "decode_tps": round((ntok - 1) / (t_last - t_first), 2) if (t_first and t_last and t_last > t_first) else None,
           "time": time.strftime("%-I:%M %p")}
    print(json.dumps(res), flush=True)
    with open(os.path.join(here, "srvbench.jsonl"), "a") as f: f.write(json.dumps(res) + "\n")
for dk in depths:
    for rep in range(2):
        run(dk, rep)
