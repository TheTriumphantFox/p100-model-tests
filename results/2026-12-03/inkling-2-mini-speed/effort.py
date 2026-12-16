#!/usr/bin/env python3
"""Step 2: does reasoning_effort reach the template, and what does it do to thinking tokens and time?
Usage: effort.py [port]   (server must be running). Writes effort.jsonl and prints a table."""
import json, sys, time, urllib.request, urllib.error
PORT = sys.argv[1] if len(sys.argv) > 1 else "8081"
URL = f"http://127.0.0.1:{PORT}/v1/chat/completions"
PROMPT = ("Write a bash function largest_files DIR N that prints the N largest regular files under DIR "
          "(recursively), skipping any .git directories, with sizes in human-readable form. "
          "Handle filenames with spaces and newlines. Reply with just the function and two lines on edge cases.")

def call(effort, max_tokens=6000):
    body = {"model": "inkling-2-mini", "messages": [{"role": "user", "content": PROMPT}],
            "max_tokens": max_tokens, "temperature": 1.0, "top_p": 1.0}
    if effort is not None:
        body["reasoning_effort"] = effort
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    t0 = time.time()
    try:
        r = json.load(urllib.request.urlopen(req, timeout=3600))
    except urllib.error.HTTPError as e:
        return {"effort": effort, "error": e.code, "body": e.read().decode()[:300]}
    m = r["choices"][0]["message"]; t = r.get("timings", {})
    return {"effort": effort, "wall_s": round(time.time() - t0, 1),
            "completion_tokens": r["usage"]["completion_tokens"],
            "reasoning_chars": len(m.get("reasoning_content") or ""), "answer_chars": len(m.get("content") or ""),
            "finish": r["choices"][0]["finish_reason"], "decode_tps": round(t.get("predicted_per_second", 0), 1),
            "answer": (m.get("content") or "")[:4000]}

out = open(__file__.rsplit("/", 1)[0] + "/effort.jsonl", "a")
probe = call("bogus", max_tokens=8)
print("bogus effort ->", probe.get("error"), probe.get("body", "")[:160] if "error" in probe else "ACCEPTED (field not reaching template?)")
out.write(json.dumps({"probe": probe}) + "\n")
for effort in ["low", "medium", "high"]:
    for rep in range(2):
        r = call(effort); r["rep"] = rep
        out.write(json.dumps(r) + "\n"); out.flush()
        print({k: r.get(k) for k in ("effort", "rep", "completion_tokens", "reasoning_chars", "answer_chars", "wall_s", "decode_tps", "finish", "error")}, flush=True)
