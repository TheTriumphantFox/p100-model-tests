#!/usr/bin/env python3
"""Ling-3.2-air loop + speed check against one llama-server (2026-12-08).

Tests, each request with a fresh nonce so the prompt cache can't help:
  aime     AIME 2025 I #5 (answer 279), thinking on, max_tokens 16384. Issue #33079's tester saw the
           unfixed build loop to the cap on this one and the fixed one answer in ~4.2k tokens.
  longdoc  ~20k tokens of Strata's DETAILS.md, then a 10-bullet summary, thinking on, max_tokens 6144.
  short    a 600-word story, thinking off, max_tokens 900: decode speed near the start of the context.
Sampling is left to the server (the GGUF's temp 1.0, top-k 20, top-p 0.95).
Loop measure: share of 8-word sequences in the whole output (thinking + answer) that repeat an earlier one,
the same measure the issue's tester used (unfixed coding runs 69-84 %, fixed <= 1 %).
Writes one JSON line per request to results.jsonl and prints a line per request.
"""
import argparse, json, re, time, urllib.request, uuid, os, sys

AIME = ("There are 8! = 40320 eight-digit positive integers that use each of the digits 1, 2, 3, 4, 5, 6, 7, 8 "
        "exactly once. Let N be the number of these integers that are divisible by 22. Find the difference "
        "between N and 2025. Put the final answer in \\boxed{}.")
HERE = os.path.dirname(os.path.abspath(__file__))

def rep_share(text, n=8):
    w = re.findall(r"\S+", text)
    grams = [" ".join(w[i:i + n]) for i in range(len(w) - n + 1)]
    return 0.0 if not grams else (len(grams) - len(set(grams))) / len(grams)

def ask(port, messages, max_tokens, thinking):
    body = {"messages": messages, "max_tokens": max_tokens, "stream": False,
            "chat_template_kwargs": {"enable_thinking": thinking}}
    req = urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=7200) as r:
        d = json.load(r)
    return d, time.time() - t0

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8086)
    ap.add_argument("--label", required=True)
    ap.add_argument("--tests", default="short,short,aime,aime,longdoc")
    a = ap.parse_args()
    doc = open(os.path.join(HERE, "longdoc.md")).read()
    out = open(os.path.join(HERE, "results.jsonl"), "a")
    for test in a.tests.split(","):
        nonce = f"[run {uuid.uuid4().hex[:12]}]"
        if test == "aime":
            msgs, mt, th = [{"role": "user", "content": f"{nonce}\n{AIME}"}], 16384, True
        elif test == "longdoc":
            msgs = [{"role": "user", "content": f"{nonce}\nHere is a software manual.\n\n<document>\n{doc}\n</document>\n\n"
                     "Summarize the main topics of this document in exactly 10 bullet points, one sentence each."}]
            mt, th = 6144, True
        else:
            msgs, mt, th = [{"role": "user", "content": f"{nonce}\nWrite a 600-word story about a lighthouse keeper who finds a clock in the sea."}], 900, False
        try:
            d, wall = ask(a.port, msgs, mt, th)
        except Exception as e:
            print(f"{a.label} {test}: ERROR {e}", flush=True); continue
        m = d["choices"][0]["message"]; fin = d["choices"][0].get("finish_reason")
        think, ans = m.get("reasoning_content") or "", m.get("content") or ""
        t = d.get("timings", {}); u = d.get("usage", {})
        rec = {"label": a.label, "test": test, "finish": fin, "prompt_tokens": u.get("prompt_tokens"),
               "completion_tokens": u.get("completion_tokens"), "wall_s": round(wall, 1),
               "decode_tps": round(t.get("predicted_per_second", 0), 2), "prompt_tps": round(t.get("prompt_per_second", 0), 1),
               "repeat_share": round(rep_share(think + "\n" + ans), 3),
               "correct": ("279" in ans) if test == "aime" else None,
               "answer_tail": ans[-300:], "time": time.strftime("%Y-%m-%d %H:%M:%S")}
        os.makedirs(os.path.join(HERE, "outputs"), exist_ok=True)
        with open(os.path.join(HERE, "outputs", f"{a.label}-{test}-{time.strftime('%H%M%S')}.txt"), "w") as fo:
            fo.write(f"=== THINKING ===\n{think}\n\n=== ANSWER ===\n{ans}\n")
        out.write(json.dumps(rec) + "\n"); out.flush()
        print(f"{a.label} {test}: finish={fin} tokens={rec['completion_tokens']} repeat={rec['repeat_share']:.1%} "
              f"decode={rec['decode_tps']} prompt={rec['prompt_tps']} correct={rec['correct']} wall={rec['wall_s']}s", flush=True)

if __name__ == "__main__":
    main()
