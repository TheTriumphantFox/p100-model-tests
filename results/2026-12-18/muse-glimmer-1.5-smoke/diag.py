#!/usr/bin/env python3
"""Prompt-length sweep: does the model stay coherent past N tokens? usage: diag.py <port> <out.json>
Env: TARGETS (comma list, default 1000,2000,3000,8000), MAXTOK (default 600), VISION=1 adds the smoke picture test."""
import base64, io, json, os, random, sys, time, urllib.request
port, out = sys.argv[1], sys.argv[2]
URL = f"http://127.0.0.1:{port}/v1/chat/completions"
words = "amber basil cedar delta ember fjord grove harbor island juniper kestrel lantern meadow nickel orchard pewter quarry raven".split()
rows = []
for target in [int(x) for x in os.environ.get("TARGETS", "1000,2000,3000,8000").split(",")]:
    random.seed(target)
    n = int(target / 17)  # 2026-12-18: 2000 such lines came to 35,401 tokens (~17.7 each)
    lines = [f"Log {i}: the {random.choice(words)} crew moved {random.randint(10, 999)} crates past the {random.choice(words)} gate." for i in range(n)]
    lines.insert(n // 2, "Note: the vault code for the east wing is 6142.")
    body = {"messages": [{"role": "user", "content": "\n".join(lines) + "\n\nWhat is the vault code for the east wing? Reply with just the code."}],
            "max_tokens": int(os.environ.get("MAXTOK", "600")), "chat_template_kwargs": {}}
    t = time.time()
    try:
        req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
        d = json.load(urllib.request.urlopen(req, timeout=600))
        m = d["choices"][0]["message"]; tm = d.get("timings", {})
        row = {"target": target, "prompt_tokens": tm.get("prompt_n"), "prefill_tok_s": round(tm.get("prompt_per_second", 0), 1),
               "ok": "6142" in (m.get("content") or ""), "answer": (m.get("content") or "")[:120],
               "reasoning_head": (m.get("reasoning_content") or "")[:120]}
    except urllib.error.HTTPError as e:
        row = {"target": target, "ok": False, "error": f"HTTP {e.code}", "body": e.read().decode()[:200]}
    row["wall_s"] = round(time.time() - t, 1)
    rows.append(row); print(json.dumps(row), flush=True)
if os.environ.get("VISION") == "1":
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (384, 256), "white"); dr = ImageDraw.Draw(im)
    dr.ellipse((30, 60, 160, 190), fill="red")
    f = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSans-Bold.ttf", 90)
    dr.text((210, 70), "47", fill="blue", font=f)
    buf = io.BytesIO(); im.save(buf, "PNG"); b64 = base64.b64encode(buf.getvalue()).decode()
    body = {"messages": [{"role": "user", "content": [
        {"type": "text", "text": "What shape is on the left, what colour is it, and what number is on the right? One short sentence."},
        {"type": "image_url", "image_url": {"url": "data:image/png;base64," + b64}}]}], "max_tokens": 1500}
    t = time.time()
    try:
        d = json.load(urllib.request.urlopen(urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"}), timeout=600))
        m = d["choices"][0]["message"]; tm = d.get("timings", {})
        row = {"target": "vision", "prompt_tokens": tm.get("prompt_n"), "answer": (m.get("content") or "")[:200],
               "reasoning_head": (m.get("reasoning_content") or "")[:200]}
    except urllib.error.HTTPError as e:
        row = {"target": "vision", "error": f"HTTP {e.code}", "body": e.read().decode()[:200]}
    row["wall_s"] = round(time.time() - t, 1); rows.append(row); print(json.dumps(row), flush=True)
json.dump(rows, open(out, "w"), indent=1)
