"""Output-quality checks per run (the tier changes summation order; its outputs can diverge from the split's).

    ~/AI/Strata/.venv/bin/python quality.py

Per run, from turns.jsonl (run_arm.py saves each reply's text, reasoning and tool calls):
- crawl turns (they offer tools): replies with at least one tool call whose arguments parse as JSON, replies with a
  tool call that does not parse, and replies with neither a tool call nor text;
- every turn: empty replies (no text, no tool call), finish reasons, and the repeated-4-gram share of text+reasoning
  (a degenerate loop shows up as a high share);
- side-by-side.txt: six fixed turns, the reply of every run, for reading.
"""
import json
import statistics as st
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
CRAWL = ("s1.", "s2.", "s3.")
SAMPLE = ("s1.2", "s2.4", "s3.6", "tokenizer-fr.3", "expert-cache.2")


def rep4(text):
    w = text.split()
    grams = [tuple(w[i:i + 4]) for i in range(len(w) - 3)]
    if not grams:
        return 0.0
    c = Counter(grams)
    return sum(n - 1 for n in c.values() if n > 1) / len(grams)


def check(d):
    rows = [json.loads(l) for l in open(d / "turns.jsonl")]
    if not any("content" in r for r in rows):
        return None
    out = Counter()
    reps = []
    for r in rows:
        if r["turn"] == "image":
            continue
        calls = r.get("tool_calls") or []
        text = (r.get("content") or "") + " " + (r.get("reasoning") or "")
        reps.append(rep4(text))
        out[f"finish {r.get('finish')}"] += 1
        if not calls and not (r.get("content") or "").strip():
            out["empty reply"] += 1
        if r["turn"].startswith(CRAWL):
            ok = bad = 0
            for c in calls:
                try:
                    json.loads((c.get("function") or {}).get("arguments") or "{}")
                    ok += 1
                except (ValueError, TypeError):
                    bad += 1
            out["crawl: valid tool call"] += ok > 0
            out["crawl: unparsable tool call"] += bad > 0
            out["crawl: text only"] += (not calls and bool((r.get("content") or "").strip()))
    out["turns"] = len(reps)
    out["rep4 mean %"] = round(100 * st.mean(reps), 1)
    out["rep4 max %"] = round(100 * max(reps), 1)
    return out


def main():
    runs = sorted(p for pre in ("B0", "B1m", "Tm") for p in HERE.glob(f"{pre}-r*") if (p / "turns.jsonl").exists())
    res = {p.name: check(p) for p in runs}
    keys = sorted({k for r in res.values() if r for k in r})
    print(f"{'':30s}" + "".join(f"{n:>9s}" for n in res))
    for k in keys:
        print(f"{k:30s}" + "".join(f"{(r or {}).get(k, 0)!s:>9s}" for r in res.values()))
    with open(HERE / "side-by-side.txt", "w") as f:
        for t in SAMPLE:
            f.write(f"\n{'=' * 100}\nTURN {t}\n")
            for p in runs:
                r = next((json.loads(l) for l in open(p / "turns.jsonl") if json.loads(l)["turn"] == t), None)
                if r is None:
                    continue
                calls = json.dumps(r.get("tool_calls"))[:600] if r.get("tool_calls") else ""
                f.write(f"\n--- {p.name} (finish {r.get('finish')}, {r.get('n')} tokens)\n"
                        f"[reasoning] {(r.get('reasoning') or '')[:700]}\n[text] {(r.get('content') or '')[:900]}\n"
                        f"[tool calls] {calls}\n")
    print(f"\nwrote {HERE / 'side-by-side.txt'}")


if __name__ == "__main__":
    main()
