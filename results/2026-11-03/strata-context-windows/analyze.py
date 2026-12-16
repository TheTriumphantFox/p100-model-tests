#!/usr/bin/env python3
"""Tables for REPORT.md from results.jsonl."""
import json, statistics as S, collections as C
R = [json.loads(l) for l in open("results.jsonl")]
print("bad events", [r for r in R if r.get("kind") in ("abort", "error", "stop", "note")])
D = [r for r in R if r.get("kind") == "depth"]; L = [r for r in R if r.get("kind") == "load"]
W = sorted({r["window"] for r in D}); 
print("\nLOAD"); 
for r in L: print(r["pass"], r["window"], "s", r["load_s"], "free", r["vram_free_loaded"], "slots", r["slots"], sum(map(int, r["slots"])), "ram", r["ram_avail_loaded"])
ALL = [s for r in D for s in r["samples"]]
print("\nsamples", len(ALL), "finish", C.Counter(s["finish"] for s in ALL), "completion", C.Counter(s["completion"] for s in ALL))
print("\nDECODE per depth: window -> p1/p2 medians, all-sample median, sd")
depths = sorted({r["depth"] for r in D})
for d in depths:
    row = []
    for w in W:
        rr = [r for r in D if r["window"] == w and r["depth"] == d]
        if not rr: continue
        v = [s["decode_tps"] for r in rr for s in r["samples"]]
        row.append(f"{w//1000}k: " + "/".join(str(r["median_decode_tps"]) for r in sorted(rr, key=lambda x: x["pass"])) + f" med {S.median(v):.1f}")
    print(d, " | ".join(row))
print("\nREAD tok/s for the increment (first sample); cold cost")
for w in W:
    for p in ("1", "2"):
        rr = sorted([r for r in D if r["window"] == w and r["pass"] == p], key=lambda x: x["depth"])
        reads = [(r["depth"], r["samples"][0]["read_n"], r["samples"][0]["read_ms"]) for r in rr]
        tot_n = sum(x[1] for x in reads); tot_ms = sum(x[2] for x in reads)
        print(w, p, "total read", tot_n, "in", round(tot_ms/1000), "s =", round(tot_n/tot_ms*1000), "tok/s;", [(d, round(n/ms*1000)) for d, n, ms in reads])
print("\nHIT and RAM per window")
for w in W:
    rr = [r for r in D if r["window"] == w]
    print(w, "hit med", S.median(s["hit"] for r in rr for s in r["samples"] if s["hit"]), "ram_min", min(s["ram_min"] for r in rr for s in r["samples"]), "swap_max", max(s["swap_max"] for r in rr for s in r["samples"]), "peak", max(s["peak_mib"][0] for r in rr for s in r["samples"]), max(s["peak_mib"][1] for r in rr for s in r["samples"]))
print("\nFILL (window-2048)")
for r in sorted(D, key=lambda x: (x["window"], x["pass"])):
    if r["depth"] > r["window"] - 4096: print(r["pass"], r["window"], r["depth"], r["median_decode_tps"], [s["prompt_tokens"] for s in r["samples"]][:1], [s["cached"] for s in r["samples"]], "read", r["samples"][0]["read_n"], round(r["samples"][0]["read_ms"]/1000), "s")
# depth-controlled window effect: same-depth windows vs the window size, by simple per-depth slope
print("\nslope tok/s per +10k window, per depth")
for d in depths:
    pts = [(r["window"], s["decode_tps"]) for r in D if r["depth"] == d for s in r["samples"]]
    if len({p[0] for p in pts}) < 3: continue
    mx = S.mean(p[0] for p in pts); my = S.mean(p[1] for p in pts)
    sl = sum((x-mx)*(y-my) for x, y in pts) / sum((x-mx)**2 for x, y in pts)
    print(d, round(sl*10000, 3), "n", len(pts), "sd", round(S.pstdev(p[1] for p in pts), 2))
