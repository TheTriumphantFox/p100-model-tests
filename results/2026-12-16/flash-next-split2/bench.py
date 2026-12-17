#!/usr/bin/env python3
"""One start's measurements against any OpenAI-style server (llama.cpp or Strata), all timed from the stream.

usage: bench.py PORT LABEL [--checks]
  checks (with --checks): arith, code, tool call, vision, needle at ~60k
  short:  4 distinct prompts, 512 new tokens each
  agent:  the 23 coding-agent turns of ~/AI/Strata/tools/agent_turns_bench.py (2.5k to ~100k tokens, consecutive
          turns share their prefix as in a real session), 256 new tokens a turn, seed 1234
Sampling for every request: temperature 1.0, top-p 0.95, top-k 20, reasoning_effort "high" (Qwen4's template on llama.cpp takes only low, high, xhigh; high is Strata's default).
Rows go to results.jsonl beside this file. Written 2026-12-07 for the Strata 0.2.28 vs llama.cpp Qwen4 A/B.
"""
import base64, io, json, os, random, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
port, label = sys.argv[1], sys.argv[2]
CHECKS = "--checks" in sys.argv
URL = f"http://127.0.0.1:{port}/v1/chat/completions"
CAP = 1200
sys.path.insert(0, "/home/hm/AI/q4e-test/turns/Strata/tools")
import agent_turns_bench as atb  # noqa: E402  (turns() reads that checkout's own files; nothing is sent anywhere else)

model = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/models", timeout=30))["data"][0]["id"]


def stream(messages, max_tokens, tools=None, seed=1234, temp=1.0, effort="high"):
    body = {"model": model, "messages": messages, "max_tokens": max_tokens, "stream": True,
            "stream_options": {"include_usage": True}, "temperature": temp, **({"top_p": 0.95, "top_k": 20} if temp else {}),
            "seed": seed, "reasoning_effort": effort}
    if tools:
        body["tools"] = tools
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    t0 = time.time(); t_first = t_last = None; chunks = 0; usage = None
    content, reasoning, calls, finish = [], [], {}, None
    with urllib.request.urlopen(req, timeout=CAP) as r:
        for line in r:
            line = line.strip()
            if not line.startswith(b"data:") or line == b"data: [DONE]":
                continue
            d = json.loads(line[5:])
            if d.get("usage"):
                usage = d["usage"]
            for ch in d.get("choices", []):
                finish = ch.get("finish_reason") or finish
                de = ch.get("delta", {})
                got = False
                for k, dst in (("content", content), ("reasoning_content", reasoning), ("reasoning", reasoning)):
                    if de.get(k):
                        dst.append(de[k]); got = True
                for tc in de.get("tool_calls") or []:
                    c = calls.setdefault(tc.get("index", 0), {"name": "", "arguments": ""})
                    fn = tc.get("function", {})
                    c["name"] += fn.get("name") or ""; c["arguments"] += fn.get("arguments") or ""
                    got = True
                if got:
                    now = time.time(); t_first = t_first or now; t_last = now; chunks += 1
    ntok = (usage or {}).get("completion_tokens") or chunks
    ptok = (usage or {}).get("prompt_tokens")
    return {"prompt_tokens": ptok, "cached_tokens": ((usage or {}).get("prompt_tokens_details") or {}).get("cached_tokens"),
            "completion_tokens": ntok, "chunks": chunks, "wall_s": round(time.time() - t0, 2),
            "ttft_s": round(t_first - t0, 2) if t_first else None,
            "decode_tps": round((ntok - 1) / (t_last - t_first), 2) if (t_first and t_last and t_last > t_first and ntok > 1) else None,
            "finish": finish, "content": "".join(content), "reasoning_chars": len("".join(reasoning)),
            "tool_calls": [calls[k] for k in sorted(calls)]}


def record(kind, name, res, ok=None):
    row = {"label": label, "kind": kind, "name": name, "ok": ok, "time": time.strftime("%-I:%M:%S %p"),
           **{k: v for k, v in res.items() if k != "content"}, "answer": res.get("content", "")[:400]}
    print(json.dumps(row), flush=True)
    with open(os.path.join(HERE, "results.jsonl"), "a") as f:
        f.write(json.dumps(row) + "\n")


def safe(kind, name, fn, check=None):
    try:
        res = fn()
        record(kind, name, res, check(res) if check else None)
    except Exception as e:  # a failed request is a result, never a crash of the whole start
        record(kind, name, {"error": repr(e)}, False)


U = lambda text: [{"role": "user", "content": text}]

if CHECKS:
    safe("check", "arith", lambda: stream(U("What is 17 * 23? Reply with just the number."), 4096),
         lambda r: "391" in r["content"])
    safe("check", "code", lambda: stream(U("Write a Python function is_prime(n) that returns True for primes. Code only, no explanation."), 4096),
         lambda r: "def is_prime" in r["content"])
    tools = [{"type": "function", "function": {"name": "get_weather", "description": "Current weather for a city",
              "parameters": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]}}}]
    safe("check", "tool_call", lambda: stream(U("What's the weather in Springfield right now? Use the tool."), 4096, tools=tools),
         lambda r: bool(r["tool_calls"]) and r["tool_calls"][0]["name"] == "get_weather" and "springfield" in r["tool_calls"][0]["arguments"].lower())
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (384, 256), "white"); dr = ImageDraw.Draw(im)
    dr.ellipse((30, 60, 160, 190), fill="red")
    try:
        f = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSans-Bold.ttf", 90)
    except Exception:
        f = ImageFont.load_default()
    dr.text((210, 70), "47", fill="blue", font=f)
    buf = io.BytesIO(); im.save(buf, "PNG"); b64 = base64.b64encode(buf.getvalue()).decode()
    safe("check", "vision", lambda: stream([{"role": "user", "content": [
        {"type": "text", "text": "What shape is on the left, what colour is it, and what number is on the right? One short sentence."},
        {"type": "image_url", "image_url": {"url": "data:image/png;base64," + b64}}]}], 4096),
        lambda r: "47" in r["content"] and "red" in r["content"].lower() and "circle" in r["content"].lower())
    random.seed(7)
    words = "amber basil cedar delta ember fjord grove harbor island juniper kestrel lantern meadow nickel orchard pewter quarry raven".split()
    n = 60000 // 12
    lines = [f"Log {i}: the {random.choice(words)} crew moved {random.randint(10, 999)} crates past the {random.choice(words)} gate." for i in range(n)]
    lines.insert(int(n * 0.4), "Note: the vault code for the east wing is 6142.")
    safe("check", "needle_60k", lambda: stream(U("\n".join(lines) + "\n\nWhat is the vault code for the east wing? Reply with just the code."), 4096),
         lambda r: "6142" in r["content"])

SHORT = ["Explain in detail how a hash map handles collisions, with examples.",
         "Write a Python script that walks a directory tree and prints the ten largest files, with comments.",
         "Describe how a residential GFCI breaker detects a ground fault, step by step, for an apprentice electrician.",
         "Compare TCP and UDP for a multiplayer game server: latency, reliability, and what you would pick and why."]
for i, p in enumerate([] if "--tune" in sys.argv else SHORT):
    safe("short", f"short{i}", lambda p=p: stream(U(p), 512))


# 2026-12-15: greedy rounds, what the P100 engines' published numbers are measured on (temperature 0)
for i, p in enumerate(SHORT):
    safe("greedy", f"greedy{i}", lambda p=p: stream(U(p), 512, temp=0.0))
SRC = "\n".join(open("/home/hm/AI/q4e-test/turns/Strata/tools/agent_turns_bench.py").read().splitlines()[:170])
def edited(r):
    want = SRC.replace("wait_ready", "wait_until_ready").strip()
    got = r["content"].strip()
    if got.startswith("```"): got = got.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    import difflib
    r["edit_similarity"] = round(difflib.SequenceMatcher(None, want.splitlines(), got.splitlines(), autojunk=False).ratio(), 4)
    return r["edit_similarity"] > 0.98
for i in range(1 if "--tune" in sys.argv else 2):
    safe("edit", f"edit{i}", lambda i=i: stream(U(f"Request {i}. Rename wait_ready to wait_until_ready everywhere in this file. Return the complete file in one code block and nothing else.\n\n```python\n{SRC}\n```"), 6000, temp=0.0, effort="off"), edited)

if "--quick" in sys.argv:
    print("quick done"); sys.exit(0)
for tag, msgs in (atb.turns() if "--tune" not in sys.argv else list(atb.turns())[:8]):
    safe("agent", tag, lambda msgs=msgs: stream(msgs, 256, tools=atb.TOOLS))
print(f"{label} done {time.strftime('%-I:%M %p')}", flush=True)
