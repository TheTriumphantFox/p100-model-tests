"""Expert tier vs layer split: per-run and per-arm numbers (speed, cache, CUDA1 work, memory).

    ~/AI/Strata/.venv/bin/python summarize.py            (every B0-r*, B1m-r*, Tm-r* folder here)

Per run: agent and crawl decode (mean tok/s over turns), short-append prompt ms (mean over turns with <1000 new
tokens), 128k prompt / decode tok/s (bench/summary.json), image request seconds, CUDA0 slots and CUDA1 experts (startup
log), CUDA0 decode hit rate (lookup-weighted over requests), CUDA1 expert entries per request (mean) and waiting ms,
VRAM free at peak per card (16,384 MiB minus the 3 s samples' max), min MemAvailable, swap peak, engine warnings.
Per arm: the mean of its runs, and the median per-turn decode ratio against B0 (each turn's mean over runs).
"""
import json
import re
import statistics as st
from pathlib import Path

HERE = Path(__file__).resolve().parent
CRAWL = ("s1.", "s2.", "s3.")
TOTAL_MIB = 16384
ARMS = ("B0", "B1m", "Tm")


def turns(d):
    return [json.loads(l) for l in open(d / "turns.jsonl")]


def run_stats(d):
    rows = turns(d)
    dec = [r for r in rows if r.get("decode")]
    ag = [r for r in dec if not r["turn"].startswith(CRAWL) and r["turn"] != "image"]
    cr = [r for r in dec if r["turn"].startswith(CRAWL)]
    short = [r for r in dec if (r.get("prompt_n") or 0) < 1000 and r["turn"] != "image"]
    s = {"agent tok/s": st.mean(r["decode"] for r in ag) if ag else None,
         "crawl tok/s": st.mean(r["decode"] for r in cr) if cr else None,
         "short prompt ms": st.mean(r["timings"]["prompt_ms"] for r in short) if short else None,
         "wall s": sum(r["wall_s"] for r in rows)}
    img = [r for r in rows if r["turn"] == "image"]
    s["image s"] = img[0]["wall_s"] if img else None
    bs = d / "bench" / "summary.json"
    if bs.exists():
        b = json.load(open(bs)).get("128000", {})
        s["128k prompt"] = b.get("prefill_tok_s", {}).get("median")
        s["128k decode"] = b.get("decode_tok_s", {}).get("median")
    log = open(d / "engine.log", errors="replace").read()
    m = re.findall(r"expert cache (\d+) slots", log)
    s["CUDA0 slots"] = int(m[0]) if m else None
    m = re.search(r"CUDA1: (\d+) additional experts", log) or re.search(r"CUDA1 runs layers .*?expert cache (\d+) slots", log)
    s["CUDA1 experts"] = int(m[1]) if m else None
    hits = [(int(a), int(b)) for a, b in re.findall(r"decode expert cache hit rate: [\d.]+% \((\d+) hits / (\d+) lookups\)", log)]
    s["CUDA0 hit %"] = 100.0 * sum(h for h, _ in hits) / sum(l for _, l in hits) if hits else None
    c1 = [(int(a), int(b)) for a, b in re.findall(r"CUDA1: (\d+) expert entries.*?, (\d+) ms waiting for it", log)]
    s["CUDA1 entries/req"] = st.mean(a for a, _ in c1) if c1 else 0
    s["CUDA1 wait ms/req"] = st.mean(b for _, b in c1) if c1 else 0
    s["warnings"] = log.count("WARNING")
    mem = [l.split(",") for l in open(d / "memory-samples.csv").read().splitlines()[1:] if l.count(",") == 4]
    if mem:
        s["min avail GiB"] = min(float(x[1]) for x in mem)
        s["swap peak GiB"] = max(float(x[2]) for x in mem)
        s["free GPU0 MiB"] = TOTAL_MIB - max(int(x[3]) for x in mem)
        s["free GPU1 MiB"] = TOTAL_MIB - max(int(x[4]) for x in mem)
    s["killed"] = (d / "memory-samples.csv.kills").exists()
    return s


def fmt(v):
    return "-" if v is None else f"{v:.1f}" if isinstance(v, float) else str(v)


def main():
    runs = {a: sorted(p for p in HERE.glob(f"{a}-r*") if p.is_dir() and (p / "turns.jsonl").exists()) for a in ARMS}
    stats = {p.name: run_stats(p) for ps in runs.values() for p in ps}
    keys = list(next(iter(stats.values())).keys()) if stats else []
    print("per run:")
    print(f"{'':22s}" + "".join(f"{n:>10s}" for n in stats))
    for k in keys:
        print(f"{k:22s}" + "".join(f"{fmt(stats[n].get(k)):>10s}" for n in stats))
    print("\nper arm (mean of runs):")
    print(f"{'':22s}" + "".join(f"{a:>10s}" for a in ARMS if runs[a]))
    for k in keys:
        if k == "killed":
            continue
        cells = []
        for a in ARMS:
            if not runs[a]:
                continue
            v = [stats[p.name][k] for p in runs[a] if isinstance(stats[p.name].get(k), (int, float))]
            cells.append(fmt(st.mean(v)) if v else "-")
        print(f"{k:22s}" + "".join(f"{c:>10s}" for c in cells))

    def per_turn(a):   # each turn's decode, averaged over the arm's runs
        acc = {}
        for p in runs[a]:
            for r in turns(p):
                if r.get("decode") and r["turn"] != "image":
                    acc.setdefault(r["turn"], []).append(r["decode"])
        return {t: st.mean(v) for t, v in acc.items()}
    if runs["B0"]:
        base = per_turn("B0")
        print("\nmedian per-turn decode ratio vs B0 (agent | crawl), and each run's agent mean vs B0's mean:")
        for a in ARMS:
            if not runs[a]:
                continue
            t = per_turn(a)
            for kind, sel in (("agent", lambda x: not x.startswith(CRAWL)), ("crawl", lambda x: x.startswith(CRAWL))):
                ks = [k for k in t if k in base and sel(k)]
                if ks:
                    r = [t[k] / base[k] for k in ks]
                    print(f"  {a:5s} {kind}: x{st.median(r):.3f} ({sum(x > 1 for x in r)}/{len(r)} turns faster)")


if __name__ == "__main__":
    main()
