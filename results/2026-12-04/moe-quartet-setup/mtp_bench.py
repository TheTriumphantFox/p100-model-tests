#!/usr/bin/env python3
"""Longer-generation decode bench, for MTP on vs off on one llama-server.

usage: mtp_bench.py <port> <out.json> [--off] [--reps N]
--off sends a per-request draft limit of 0. On b12992 that is IGNORED (draft_n stayed nonzero,
2026-12-05), so "off" numbers need a server started without MTP; --off only labels the rows. Sampling is the server's default (the GGUF's).
Written 2026-12-05 for Ling-3.2-air's MTP head.
"""
import json, sys, time, urllib.request

port, out = sys.argv[1], sys.argv[2]
OFF = "--off" in sys.argv
REPS = int(sys.argv[sys.argv.index("--reps") + 1]) if "--reps" in sys.argv else 2
URL = f"http://127.0.0.1:{port}/v1/chat/completions"

PROMPTS = {
    "code": "Write a Python LRUCache class (get, put, capacity) using OrderedDict, with docstrings, "
            "then five pytest tests for it. Code only.",
    "prose": "Explain to a homeowner, in about 300 words, what a GFCI outlet does, where code requires one, "
             "and how to test it monthly.",
    "json": "Return a JSON array of 12 common houseplants. Each item: name, latin_name, light "
            "(low/medium/bright), water_days (integer), pet_safe (boolean). JSON only.",
}

rows = []
for rep in range(REPS):
    for name, text in PROMPTS.items():
        body = {"messages": [{"role": "user", "content": text}], "max_tokens": 1500}
        if OFF:
            body["speculative.n_max"] = 0
            body["speculative.draft.n_max"] = 0
        req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
        t = time.time()
        with urllib.request.urlopen(req, timeout=900) as r:
            d = json.load(r)
        tm = d.get("timings", {})
        m = d["choices"][0]["message"]
        row = {"prompt": name, "rep": rep, "mode": "off" if OFF else "on", "wall_s": round(time.time() - t, 1),
               "gen_tokens": tm.get("predicted_n"), "decode_tok_s": round(tm.get("predicted_per_second", 0), 1),
               "draft_n": tm.get("draft_n"), "draft_accepted": tm.get("draft_n_accepted"),
               "finish": d["choices"][0].get("finish_reason"),
               "reasoning_chars": len(m.get("reasoning_content") or ""),
               "answer_head": (m.get("content") or "")[:160]}
        print(json.dumps(row), flush=True)
        rows.append(row)

json.dump(rows, open(out, "w"), indent=1)
tok = sum(r["gen_tokens"] or 0 for r in rows)
sec = sum((r["gen_tokens"] or 0) / r["decode_tok_s"] for r in rows if r["decode_tok_s"])
dn = sum(r["draft_n"] or 0 for r in rows); da = sum(r["draft_accepted"] or 0 for r in rows)
print(f"{'OFF' if OFF else 'ON'}: {tok} tokens, overall decode {tok/sec:.1f} tok/s, "
      f"draft accepted {da}/{dn}" + (f" ({100*da/dn:.0f}%)" if dn else ""))
