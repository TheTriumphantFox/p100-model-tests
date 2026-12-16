#!/usr/bin/env python3
"""Ask a few fixed questions and save the replies, to read for garbage output."""
import json, sys, urllib.request, time
PORT = sys.argv[1]; OUT = sys.argv[2]
Q = ["What is 17 * 23? Answer with the number and one line of working.",
     "Write a Python function that returns the n-th Fibonacci number iteratively.",
     "In two sentences, why does a GFCI outlet trip?",
     "List the planets of the solar system in order from the sun."]
res = []
for q in Q:
    body = {"messages": [{"role": "user", "content": q}], "max_tokens": 1500,
            "temperature": 1.0, "top_p": 1.0, "top_k": 0, "min_p": 0.0}
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions",
        data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    t = time.time()
    with urllib.request.urlopen(req, timeout=900) as r: d = json.loads(r.read())
    m = d["choices"][0]["message"]
    res.append({"q": q, "content": m.get("content"), "reasoning": m.get("reasoning_content"),
                "timings": d.get("timings"), "wall": round(time.time() - t, 1)})
    print(f"--- {q}\n{(m.get('content') or '')[:600]}\n  [{d.get('timings',{}).get('predicted_per_second',0):.1f} tok/s]", flush=True)
json.dump(res, open(OUT, "w"), indent=1)
