#!/usr/bin/env python3
"""Hopping between chats, then two chats at once.
usage: hop.py PORT LABEL [ignored]   (run.sh calls it when BENCH=hop.py). Rows go to hop.jsonl.
A1, B1 = two new chats (about 33k and 25k tokens of real source); A2, B2, A3 = follow-ups in each, hopping;
then A4 and B3 are sent at the same moment. temperature 0, effort low. Written 2026-12-15."""
import json, os, sys, threading, time, urllib.request
port, label = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__)); S = "/home/hm/AI/q4e-test/turns/Strata/"
URL = f"http://127.0.0.1:{port}/v1/chat/completions"
model = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/models", timeout=30))["data"][0]["id"]
lock = threading.Lock()

def turn(chat, name, question, n=200):
    chat.append({"role": "user", "content": question})
    body = {"model": model, "messages": chat, "max_tokens": n, "stream": True, "stream_options": {"include_usage": True},
            "temperature": 0, "reasoning_effort": "off"}
    t0 = time.time(); first = last = None; text = []; u = {}; row = {"label": label, "name": name}
    try:
        req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=900) as r:
            for line in r:
                line = line.strip()
                if not line.startswith(b"data:") or line.endswith(b"[DONE]"): continue
                d = json.loads(line[5:]); u = d.get("usage") or u
                for c in d.get("choices", []):
                    x = c.get("delta", {}); g = x.get("content") or x.get("reasoning_content")
                    if g:
                        last = time.time(); first = first or last
                        if x.get("content"): text.append(x["content"])
        row.update(prompt=u.get("prompt_tokens"), cached=(u.get("prompt_tokens_details") or {}).get("cached_tokens"),
                   out=u.get("completion_tokens"), ttft=round(first - t0, 2), wall=round(time.time() - t0, 2),
                   tps=round((u["completion_tokens"] - 1) / (last - first), 1) if last > first else None)
    except Exception as e:
        row["error"] = repr(e)
    chat.append({"role": "assistant", "content": "".join(text)}); row["answer"] = "".join(text)[:200]
    with lock:
        print(json.dumps(row), flush=True); open(os.path.join(HERE, "hop.jsonl"), "a").write(json.dumps(row) + "\n")

A, B = [], []
fa = open(S + "src/kernels/cuda/fused_gr.cu").read()[:100000]; fb = open(S + "setup.py").read()[:90000]
turn(A, "A1 new", fa + "\n\nWhat does this file do? Two sentences.")
turn(B, "B1 new", fb + "\n\nWhat does this file do? Two sentences.")
turn(A, "A2 back to A", "Name three functions defined in it.")
turn(B, "B2 back to B", "Name three functions defined in it.")
turn(A, "A3 back to A", "Which of those is the longest? One sentence.")
ts = [threading.Thread(target=turn, args=(A, "A4 both at once", "Explain the first of those functions in a paragraph.")),
      threading.Thread(target=turn, args=(B, "B3 both at once", "Explain the first of those functions in a paragraph."))]
[t.start() for t in ts]; [t.join() for t in ts]
