# Ling 3.0 Flash IQ3_M: MTP on vs off (2026-10-29)

bartowski `Ling-3.0-flash-IQ3_M` (61.5 GB) on the :8081 Ling router (upstream llama.cpp 0893ec9,
`~/llama-cuda12-ling`), 2x P100 16 GB, layer split, `--fit` with `fit-target = 2048`, 128k window
(ctx-size 131072), f16 KV, thinking off, 512 generated tokens per prompt, seed 7, model-card sampling.
GPUs held nothing else (Strata unloaded, its stray vision process stopped). One run per prompt.

The ~126k-token fill test was dropped at the user's request; `DEEP=1 python3 -I bench.py` runs it.

| prompt | MTP on: decode tok/s | drafts accepted | MTP off: decode tok/s |
|---|---:|---:|---:|
| code (LRU cache module) | 18.83 | 319 / 574 (56%) | 17.16 |
| prose (TCP congestion) | 18.05 | 316 / 583 (54%) | 18.56 |
| list (40 numbered tips) | 16.28 | 279 / 695 (40%) | 19.60 |
| **mean** | **17.72** | 50% | **18.44** |

**MTP buys nothing here: 17.7 vs 18.4 tok/s, a 4% loss that is inside the run-to-run spread
(about ±1.5 tok/s).** It only came out ahead on the code prompt, by 1.7 tok/s. With roughly half
the experts in system RAM, checking 3 draft tokens pulls in more experts per step than checking
one, and acceptance of 40-56% does not pay for that. On the all-GPU dense 27B the same mechanism
gave 1.74x (see candidates-round2).

GPU memory: MTP on 15.5 / 13.6 GB, MTP off 14.1 / 14.1 GB (the draft context sits on CUDA0).
Prefill numbers in results.jsonl are from 4-53-token prompts and mean nothing; the earlier pi smoke
test measured ~94 tok/s prefill on a 7k prompt with MTP on.

Files: `bench.py`, `results.jsonl`, `bench.log`.
