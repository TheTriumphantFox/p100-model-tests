"""Start-profile check at the live split (K=36: CUDA0 4,702 slots, CUDA1 5,543), on held-out halves of the traces.

    ~/AI/Strata/.venv/bin/python eval_profiles.py

Builds the mixed profile from the FIRST half of each trace with tools/make_profile_mix.py (equal weights), then replays
the SECOND half of each trace with the adaptive policy from three starts: the learned snapshot, the shipped profile and
the mix.  Reports the hit share of the first 100 windows (the warm-up after a start) and of the whole half.
"""
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TOOLS = Path.home() / "AI/Strata/tools"
sys.path.insert(0, str(TOOLS))
from replay_cache_policy import Policy, load_profile, load_trace, simulate  # noqa: E402

TRACES = {"coding": HERE / "B-trace/routing.bin", "crawl": HERE / "C-crawl-trace/routing.bin"}
S0, S1, K = 4702, 5543, 36


def split_file(path, out_a, out_b):
    raw = np.fromfile(path, dtype=np.int32)
    k = int(raw[1])
    rec = raw[: len(raw) // (2 + 2 * k) * (2 + 2 * k)].reshape(-1, 2 + 2 * k)
    mid = len(rec) // 2
    while mid < len(rec) and not (rec[mid, 0] == 0 and rec[mid - 1, 0] != 0):
        mid += 1
    rec[:mid].tofile(out_a)
    rec[mid:].tofile(out_b)


def fill(pairs):
    p = [tuple(x) for x in pairs]
    return np.array([x for x in p if x[0] < K][:S0] + [x for x in p if x[0] >= K][:S1], dtype=np.int64)


def main():
    halves = {}
    for name, path in TRACES.items():
        a, b = HERE / f"eval-{name}-first.bin", HERE / f"eval-{name}-second.bin"
        split_file(path, a, b)
        halves[name] = (a, b)
    mix = HERE / "eval-mix-firsthalves.bin"
    subprocess.run([sys.executable, str(TOOLS / "make_profile_mix.py")] + [f"{a}:1" for a, _ in halves.values()]
                   + ["--out", str(mix)], check=True, stdout=subprocess.DEVNULL)
    starts = {"learned snapshot": HERE / "expert-profile-start.bin",
              "shipped": Path.home() / "AI/Strata/data/expert-profile.bin",
              "mix (first halves)": mix}
    print(f"{'start':20s} " + "  ".join(f"{n + ' first100':>16s} {n + ' all':>12s}" for n in TRACES))
    for sname, sp in starts.items():
        f = fill(load_profile(sp, 24576))
        cells = []
        for name, (_, b) in halves.items():
            w, _ = load_trace(b)
            cells += [simulate(w[:100], f, Policy())["share"], simulate(w, f, Policy())["share"]]
        print(f"{sname:20s} " + "  ".join(f"{100 * c:15.1f}%" if i % 2 == 0 else f"{100 * c:11.1f}%"
                                         for i, c in enumerate(cells)))


if __name__ == "__main__":
    main()
