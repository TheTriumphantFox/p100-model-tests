# Strata + Qwen3.8-Flash-Next IQ3_S at 128k — RAM 3600 -> 5200 MT/s, 2026-10-22

Rerun of the 2026-10-12 first-run benchmark
(`../../2026-10-12/strata-flash-next-iq3s/README.md`) after a BIOS update and memory tuning.
The only intended change is host memory speed.

> **Status 2026-10-23: reverted.** XMP 5200 + FCLK 2000 hard-froze the machine at idle about 4 h after this run,
> and a manual 4800 failed to POST. BIOS settings were reset to defaults (BIOS 7E12v1L3 kept), so the RAM is back
> at 3600 MT/s and the 2026-10-12 numbers describe the live config again.

## What changed on the host

| | 2026-10-12 | 2026-10-22 |
| --- | --- | --- |
| BIOS | 7E12v12 (2023-03-27) | 7E12v1L3 (2026-09-09, AGESA 1.3.0.1d) |
| RAM (4x16 GB CMK32GX5M2B5200C40, 2DPC 1R) | 3600 MT/s (BIOS fallback) | 5200 MT/s (XMP Profile 1) |
| FCLK / UCLK | auto | 2000 MHz, UCLK = MEMCLK |
| Kernel | 7.2.9-2-cachyos | 7.2.10-1-cachyos |

Held constant: engine binary (SHA-256 `419d0c0e...` identical, `bench/engine-sha256.txt`), Strata commit `a0116b2`,
the 2026-10-12 as-run config (`strata-iq3_s.json` — **not** the current `~/AI/Strata/strata-iq3_s.json`, which since
2026-10-18 adds a control vector and GPU vision with a 700 MiB VRAM reserve), `data/expert-profile.bin` (unchanged
since 2026-10-12), same layer split (CUDA0 layers 0–38, CUDA1 39–47), same `benchmark.py` and arguments.

## Result

| | 2026-10-12 (3600) | 2026-10-22 (5200) | Change |
| --- | ---: | ---: | ---: |
| Prompt tok/s, median [range] | 366.2 [363.6–368.2] | **377.2** [376.5–377.7] | **+3.0%** |
| Decode tok/s, median [range] | 34.9 [33.4–37.2] | **35.8** [33.5–37.5] | +2.7% (within run-to-run spread) |
| Client TTFT s, median | 348.9 | 338.7 | −10.2 s |
| Client total s, median | 355.7 | 345.8 | −9.9 s |

127,736-token fresh prompts (0 reused), 256-token cap (all `finish=length`), greedy, reasoning off, 3 serial runs
after a warm-up.

| Run | prompt_ms 10-12 -> 10-22 | decode_ms 10-12 -> 10-22 | drafts accepted (10-22) | hit rate (10-22) |
| --- | ---: | ---: | ---: | ---: |
| 1 | 351,345 -> 338,611 | 7,337 -> 7,143 | 150/206 | 88.1% |
| 2 | 348,783 -> 338,196 | 6,888 -> 6,822 | 159/217 | 91.7% |
| 3 | 346,912 -> 339,314 | 7,661 -> 7,643 | 140/225 | 91.6% |

Prompt is a clean, repeatable gain (every 10-22 run beats every 10-12 run; ranges don't overlap). Decode moved
by 1–3% per run, which is inside the spread caused by speculative-draft acceptance, so treat it as "no worse,
maybe slightly better".

## Why the gain is small

The ~44% raw bandwidth increase (≈25–35% effective on a single-CCD 7600X) mostly doesn't reach this workload:
Strata keeps ~96.6% of the profiled routed mass resident in VRAM (hit rates 88–92%), so decode is bound by the
P100s and the GPU0 -> GPU1 hand-off over GPU1's PCIe 3.0 x4 link, not host RAM. Host RAM serves only cache misses
(PCIe share 2–3%). The prompt gain is consistent with the faster host path for expert misses and the higher FCLK.
Workloads that compute experts on the CPU (llama.cpp `--n-cpu-moe` / `-ot exps=CPU` style offload) should
benefit far more.

## Memory

RAM watchdog (3 GiB floor) ran throughout: minimum MemAvailable 6.27 GiB, swap never touched, no kills.
VRAM peak 15,963 / 15,957 MiB. First boot at 5200 had no MCE/EDAC errors.

## Files

- `launch.sh` (10-12 launcher pointed at the local as-run config), `ram_watchdog.sh`, `strata-iq3_s.json`
- `memory-samples.csv` — 5 s RAM/VRAM samples
- `bench/` — `benchmark.log`, `results.json`, `summary.json`, per-request raw JSON, `engine-startup.log`,
  `initial-health.json`, `engine-sha256.txt`

Needle recall was not rerun (memory speed cannot change outputs under greedy decoding with identical weights).
