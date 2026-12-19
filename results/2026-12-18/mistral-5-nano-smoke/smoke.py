#!/usr/bin/env python3
"""Smoke test for one llama-server: answers, speed, tool call, vision, a needle at depth.

usage: smoke.py <port> <out.json> [--vision] [--depth TOKENS]
Each request has its own wall cap (CAP seconds). Results go to out.json and stdout.
Written 2026-12-04 for the MoE trio + Qwen4 setup; MAXTOK env added 2026-12-18 for Mistral 5 Nano.
"""
import base64, io, json, random, sys, time, urllib.request

port, out = sys.argv[1], sys.argv[2]
VISION = "--vision" in sys.argv
DEPTH = int(sys.argv[sys.argv.index("--depth") + 1]) if "--depth" in sys.argv else 32000
CAP = 900
MAXTOK = int(__import__("os").environ.get("MAXTOK", "8192"))
URL = f"http://127.0.0.1:{port}/v1/chat/completions"


def post(body, cap=CAP):
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    t = time.time()
    with urllib.request.urlopen(req, timeout=cap) as r:
        d = json.load(r)
    d["_wall"] = round(time.time() - t, 1)
    return d


def summary(name, d, ok):
    m = d["choices"][0]["message"]
    tm = d.get("timings", {})
    row = {
        "test": name, "ok": ok, "wall_s": d["_wall"],
        "prompt_tokens": tm.get("prompt_n"), "prefill_tok_s": round(tm.get("prompt_per_second", 0), 1),
        "gen_tokens": tm.get("predicted_n"), "decode_tok_s": round(tm.get("predicted_per_second", 0), 1),
        "draft_accepted": tm.get("draft_n_accepted"), "draft_n": tm.get("draft_n"),
        "reasoning_chars": len(m.get("reasoning_content") or ""),
        "answer": (m.get("content") or "")[:300],
        "tool_calls": m.get("tool_calls"),
        "finish": d["choices"][0].get("finish_reason"),
    }
    print(json.dumps(row), flush=True)
    return row


rows = []
def run(name, body, check):
    try:
        d = post(body)
        rows.append(summary(name, d, check(d["choices"][0]["message"])))
    except Exception as e:
        rows.append({"test": name, "ok": False, "error": repr(e)})
        print(json.dumps(rows[-1]), flush=True)


ans = lambda m: (m.get("content") or "")
run("arith", {"messages": [{"role": "user", "content": "What is 17 * 23? Reply with just the number."}],
              "max_tokens": MAXTOK}, lambda m: "391" in ans(m))
run("code", {"messages": [{"role": "user", "content":
             "Write a Python function is_prime(n) that returns True for primes. Code only, no explanation."}],
             "max_tokens": MAXTOK}, lambda m: "def is_prime" in ans(m))
tools = [{"type": "function", "function": {"name": "get_weather", "description": "Current weather for a city",
          "parameters": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]}}}]
run("tool_call", {"messages": [{"role": "user", "content": "What's the weather in Springfield right now? Use the tool."}],
                  "tools": tools, "max_tokens": MAXTOK},
    lambda m: bool(m.get("tool_calls")) and m["tool_calls"][0]["function"]["name"] == "get_weather"
    and "springfield" in m["tool_calls"][0]["function"]["arguments"].lower())

if VISION:
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (384, 256), "white"); dr = ImageDraw.Draw(im)
    dr.ellipse((30, 60, 160, 190), fill="red")
    try: f = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSans-Bold.ttf", 90)
    except Exception: f = ImageFont.load_default()
    dr.text((210, 70), "47", fill="blue", font=f)
    buf = io.BytesIO(); im.save(buf, "PNG"); b64 = base64.b64encode(buf.getvalue()).decode()
    run("vision", {"messages": [{"role": "user", "content": [
        {"type": "text", "text": "What shape is on the left, what colour is it, and what number is on the right? One short sentence."},
        {"type": "image_url", "image_url": {"url": "data:image/png;base64," + b64}}]}], "max_tokens": MAXTOK},
        lambda m: "47" in ans(m) and "red" in ans(m).lower() and "circle" in ans(m).lower())

# needle at depth: distinct filler sentences (~12 tokens each) so nothing repeats for the prefix cache
random.seed(7)
words = "amber basil cedar delta ember fjord grove harbor island juniper kestrel lantern meadow nickel orchard pewter quarry raven".split()
n = DEPTH // 12
lines = [f"Log {i}: the {random.choice(words)} crew moved {random.randint(10, 999)} crates past the {random.choice(words)} gate." for i in range(n)]
lines.insert(int(n * 0.4), "Note: the vault code for the east wing is 6142.")
run(f"needle_{DEPTH//1000}k", {"messages": [{"role": "user", "content": "\n".join(lines) +
    "\n\nWhat is the vault code for the east wing? Reply with just the code."}], "max_tokens": MAXTOK},
    lambda m: "6142" in ans(m))

json.dump(rows, open(out, "w"), indent=1)
print("PASS" if all(r.get("ok") for r in rows) else "SOME FAILED", sum(bool(r.get("ok")) for r in rows), "/", len(rows))
