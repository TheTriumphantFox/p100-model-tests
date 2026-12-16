# Phase 0: where Strata's decode time goes, and which experts are hot (2026-11-09)

Status: finished 10:10. The systemd `strata.service` was stopped 09:05-10:07 and is back up with its normal config.
No config file was changed.

## Setup

The live `~/AI/Strata/strata-iq3_s.json` (split 36, 192k ctx, int8 KV, resident experts, vision, cvec, MTP spec 4),
started by `run_arm.py` with two changes per arm: `expert_profile_save` dropped, and `--expert-profile` pointed at
`expert-profile-start.bin`. That file is a copy of the live learned profile, taken right after the service stopped.
Workload: the 23 agent turns of `tools/agent_turns_bench.py` (5 coding sessions over Strata's repo, 1.3k-55k tokens,
256 new tokens per turn, temperature 1, fixed seed), one engine start per arm, under `ram_watchdog.sh`
(min MemAvailable 9.8 GiB, no kills).

| Arm | Extra | Mean decode (turns) | Turn wall total | Hits / all routed |
|---|---|---:|---:|---:|
| A0-verifyprofile-only | `STRATA_VERIFY_PROFILE=1`, + one 128k request | 32.8 tok/s | 1,025 s | 86.5% |
| A-timing | + `STRATA_DECODE_TIMING=1` | 33.0 tok/s | 1,016 s | 86.6% |
| B-trace | `--dump-routing B-trace/routing.bin` | 34.3 tok/s | 1,008 s | 87.1% |

A0 was meant to be the timing arm, but it lacked `STRATA_DECODE_TIMING=1`, so it printed no breakdown. It is kept as a
baseline. Its 128k request: prompt 403.4 tok/s, decode 31.5 tok/s, hit rate 87.2% (10-25: 401.7 / 35.7 at 131k ctx
without vision or cvec). The three arms are close to the same workload, and their spread of ~1.5 tok/s (~4%) is the
noise floor for later A/Bs: one start per arm can't resolve a gain smaller than that.

## 1. Where a decode window goes (A-timing, 1,341 windows)

| Part | ms per window |
|---|---:|
| Whole window (avg 3.06 tokens verified, 2.33 kept) | 74.6 |
| GPU0 stage (layers 0-35) | 45.4 |
| of which waiting on CPU-computed missed experts (waitB) | 6.7 |
| of which VRAM expert hits | 9.4 |
| of which experts read over PCIe | 1.2 |
| GPU1 stage (layers 36-47 + head) | 16.5 (waits ~0.3) |
| MTP draft | 5.9 |
| commit/emit | 0.8 |

**Decode is GPU-compute bound.** About 55 of 75 ms is the P100s computing (dense GDN/QSA layers, hyper-connections,
VRAM experts, head). Waiting on the CPU for misses is ~9% of the window, so even a 100% hit rate would gain about
9%, and a realistic rebalance about a third to half of that. The two stages run one after the other, which is why
nvidia-smi shows ~70/30 utilization.

## 2. Are the most-used experts on the GPUs?

The trace holds 1,306 decode windows, k = 10, and 40,730 routed entries per layer. The count is equal in every layer,
so the trace is the full routing, not just the misses.

**Within each GPU0 layer, no, at the start of a run.** The learned profile's GPU0 experts overlap this workload's
hottest ones *less than a random pick would* (21% vs 26%) and hold only 24% of these layers' routing. The shipped
`data/expert-profile.bin` overlaps 64% and holds 61%. The engine shows the cost: each start from the learned profile
begins at 52% (first request) and 71% hits, and reaches ~86-92% only after the adaptive tier has swapped thousands of
experts. In the replay, the first 100 windows hit 65% from the learned profile against 81% from the shipped one.
Over the whole run the two converge (82.1% vs 83.6%).

Cause: `--expert-profile-save` ranks "whatever is in VRAM at save time" first. The last save came after the pricing
crawl, so it is that workload's cache, and the next workload (coding) pays the warm-up again. The service unloads
after 30 min idle, so this warm-up happens many times a day.

**Across the cards, also no.** Routing is concentrated, but not enough for GPU0's ~130 slots per layer:

| Top N experts of a layer | 64 | 128 | 192 | 256 | 384 |
|---|---:|---:|---:|---:|---:|
| Share of that layer's routing (mean) | 57.0% | 78.5% | 89.9% | 95.8% | 99.7% |

GPU1 holds 462 per layer, where the last ~200 carry almost nothing.

## 3. Offline split model (`split_model.py`, `split_model.out`)

Each card's slots are filled with its own layers' most-routed experts. "Held-out" ranks on the trace's first half
and replays the second half with the adaptive policy from `tools/replay_cache_policy.py`. Slot counts per K come from
the measured 4,702 / 5,543 at K=36, ±42 slots per moved layer (from the 10-25 split 39 vs 36 starts). That 42 is an
estimate.

| K | GPU0 / GPU1 slots | per layer | Oracle | Held-out + adapt |
|---:|---|---|---:|---:|
| 26 | 5,122 / 5,123 | 197 / 233 | 92.6% | 90.6% |
| 28 | 5,038 / 5,207 | 180 / 260 | 91.8% | 89.8% |
| 30 | 4,954 / 5,291 | 165 / 294 | 90.4% | 88.3% |
| 32 | 4,870 / 5,375 | 152 / 336 | 88.9% | 86.8% |
| 34 | 4,786 / 5,459 | 141 / 390 | 87.0% | 84.9% |
| **36 (now)** | 4,702 / 5,543 | 131 / 462 | 84.5% | 82.2% |
| 39 | 4,576 / 4,608 (+1,061 unusable) | 117 / 512 | 80.2% | 77.7% |

The replay runs ~4.5 points below the engine (82.1% vs 86.6% measured at K=36). Read the trend, not the absolute
numbers. Each layer moved to GPU1 adds about 0.7-0.8 points down to K≈30, and the gain flattens below that.

Estimated effect on decode: at K=30, misses fall by about a third, so waitB drops from ~6.7 to ~4.4 ms per window,
about **+3% decode**. That is within one-start noise. The risk is prompt speed: GPU1 sits on a PCIe 3.0 x4 link
(3.3 GB/s), and the prompt path streams experts for its layers. Not measured here.

## What this changes in the plan

1. **Start profile first (cheap, clear win at every restart).** Stop starting from the learned snapshot. Use the
   shipped profile, or better, `tools/make_profile_mix.py` over traces of the real workloads: this coding trace plus
   a pricing-crawl trace (and ideally a chat trace), one weight per workload. With the 30-min idle unload, warm-up
   is paid many times a day.
2. **Split sweep: lower priority, and only with ≥2 starts per arm.** The model says K≈30 for about +3% decode, which
   is the size of the noise. It's worth one paired test of K=30 vs 36 with the new start profile, judged on agent
   turns plus the 128k prompt speed.
3. **The bigger decode levers are on the GPU side:** speculation depth (2.33 tokens per window here, against 85-95%
   draft acceptance on the crawl), and freeing VRAM (vision) for headroom. The dense GPU compute itself is the
   engine's sm_60 kernels, which we can't tune.

## Files

- `run_arm.py`: the arm driver. `split_model.py`: the offline model. `split_model.out`: its output.
- `A0-verifyprofile-only/`, `A-timing/`, `B-trace/`: config, engine and server logs, per-turn results (`turns.jsonl`)
  and memory samples. `A0-.../bench/` holds the 128k request. `B-trace/routing.bin` is the trace (17 MB).
- `expert-profile-start.bin`: the learned profile all three arms started from.

## Follow-up: start profile fixed (2026-11-09, 12:44-13:30)

**C-crawl-trace:** a routing trace of 25 replayed turns from three real price-crawl delegations
(`crawl_turns.py`: S1 11-09 10:10, S2 11-08 22:32, S3 11-08 21:30; the first phase of each session, one turn per
tool result, 256 tokens each). The replay decoded at only 2-30 tok/s, while the real crawl requests in the live log
ran at 31-40 tok/s and the agent turns ran at 34 tok/s under the same disk load (a torrent writing to the NTFS
drive). So the slowness comes from the replay itself, probably its stand-in tool schemas. It doesn't affect the
routing counts of the real prompts. Not investigated further.

**Held-out check** (`eval_profiles.py`, `eval_profiles.out`): each profile built from the first half of each trace,
replayed with the adaptive policy on the second halves, at K=36:

| Start | Coding, first 100 windows | Coding, all | Crawl, first 100 | Crawl, all |
|---|---:|---:|---:|---:|
| learned snapshot (was live) | 63.8% | 78.5% | 64.7% | 77.3% |
| shipped `data/expert-profile.bin` | 81.9% | 81.6% | 82.6% | 78.6% |
| mix of both traces, 1:1 | 83.5% | 81.9% | 82.3% | 78.7% |

**D-mix-confirm:** a live start from the mix built on both full traces
(`~/AI/Strata/expert-profile-mix-2026-11-09.bin`), on the agent turns. The comparison is in-sample, because that
trace is part of the mix.

| Start | Request 1 | 2 | 3 | 4 | 5 | Whole run | Mean decode |
|---|---:|---:|---:|---:|---:|---:|---:|
| learned snapshot (B-trace) | 45.7% | 64.1% | 81.4% | 82.6% | 91.3% | 87.1% | 34.3 tok/s |
| mix (D-mix-confirm) | 69.6% | 89.7% | 91.1% | 92.4% | 95.0% | 89.5% | 34.0 tok/s |

Hits = served from VRAM / all routed. The warm-up drops from ~4 requests to 1. Decode speed doesn't change, as
expected from section 1: misses cost ~9% of a window at most, so the gain shows up mainly as fewer route-tail skips
early in a session, not as tok/s.

**Live change, 13:28:** `strata-iq3_s.json`: `--expert-profile` now points at
`/home/hm/AI/Strata/expert-profile-mix-2026-11-09.bin`, and `"expert_profile_save"` is removed, so nothing
re-learns or replaces the start profile. Backup: `strata-iq3_s.json.bak-pre-mixprofile-2026-11-09`. The old snapshot
is renamed `expert-profile-learned.bin.retired-2026-11-09`. The service restarted, and the engine log shows the mix
loaded and 4,686 + GPU1 slots pre-filled. To refresh later: capture new traces with `run_arm.py ... --xarg=--dump-routing`
and re-run `make_profile_mix.py`. Re-running Strata's setup rewrites the config, so re-apply this after it.

# Phase 1: free VRAM on GPU0 (2026-11-09, ~13:40-14:15)

**Choice:** the image encoder moves to GPU1 (`"vision": {"cuda_device": 1}`), not to the CPU, and the reserve goes to
1000 MiB on both cards (`--vram-reserve-mib 1000 --vram-reserve-later-mib 1000`). Why GPU1 and not the CPU:
- GPU0's slots are the valuable ones (130 of 512 per layer, vs GPU1's 462), and GPU1's lost slots are its
  near-unused tail.
- Images stay fast. The CPU encoder of this build has AVX-512 (`GGML_NATIVE=ON` on the 7600X), which turns flash
  attention off; the docs measure ~14-15 s per 1,024-token picture on 8 cores, slower on 6.
- Image use with Strata is rare (6 pi sessions with pictures since 10-18, the last on 11-02), but this keeps it at
  GPU speed for free.

Arm `P1-E-vision-gpu1`: the mixed start profile, the agent turns, one image request (`vision-test.png`) and one 128k
request. Compared with `D-mix-confirm`, which is the same profile and workload with vision on GPU0 and a 700 MiB
reserve:

| | D-mix-confirm | P1-E-vision-gpu1 |
|---|---:|---:|
| GPU0 expert slots | 4,686 (8.72 GiB) | **5,247** (9.76 GiB), 130 -> 146 per layer |
| GPU1 expert slots | 5,580 | 4,897 (408 per layer) |
| VRAM free with everything loaded | 472 MiB; requests start at 244-472 MiB (engine warns <512, #2065) | **772 MiB, no warnings** |
| Max VRAM used, 5 s samples | 16,037 / 16,037 MiB | 15,725 / 15,733 MiB |
| Hits / all routed, whole run (first 5 requests) | 89.5% (69.6, 89.7, 91.1, 92.4, 95.0) | 89.9% (72.0, 91.3, 93.5, 93.2, 94.3) |
| Agent turns: mean decode, wall total | 34.0 tok/s, 1,102 s | 34.8 tok/s, 1,047 s |
| 128k request: prompt / decode | (A0, old profile: 403.4 / 31.5) | 403.5 / 34.8 |
| Image request | - | text read exactly, 6.4 s for the whole request (encoder warm-up 1.1 s at 1,024 tokens) |

The hit-rate gain is small, because the adaptive tier already closed most of GPU0's gap within a session. The decode
gain (+2%) and wall-time gain (-5%) are at the edge of one-start noise. The clear result is safety: no request
starts below the 512 MiB line where the driver can page and decode collapses.

**Live change, ~14:10:** `strata-iq3_s.json`: `"vision": {..., "cuda_device": 1}`, `--vram-reserve-mib 1000`,
`--vram-reserve-later-mib 1000`. Backup: `strata-iq3_s.json.bak-pre-visiongpu1-2026-11-09`. After the restart,
nvidia-smi shows strata-vision only on GPU1 (1,364 MiB), the engine log shows 5,247 + 4,897 slots, a live image
request read the test image correctly, and both cards had ~610 MiB free afterwards.

# Phase 3: engine opt-ins (2026-11-09, 15:14-17:28)

Six arms, one start each, back to back with strata.service stopped, all on the live config (mixed profile, vision on
GPU1, 1000 MiB reserves) plus `STRATA_DECODE_TIMING=1`. Driver `run_phase3.sh`, comparison `analyze_p3.py`
(per-turn decode ratio against `P3-base`, median over turns, so long and short turns weigh the same). Then a
confirmation round in reverse order (`run_phase3b.sh`: rotate, then base).

| Arm | Turns | Decode x base (median per turn) | Prompt ms x base | tokens / window | ms / window |
|---|---|---:|---:|---:|---:|
| base | agent 23 | 1.000 (34.7 tok/s) | 1.000 | 2.39 | 70.8 |
| base | crawl 25 | 1.000 (38.4 tok/s) | 1.000 | 3.04 | 80.5 |
| `STRATA_EXCHANGE_ROTATE=1` | agent | 1.056 | 0.997 | 2.48 | 71.4 |
| `--spec 5` | agent | 0.927 | 0.996 | 2.54 | 79.8 |
| `--spec 6` | agent | 0.980 | 0.996 | 2.70 | 84.0 |
| `--short-read 256` | crawl | 0.989 | 1.001 | 2.99 | 80.2 |
| `--short-read 1024` | crawl | 1.000 | **1.479** | 3.11 | 82.8 |

Confirmation round:

| | rotate vs base, round 1 | rotate vs base, round 2 | base round 2 vs base round 1 | pooled, both rounds |
|---|---:|---:|---:|---:|
| median per-turn decode ratio | 1.056 | 1.003 | 1.026 | 1.013 (14 of 23 turns faster) |

## Results

- **Rotate: a tie.** Round 1's +5.6% came from tokens per window (2.39 -> 2.48), not window time (70.8 vs 71.4 ms),
  and rotate only changes how swaps are copied. Round 2 shows +0.3%; base alone moved +2.6% between rounds. Not
  applied.
- **Deeper speculation loses.** Tokens per window rise (2.39 -> 2.54 -> 2.70), but each window costs more GPU and
  draft time (70.8 -> 79.8 -> 84.0 ms; draft 5.9 -> 7.2 -> 8.2 ms). `--spec 4` stays.
- **Short-read: the default 64 is right.** Appends of 65-256 tokens are slower through the decode windows than
  through the batched prompt path (s1.3 214 tok: 3.0 -> 3.7 s; s2.7 243 tok: 3.1 -> 4.1 s). At 1024, a 544-token
  append goes from 5.0 to 17.1 s.
- **Per-append cost, from the base log:** about 1.7 s fixed plus ~5 ms per new token (155 tok 2.5 s, 380 tok 4.2 s,
  739 tok 5.7 s). Short-read does not touch the fixed part. `STRATA_PREFILL_TIMING=1` (src/prefill/prefill.cpp)
  breaks the prompt path down by phase and is the next measurement if this is pursued.
- **The slow crawl decode from Phase 0 did not come back.** `C-crawl-trace` averaged 9.7 tok/s on the crawl turns
  (minimum 2.2); `P3-base` averaged 38.4 (minimum 30.6) on the same turns. C ran with `--dump-routing`, the learned
  profile and vision on GPU0. `B-trace` also dumped routing and decoded normally on agent turns, so the dump alone is
  not a proven cause. Not reproduced under the live config.

**Live config: unchanged by Phase 3.** strata.service restarted 17:28; a test request decoded at 33.6 tok/s with
723 / 625 MiB free on GPU0 / GPU1 and no VRAM warnings since the restart.

## Follow-up: where a short append's prompt time goes (P3-prefilltiming, 17:57-18:05)

One crawl-only arm with `STRATA_TRACE=1` (times of the slot loan, each read and the refill) and
`STRATA_PREFILL_TIMING=1` (each stage's prompt-path GPU time by phase). Parser: `analyze_append.py`. Decode and
prompt times matched P3-base (e.g. s1.2: 2,658 vs 2,549 ms).

A 150-token append (s1.2, prompt 2,658 ms):

| Step | ms |
|---|---:|
| batched read, GPU0 stage (layers 0-35) | 1,801 |
| batched read, GPU1 stage (layers 36-47), after GPU0 finishes | 530 |
| the last 4 tokens (assistant header) through one decode window | 69 |
| refill the slots the prompt path borrowed | 105 |
| not covered by any timer | 153 |

GPU0's 1,801 ms by phase: gemm gate/up 780, gemm down 266, gdn 228, dequant 140, qsa proj 81, hc read 60, wait copy
47, the rest under 40 each. Expert matrix work is ~60% of it; waiting on PCIe copies is under 3%.

The stage time grows slowly with the append: GPU0 1,801 ms at 150 tokens, 2,918 at 351, 3,552 at 539, 4,105 at 734,
4,866 at 1,124; GPU1 530, 948, 1,178, 1,300. So the "fixed" ~1.7 s is not overhead: it is the expert matrix work of
48 layers, ~45-50 ms a layer even at 150 tokens. I think the cause is that 150 tokens x 10 experts already touch a
few hundred distinct experts per layer, each a small matrix job with a handful of rows, so the cost tracks distinct
experts more than tokens. A count of distinct experts per layer from a routing dump of a short append would confirm.

Correction to `analyze_append.py`'s summary: its "host: PLE" row is a running total across requests (1,577 -> 1,740 ms),
not a per-append cost; ignore it.

Two engine switches reach this, both untested here:
- `STRATA_PREFILL_HELP=1` (docs/MULTI_GPU.md): on a layer split a one-chunk prompt runs the stages one after the other,
  and this lends the idle card a share of each stage's streamed experts. Measured on 2x RTX 3090 at 1.1-3K tokens
  (+19-46% prompt tok/s); our appends are smaller and GPU1 is on PCIe x4. Output not bit-identical (repeatable).
- `STRATA_PREFILL_CPU_SHARE=auto`: hands the idle decode CPU pool the non-resident experts few tokens route to. On by
  default for one GPU only (-20..-35% at 512-1000 tokens on a P100 per the source); off on a layer split. docs/OLDER_GPUS.md
  records no gain on one machine at 537 and 4,057 tokens. With wait copy under 3% here, the expected gain is small.

## Follow-up: prompt-path switches A/B (P3c-*, 18:03-18:24)

Three crawl-only arms, back to back, prompt timing on in all: `STRATA_PREFILL_HELP=1`, `STRATA_PREFILL_CPU_SHARE=auto`,
then a fresh base (`run_phase3c.sh`). The fresh base matched P3-base within 1.2% on short-append prompt time.

| Arm | Short appends (22, <1000 new tokens): prompt ms, mean | x base (median per turn) | Long reads (3) x base | Decode x base | Wall, 25 turns |
|---|---:|---:|---:|---:|---:|
| base | 4,009 | 1.000 | 1.000 | 1.000 | 343 s |
| `STRATA_PREFILL_HELP=1` | 4,026 | 1.006 | 0.989 | 0.985 | 339 s |
| `STRATA_PREFILL_CPU_SHARE=auto` | **2,900** | **0.718** | 0.960 | 1.008 | **317 s** |

- **CPU share: -28% prompt time on every short append (22 of 22 faster).** 155 tokens 2,658 -> 1,867 ms, 356 tokens
  4,143 -> 2,993, 739 tokens 5,757 -> 4,387. GPU0's stage for a 150-token read drops from 1,793 to 1,138 ms; GPU1's
  from 509 to 463. Long first reads gain little (-4%: the share applies to chunks under 1,024 tokens). Decode
  unchanged, minimum free RAM 8.17 vs 8.31 GiB. The source notes answers can differ slightly from the share-off
  output (mean KL ~0.004, measured upstream); not checked here.
- **Prefill help: no effect.** Stage times are identical to base (GPU0 1,813 vs 1,793 ms at 150 tokens) and the log
  shows no sign of it engaging. Not pursued.

Why the CPU share pays here while copy waits were under 3%: i think the GPU-side cost of the rarely-used experts is
their per-expert matrix jobs (a handful of rows each), not the copy, and the 6 idle CPU decode threads take those
off GPU0. Not confirmed beyond the stage times above.
