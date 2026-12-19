#!/usr/bin/env python3
"""Decode speed on long replies, for the MTP on/off comparison (Ling's lesson: short smoke replies read low).

usage: speed.py <port> <out.json>
Three distinct prompts (prose, code, JSON), each asking for a long answer, so no prefix is shared.
Records decode tok/s, generated tokens and draft acceptance per prompt. Written 2026-12-18 for Mistral 5 Nano.
"""
import json, sys, time, urllib.request

port, out = sys.argv[1], sys.argv[2]
URL = f"http://127.0.0.1:{port}/v1/chat/completions"
PROMPTS = {
    "prose": "Write about 600 words explaining to a homeowner how a GFCI outlet works, why it trips, and how to tell a "
             "nuisance trip from a real fault. Plain prose, no headings.",
    "code": "Write a complete Python module (about 120 lines) implementing an LRU cache class with get, put, delete, "
            "a max size, hit and miss counters, and a short self-test under if __name__ == '__main__'. Code only.",
    "json": "Produce a JSON array of 25 objects describing made-up garden vegetables, each with name, days_to_harvest, "
            "spacing_inches, sun (full/partial), water (low/medium/high) and a one-sentence note. JSON only.",
}
rows = []
for name, text in PROMPTS.items():
    body = {"messages": [{"role": "user", "content": text}], "max_tokens": 12288}
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    t = time.time()
    try:
        with urllib.request.urlopen(req, timeout=1200) as r:
            d = json.load(r)
    except Exception as e:
        rows.append({"test": name, "error": repr(e)}); print(json.dumps(rows[-1]), flush=True); continue
    tm, m = d.get("timings", {}), d["choices"][0]["message"]
    row = {"test": name, "wall_s": round(time.time() - t, 1), "gen_tokens": tm.get("predicted_n"),
           "decode_tok_s": round(tm.get("predicted_per_second", 0), 2), "prompt_tokens": tm.get("prompt_n"),
           "draft_n": tm.get("draft_n"), "draft_accepted": tm.get("draft_n_accepted"),
           "reasoning_chars": len(m.get("reasoning_content") or ""), "answer_chars": len(m.get("content") or ""),
           "finish": d["choices"][0].get("finish_reason"), "answer_head": (m.get("content") or "")[:160]}
    rows.append(row); print(json.dumps(row), flush=True)
json.dump(rows, open(out, "w"), indent=1)
ok = [r for r in rows if "decode_tok_s" in r]
if ok:
    tot_t = sum(r["gen_tokens"] / r["decode_tok_s"] for r in ok if r["decode_tok_s"])
    print("overall decode tok/s:", round(sum(r["gen_tokens"] for r in ok) / tot_t, 2))
