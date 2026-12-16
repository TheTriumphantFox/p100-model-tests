"""Offline layer-split model from a --dump-routing trace (Phase 0, step 3).

    ~/AI/Strata/.venv/bin/python split_model.py TRACE.bin CURRENT_PROFILE.bin [--delta 42]

Each card caches experts of its own layers only, and the adaptive tier swaps within a layer (replay_cache_policy's
adapt_round), so the per-layer slot counts a start fills are kept for the whole run.  For each split K this predicts
the share of routed experts served from VRAM:
  - static oracle: each card's slots filled with its layers' most-routed pairs by the whole trace (in-sample bound)
  - held-out: the fill ranked on the trace's first half, replayed on the second half with the adaptive policy
and, at K=36, the same replay starting from the current profile (to check the simulator against the engine's log).
Slots per card: CUDA0 4702 + delta*(36-K), CUDA1 5543 - delta*(36-K) (measured at K=36; delta = slots of dense weights
per layer moved, ~42 from the 2026-10-25 split-39 vs 36 starts); CUDA1 cannot hold more than its layers' pairs.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path.home() / "AI/Strata/tools"))
from replay_cache_policy import NL, NE, Policy, load_profile, load_trace, simulate  # noqa: E402

S0_36, S1_36 = 4702, 5543


def counts(windows):
    c = np.zeros((NL, NE))
    for w in windows:
        for l, ids in w:
            np.add.at(c[l], ids.ravel(), 1.0)
    return c


def fill(cnt, K, s0, s1):
    """Each card's top pairs by count among its own layers -> (n, 2) array of (layer, expert)."""
    out = []
    for lo, hi, s in ((0, K, s0), (K, NL, s1)):
        sub = cnt[lo:hi].ravel()
        top = np.argsort(-sub, kind="stable")[:s]
        out += [(lo + i // NE, i % NE) for i in top]
    return np.array(out, dtype=np.int64)


def slots(K, delta):
    s1 = S1_36 - delta * (36 - K)
    s1c = min(s1, (NL - K) * NE)
    return S0_36 + delta * (36 - K), s1c, s1 - s1c


def main():
    trace, prof = sys.argv[1], sys.argv[2]
    delta = int(sys.argv[sys.argv.index("--delta") + 1]) if "--delta" in sys.argv else 42
    windows, k = load_trace(trace)
    cnt = counts(windows)
    tot = cnt.sum()
    print(f"windows {len(windows)}, k {k}, routed entries {int(tot)}")
    per_layer = cnt.sum(axis=1)
    print(f"routed entries per layer: min {per_layer.min():.0f} max {per_layer.max():.0f} (equal = full routing)")
    # per-layer concentration: share of a layer's routing held by its top N experts
    srt = -np.sort(-cnt, axis=1)
    cum = np.cumsum(srt, axis=1) / srt.sum(axis=1, keepdims=True)
    for n in (64, 128, 192, 256, 384, 462):
        print(f"  top {n:3d} per layer hold {100 * cum[:, n - 1].mean():5.1f}% of a layer's routing "
              f"(min layer {100 * cum[:, n - 1].min():5.1f}%)")

    half = len(windows) // 2
    c_first = counts(windows[:half])
    test = windows[half:]
    pol = Policy()

    cur = load_profile(prof, 24576)
    cur_fill = np.array([p for p in cur if p[0] < 36][:S0_36] + [p for p in cur if p[0] >= 36][:S1_36], dtype=np.int64)
    c_cur = simulate(windows, cur_fill, pol)["share"]
    c_cur_static = simulate(windows, cur_fill, Policy(every=10**9))["share"]
    print(f"\ncurrent start (learned profile, K=36): adaptive {100 * c_cur:.1f}%, no adaptation {100 * c_cur_static:.1f}%"
          f"  [whole trace]")
    c_cur_h = simulate(test, cur_fill, pol)["share"]
    print(f"current start, second half only: adaptive {100 * c_cur_h:.1f}%")

    print("\n  K  CUDA0  CUDA1  spare  per-layer(0/1)  oracle  held-out+adapt")
    for K in range(26, 41):
        s0, s1, spare = slots(K, delta)
        placed = fill(cnt, K, s0, s1)
        oracle = cnt[placed[:, 0], placed[:, 1]].sum() / tot
        ho = simulate(test, fill(c_first, K, s0, s1), pol)["share"]
        print(f" {K:2d}  {s0:5d}  {s1:5d}  {spare:5d}   {s0 / K:5.0f}/{s1 / (NL - K):3.0f}      "
              f"{100 * oracle:5.1f}%   {100 * ho:5.1f}%")


if __name__ == "__main__":
    main()
