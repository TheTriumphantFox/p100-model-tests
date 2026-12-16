#!/usr/bin/env python3
"""Ling 3.0 Flash IQ3_M on the :8081 router: MTP on vs off, short prompts in the 128k window.
The ~126k-token fill test is opt-in with DEEP=1 (the user dropped it from the 2026-10-29 run).

For each preset: load it (unloading the other), run three short prompts (thinking off, 512 tokens
each), then one ~126k-token prompt that fills the 128k window and asks for a long answer. Both
presets get byte-identical prompts. Each preset is its own process, so nothing is prefix-cached
across them; the short prompts and the long one share no prefix within a preset either.
Results go to results.jsonl next to this file, one line per request, printed as they land.
"""
import glob, json, os, re, subprocess, sys, time, urllib.request

ROUTER = "http://127.0.0.1:8081"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results.jsonl")
PRESETS = sys.argv[1:] or ["ling-3.0-flash-iq3_m", "ling-3.0-flash-iq3_m-nomtp"]
DEEP_TOKENS = 126_000   # 131072 window - 512 generated - template/headroom
GEN = 512
DEEP = os.environ.get("DEEP") == "1"

SHORT = [
    ("code", "Write a Python module implementing an LRU cache class with get/put, a TTL option, "
             "type hints, docstrings and a small pytest test suite."),
    ("prose", "Explain how TCP congestion control works, covering slow start, congestion avoidance, "
              "fast retransmit and fast recovery, in about 450 words."),
    ("list", "List 40 practical tips for maintaining a home electrical panel safely, one sentence each, numbered."),
]
DEEP_ASK = ("\n\n=== END OF SOURCE ===\n\nAbove are several Python standard-library modules. Write a detailed "
            "overview, at least 450 words, of what the FIRST module in the dump does and how its main "
            "functions fit together.")


def post(path, body, timeout):
    req = urllib.request.Request(ROUTER + path, json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def get(url, timeout=10):
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return json.load(r)


def status():
    return {m["id"]: m["status"]["value"] for m in get(ROUTER + "/v1/models")["data"]}


def load(preset):
    for mid, st in status().items():
        if mid != preset and st != "unloaded":
            post("/models/unload", {"model": mid}, 60)
    while any(st != "unloaded" for mid, st in status().items() if mid != preset):
        time.sleep(2)
    t0 = time.time()
    if status()[preset] != "loaded":
        post("/models/load", {"model": preset}, 30)
    while (st := status()[preset]) != "loaded":
        if st in ("unloaded", "failed") and time.time() - t0 > 10:
            sys.exit(f"{preset} failed to load")
        time.sleep(2)
    return time.time() - t0


def child_port():
    ps = subprocess.run(["ps", "-eo", "comm=,args="], capture_output=True, text=True).stdout
    for line in ps.splitlines():
        if line.startswith("llama-server") and "--models-dir" not in line and "ling-3.0" in line:
            return re.search(r"--port[ =](\d+)", line).group(1)


def deep_prompt():
    """Concatenate stdlib sources, then trim to DEEP_TOKENS by the model's own tokenizer."""
    files = sorted(glob.glob("/usr/lib/python3.14/*.py"))
    text, n = "", 0
    for f in files:
        try:
            src = open(f, encoding="utf-8").read()
        except (UnicodeDecodeError, OSError):
            continue
        text += f"\n\n=== FILE {os.path.basename(f)} ===\n{src}"
        if len(text) > DEEP_TOKENS * 4.2:
            break
    port = child_port()
    toks = get_tokens(port, text)
    if len(toks) < DEEP_TOKENS:
        sys.exit(f"source dump too short: {len(toks)} tokens")
    trimmed = detok(port, toks[:DEEP_TOKENS])
    return trimmed + DEEP_ASK


def get_tokens(port, text):
    req = urllib.request.Request(f"http://127.0.0.1:{port}/tokenize",
                                 json.dumps({"content": text}).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.load(r)["tokens"]


def detok(port, toks):
    req = urllib.request.Request(f"http://127.0.0.1:{port}/detokenize",
                                 json.dumps({"tokens": toks}).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.load(r)["content"]


def run(preset, label, content, timeout):
    body = {"model": preset, "messages": [{"role": "user", "content": content}],
            "max_tokens": GEN, "seed": 7, "chat_template_kwargs": {"enable_thinking": False}}
    t0 = time.time()
    d = post("/v1/chat/completions", body, timeout)
    t = d["timings"]
    gpu = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                         capture_output=True, text=True).stdout.split()
    rec = {"preset": preset, "test": label, "prompt_n": t["prompt_n"], "cache_n": t.get("cache_n"),
           "prefill_tps": round(t["prompt_per_second"], 2), "gen_n": t["predicted_n"],
           "decode_tps": round(t["predicted_per_second"], 2), "draft_n": t.get("draft_n"),
           "draft_accepted": t.get("draft_n_accepted"), "wall_s": round(time.time() - t0, 1),
           "gpu_mib": gpu, "finish": d["choices"][0]["finish_reason"]}
    print(json.dumps(rec), flush=True)
    with open(OUT, "a") as f:
        f.write(json.dumps(rec) + "\n")


deep = None
for preset in PRESETS:
    secs = load(preset)
    print(json.dumps({"preset": preset, "event": "loaded", "load_s": round(secs, 1)}), flush=True)
    for label, prompt in SHORT:
        run(preset, f"short-{label}", prompt, 900)
    if DEEP:
        if deep is None:
            deep = deep_prompt()
        run(preset, "deep-126k", deep, 5400)
print(json.dumps({"event": "done"}), flush=True)
