#!/usr/bin/env python3
"""Compare Flash-Next A/B arms in ab/: per arm and workload (crawl = tool turns from crawl_turns, agent = the 23-turn bench)."""
import json, statistics as st, sys
from pathlib import Path
AB = Path(__file__).resolve().parent / "ab"
arms = sorted(p.name for p in AB.iterdir() if (p / "turns.jsonl").exists())
print(f"{'arm':8s} {'work':6s} {'turns':>5s} {'decode':>7s} {'prompt t/s':>10s} {'wall s':>7s} {'tools':>5s} {'len':>4s} {'stop':>4s} {'empty':>5s}")
for a in arms:
    rows = [json.loads(l) for l in open(AB / a / "turns.jsonl")]
    for work in ("crawl", "agent"):
        rs = [r for r in rows if bool(__import__("re").match(r"^(s2|s1|s3)\.\d+$", str(r["turn"]))) == (work == "crawl")]
        if not rs: continue
        dec = [r["decode"] for r in rs if r.get("decode")]
        pr = [r["prompt"] for r in rs if r.get("prompt")]
        fin = [r["finish"] for r in rs]
        empty = sum(1 for r in rs if not (r.get("content") or r.get("tool_calls") or r.get("reasoning")))
        print(f"{a:8s} {work:6s} {len(rs):5d} {st.mean(dec):7.2f} {st.mean(pr) if pr else 0:10.1f} {sum(r['wall_s'] for r in rs):7.0f} "
              f"{fin.count('tool_calls'):5d} {fin.count('length'):4d} {fin.count('stop'):4d} {empty:5d}")
