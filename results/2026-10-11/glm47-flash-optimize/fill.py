#!/usr/bin/env python3
"""Fill the :8085 server's context to a target depth and record the VRAM peak.

    fill.py <label> <target_tokens> [n_predict]

Builds a fresh random-word prompt (so the prefix cache can't help), trims it to
target_tokens with /tokenize, sends it through /completion and samples
nvidia-smi every 0.5 s while it runs. Prints prefill and decode speed plus the
peak used / minimum free MiB per card, and appends a JSON line to fill.jsonl.
"""
import json, random, string, subprocess, sys, threading, time, urllib.request

BASE = "http://127.0.0.1:8085"
TAIL = "\n\nIgnore the noise above. Count from 1 to 200, one number per line.\n1\n2\n3"


def post(path, payload, timeout=3600):
    req = urllib.request.Request(BASE + path, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def gpu_mem():
    out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,memory.total",
                          "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout
    return [tuple(int(x) for x in line.split(",")) for line in out.strip().splitlines()]


label, target = sys.argv[1], int(sys.argv[2])
n_predict = int(sys.argv[3]) if len(sys.argv) > 3 else 128

words = ' '.join(''.join(random.choice(string.ascii_lowercase) for _ in range(random.randint(3, 8)))
                 for _ in range(int(target * 0.6)))
toks = post("/tokenize", {"content": words})["tokens"]
tail = post("/tokenize", {"content": TAIL})["tokens"]
body = toks[: max(0, target - len(tail) - n_predict - 8)]
prompt = post("/detokenize", {"tokens": body})["content"] + TAIL

peak = [0] * len(gpu_mem())
total = [t for _, t in gpu_mem()]
done = threading.Event()


def sampler():
    while not done.is_set():
        for i, (u, _) in enumerate(gpu_mem()):
            peak[i] = max(peak[i], u)
        time.sleep(0.5)


th = threading.Thread(target=sampler, daemon=True)
th.start()
t0 = time.time()
r = post("/completion", {"prompt": prompt, "n_predict": n_predict, "temperature": 0,
                          "cache_prompt": False})
done.set(); th.join()
t = r["timings"]
res = {"label": label, "depth": t["prompt_n"], "prefill_tps": round(t["prompt_per_second"], 1),
       "decode_tps": round(t["predicted_per_second"], 2), "n_gen": t["predicted_n"],
       "peak_mib": peak, "min_free_mib": [tt - p for tt, p in zip(total, peak)],
       "wall_s": round(time.time() - t0, 1)}
print(json.dumps(res), flush=True)
with open("fill.jsonl", "a") as f:
    f.write(json.dumps(res) + "\n")
