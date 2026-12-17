#!/usr/bin/env python3
"""Prints the README's tables from results.jsonl (both full starts of each arm)."""
import json, collections, statistics as s
R = [json.loads(l) for l in open("results.jsonl")]
L = collections.OrderedDict()
for r in R:
    L.setdefault(r["label"], []).append(r)
A = collections.OrderedDict()
for l, rs in L.items():
    if sum(r["kind"] == "agent" for r in rs) == 23: A.setdefault(l.split("-")[0], []).append(rs)
f = lambda x: " / ".join(x)
print("| | short t=1.0 | greedy | edits | agent decode | agent wait for first token (sum) | agent wall | agent tokens out | reading tok/s |")
for a in "B M N K1 K2 Q".split():
    c = [[] for _ in range(8)]
    for rs in A[a]:
        k = lambda n: [r for r in rs if r["kind"] == n]
        g = k("agent"); t = sum(r["ttft_s"] for r in g); w = sum(r["wall_s"] for r in g); o = sum(r["completion_tokens"] for r in g)
        for i, v in enumerate([f"{s.mean(r['decode_tps'] for r in k('short')):.1f}", f"{s.mean(r['decode_tps'] for r in k('greedy')):.1f}",
                               f"{s.mean(r['decode_tps'] for r in k('edit')):.0f}", f"{o/(w-t):.1f}", f"{t:.0f} s", f"{w:.0f} s", str(o),
                               f"{sum(r['prompt_tokens']-(r['cached_tokens'] or 0) for r in g)/t:.0f}"]): c[i].append(v)
    print(f"| {a} | " + " | ".join(map(f, c)) + " |")
print("\nneedle first token / decode:", {l: (r["ttft_s"], r["decode_tps"]) for l, rs in L.items() for r in rs if r["name"] == "needle_60k"})
print("checks passed:", {l: sum(bool(r["ok"]) for r in rs if r["kind"] == "check") for l, rs in L.items() if any(r["kind"] == "check" for r in rs)})
