# CUDA1 expert tier vs layer split 36 (2026-11-09)

**Result: the layer split stays. The expert tier is slower on every measure, and no config change is proposed.**
The live config was not modified (`cmp` against `strata-iq3_s.json.bak-pre-experttier-2026-11-09` is identical).

## What ran

Six fresh starts, 18:59 to 22:10, order B0 Tm B1m / B1m Tm B0, each `run_arm.py --workload both --bench128k
--image vision-test.png` under `ram_watchdog.sh` (floor 3 GiB, kills by server PID). All arms pinned
`STRATA_PREFILL_CPU_SHARE=0` and set `STRATA_DECODE_TIMING=1`. No `--peer-device` anywhere. strata.service was stopped
with `systemctl --user stop` before and restarted after (active at 22:11).

| Arm | Config |
|---|---|
| B0 | Live: split 36, `--resident-experts`, reserves 1000/1000, vision GPU1 |
| B1m | B0 with `--mmap-experts` in place of `--resident-experts` (same RAM mode as Tm) |
| Tm | No `"gpu"` key, `CUDA_VISIBLE_DEVICES=0,1` (PCI order), `--mmap-experts`, `--expert-cache-device1 7000`, `--remote-expert-opt`, reserve 1000, vision GPU1 |

The full-arena tier (no mmap) does not fit on this box: it loads ~55 GB of experts and ~47 GiB is available; two
sizing starts were killed by the watchdog (T-sizing-killed-1832/, T-sizing/). `--resident-experts` is refused with
remote caches. So `--mmap-experts` is the only tier mode that runs here, and B1m isolates its cost.

## Numbers (each run, then arm mean)

| | B0-r1 | B0-r2 | B1m-r1 | B1m-r2 | Tm-r1 | Tm-r2 | **B0** | **B1m** | **Tm** |
|---|---|---|---|---|---|---|---|---|---|
| agent decode tok/s | 34.6 | 35.1 | 31.9 | 31.4 | 30.8 | 30.4 | **34.9** | 31.6 | 30.6 |
| crawl decode tok/s | 38.8 | 38.5 | 28.5 | 28.2 | 27.2 | 26.7 | **38.6** | 28.4 | 26.9 |
| short-append prompt ms | 3965 | 3954 | 4206 | 4809 | 5368 | 4717 | **3959** | 4507 | 5042 |
| 128k prompt tok/s | 403.3 | 399.6 | 403.4 | 403.3 | 307.8 | 306.4 | 401.4 | 403.4 | 307.1 |
| 128k decode tok/s | 31.4 | 33.9 | 25.5 | 25.3 | 24.5 | 25.0 | **32.6** | 25.4 | 24.7 |
| image request s | 6.2 | 6.5 | 8.2 | 9.2 | 11.5 | 9.8 | 6.3 | 8.7 | 10.6 |
| workload wall s | 1348 | 1349 | 1438 | 1519 | 1647 | 1645 | 1348 | 1478 | 1646 |
| CUDA0 slots / CUDA1 experts | 5247 / 4897 | same | same | same | 3409 / 7000 | same | | | |
| CUDA0 decode hit % | 90.3 | 89.9 | 86.6 | 87.2 | 76.3 | 76.4 | 90.1 | 86.9 | 76.4 |
| CUDA1 expert entries / request | - | - | - | - | 55,863 | 58,499 | | | 57,181 |
| CUDA1 wait ms / request | - | - | - | - | 176 | 212 | | | 194 |
| free VRAM GPU0 / GPU1 MiB (peak) | 647 / 645 | 647 / 645 | 717 / 715 | 717 / 715 | 687 / 1073 | 689 / 1075 | | | |
| min MemAvailable GiB | 8.8 | 9.1 | 43.9 | 43.9 | 45.3 | 45.4 | | | |
| swap peak GiB | 9.5 | 8.4 | 8.1 | 7.9 | 8.7 | 8.2 | | | |

Engine warnings: 0 in every run. Watchdog kills: none in the measured runs.

Median per-turn decode ratio vs B0: B1m agent x0.917, crawl x0.749; Tm agent x0.874, crawl x0.689. Run-to-run spread
within an arm is under 2% on decode, so these are well outside noise (~4%).

## Reading it

- **Tm vs B0 (the question asked):** −12% agent decode, −30% crawl decode, −24% 128k prompt, −24% 128k decode,
  +27% short-append prompt time. A clear loss, not a tie.
- **Where it comes from:** most of it is the RAM mode. B1m (split, mmap) already loses 9% agent and 26% crawl.
  The tier on top of mmap is a further −3% agent (a tie), −5% crawl (just over noise), and −24% 128k prompt (the
  split's pipelined prefill is gone; `--pipeline-windows` is off with helpers). CUDA0's hit rate drops from 87% to 76%
  because its slots fall from 5,247 to 3,409 across 48 layers, and CUDA1's parallel work (~57k entries, ~194 ms
  waiting per request) does not make that up.
- The tier does free RAM (min MemAvailable 45 GiB vs 9 GiB for B0), but nothing here needs that RAM, and the
  resident mode is what buys B0's speed.

## Output quality (quality.py, side-by-side.txt)

| | B0-r1 | B0-r2 | B1m-r1 | B1m-r2 | Tm-r1 | Tm-r2 |
|---|---|---|---|---|---|---|
| crawl turns with a valid tool call | 10 | 13 | 10 | 8 | 8 | 12 |
| crawl turns, text only | 5 | 6 | 5 | 6 | 9 | 7 |
| unparsable tool calls | 0 | 0 | 0 | 0 | 0 | 0 |
| finish length / tool_calls | 20/28 | 16/32 | 18/30 | 19/29 | 19/29 | 17/31 |
| repeated 4-gram mean / max % | 0.5/8.3 | 0.3/5.6 | 0.4/6.3 | 0.5/8.8 | 0.3/5.0 | 0.6/12.6 |

Tm's replies read the same as B0's. Its spread falls inside the gap between B0's own two runs (valid tool calls 8 to
12 vs B0's 10 to 13). Tm-r2's 12.6% repetition max is s2.9, a per-section JSON summary whose keys repeat. It is not a
loop. In the five sampled turns, Tm made the same tool calls with the same arguments as B0. No sign of degraded output
from the changed summation order.

**Unexplained, B1m only:** 3 of its 96 turns (B1m-r1 s2.4; B1m-r2 s2.3 and s2.4, short S2 appends of ~350 new
tokens) reasoned as if the conversation were empty or about a different task (a README-vs-code math fix). Two still
made the right tool call; one ran out of length with no call. B0 and Tm had none. Cause not investigated. B1m
(split + `--mmap-experts`) is not a config anyone runs, so it is recorded, not chased.

## Files

run_tier.sh (arm driver), summarize.py, quality.py, side-by-side.txt, measure-run.log, one folder per start (engine.log,
turns.jsonl, memory-samples.csv, bench/), PLAN.md (plan and sizing notes).
