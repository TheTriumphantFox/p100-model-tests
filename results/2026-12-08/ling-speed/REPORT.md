# Ling-3.2-air speed tries, 2026-12-08 evening

Setup under test: the live one since 9:36 PM (`~/llama-cuda12-ling-fix`, b12992 + #33079 patch, Vultr IQ3_M 59.7 GB,
`-c 131072 --parallel 1 -fa on --load-mode none`, fitter on). Decode from two 600-word stories (thinking off),
prompt reading from a ~20k-token summary (thinking on), `ling_ab.py`. Each try is its own server load (~5.5 min).

## Threads (llama-bench, fitter on, one load per count; pp512 / tg128)

| -t | 3 | 4 | 5 | **6 (live)** | 8 | 12 |
|---|---|---|---|---|---|---|
| tg128 | 21.4 | 22.5 | 23.0 | **23.7** | 23.7 | 22.3 |
| pp512 | 161 | 162 | 162 | 164 | 162 | 161 |

6 threads (the default) is already best; 8 ties, 12 (SMT) loses.

## Where the time goes

While decoding the cards sit at 0-7 % busy (`util-threads.log`). Threads 3 to 6 gained only 11 %, so the CPU's raw
arithmetic isn't the limit either. i think it's per-step overhead: Pascal has no CUDA graphs in llama.cpp (every
kernel launched one by one) and each layer whose experts sit in RAM hands its data card to CPU and back.
Fitter's placement at 128k (`server-base.log`, -lv 4): card 0 layers 0-12 whole (one partly), card 1 the other 30
layers' attention, about 9 of them with their experts; 21 layers' experts in RAM.

## Server settings (`run_speed.sh`, `progress.log`)

| try | story decode | summary decode | summary prompt |
|---|---|---|---|
| live settings | 23.4, 23.6 | 22.4 | 136.0 |
| `--poll 100` | 23.5, 23.6 | 22.4 | 136.0 |
| `-c 65536` | 23.9, 24.0 | 22.8 | 137.8 |
| **`-ub 1024 -b 2048`** | 23.4, 23.6 | 22.4 | **177.7 (+31 %)** |

- `--poll 100`: no change. Thread wake-up isn't the cost.
- 64k context: +2 % decode for half the context. Not worth it.
- **Bigger batches read prompts 31 % faster** at the same decode and memory fit. The one win so far.

Next: ik_llama.cpp (its own Ling RoPE fix, merged 2026-11-30; fused MoE `-fmoe`, run-time repack `-rtr` for the
RAM-side experts), built into `~/ik-llama-cuda12`.

## ik_llama.cpp (acb18b1, `run_ik.sh`, stopped after the summary)

`~/ik-llama-cuda12`, flags `-ngl 99 -ts 13,30 -ot blk.(13-33).ffn_*_exps=CPU --no-mmap -rtr -t 6 -ub 1024 -b 2048`,
fused MoE on (its default). Load about 10 min (11:51 PM to 12:01 AM; the script's "5s" is wrong because ik's
/health blocks while loading). Card 0 15.8 GB, card 1 15.1 GB, RAM 33 GiB.

| | story decode | summary decode | summary prompt | summary |
|---|---|---|---|---|
| ik_llama.cpp | 10.9, 10.9 | 8.9 | 138.5 | **word salad** to the 6,144 cap ("which which what the ...") |

**Dead end on this rig:** half mainline's decode, and the long-context output is broken (its own Ling RoPE fix or
something else in ik's bailingmoe3 path doesn't hold on Pascal). Not chased further. `~/ik-llama-cuda12` can go.

## Verdict

The only win is `-ub 1024 -b 2048` (prompt reading +31 %). Decode stays ~23.5 tok/s, held back by per-step
overhead with the cards nearly idle; none of threads, polling, context or ik moved it.

## Live, 2026-12-09 6:40 AM (the owner's go)

`serve-ling.sh` now passes `-ub 1024 -b 2048` (backup `serve-ling.sh.bak-pre-ub1024-20261209`). Checked through
`model-swap ling`, vision on: loaded in 341 s, 15.1 GB per card; text answer right; a red-circle picture described
right; 20k summary prompt 174.3 tok/s, decode 21.7, clean. Flash-Next back and answering at 6:47 AM.
`~/ik-llama-cuda12` deleted (rebuild: `REPO=https://github.com/ikawrakow/ik_llama.cpp OUT=... build_llama_cuda12.sh`, ~10 min).
