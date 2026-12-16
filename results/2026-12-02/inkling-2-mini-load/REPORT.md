# Inkling 2 Mini on the two P100s: load check and speed (2026-12-02, evening)

**Answer:** Unsloth `UD-Q4_K_XL` (Mainline_Support layout, 17.63 GB) loads and answers correctly on
llama.cpp b12940 built for sm_60 (`~/llama-cuda12-inkling`). The default layer split is the wrong
one for this model; a hand split makes it 1.4x faster shallow and 1.9x faster at depth.

## Files
- Model: `~/models/inkling-2-mini/Inkling-2-Mini-UD-Q4_K_XL.gguf`, SHA-256 `e6427665...3cd3` (matches HF)
- Vision: `~/models/inkling-2-mini/mmproj-F16.gguf`, SHA-256 `3bff75ff...2c5f` (matches HF), not loaded in these tests
- Build: llama.cpp b12940 (`89a6a47`), `build_llama_cuda12.sh` with `OUT=~/llama-cuda12-inkling REF=b12940`

## Why the default split is slow
llama.cpp unrolls the looped core (blocks 6-17, 3 passes) into 48 layers. `-sm layer` cuts those 48
in half at layer 25, but passes 2 and 3 share pass 1's weights, so nearly all weights land on card 0
(14.9 GB vs 3.8 GB) while the KV cache for layers 25-41 sits on card 1. Every token then moves data
between the cards. Keeping layers 0-41 on card 0 (`-ts 42,6`) and parking some expert tensors on
card 1 with `-ot` fixes it.

## Results (generation tok/s, f16 KV, flash attention on, all on GPU)

llama-bench, tg64, 2 reps:

| split | d0 | d2048 | d6144 | d12288 | d32768 |
|---|---:|---:|---:|---:|---:|
| default (`-ts 1/1`) | 18.03 | OOM | | | |
| `-ts 42/6` | 25.92 | OOM | | | |
| `-ts 42/6 -ot blk.0-5 experts=CUDA1` | 25.35 | 20.59 | 18.62 | 16.16 | 11.20 |

llama-server, fresh random prompts (`measure.py`), plus 4 fixed questions read by hand:

| run | ctx | VRAM card 0 / 1 (MiB) | gen @~0 | prefill (~2.8k) | gen @depth |
|---|---:|---|---:|---:|---|
| default fitter | 32768 | 14947 / 3825 | 17.4 | 216 | 6.6 @ 12.5k |
| `-ts 42,6 -ot blk.0-5` | 65536 | 15463 / 4411 | 25.0 | 289 | 12.4 @ 24.9k |
| `-ts 42,6 -ot blk.0-11` | 131072 | 14423 / 7949 | 23.6 | 272 | 12.0 @ 24.8k |

All twelve answers were correct and on task (17x23=391 with working, iterative Fibonacci, GFCI
explanation, the eight planets). Thinking is on by default (reasoning text returned).

## Notes and confounds
- Load took 6-7 s each time; the file was in page cache from the download, so a cold load is untested.
- Generation still falls with depth (25 -> 11 tok/s by 32k) with only 4 full-attention blocks; the
  window layers do use the small SWA cache (`llama_kv_cache_iswa`). Cause not found; I think it is the
  attention kernel on sm_60 (relative-position terms), unmeasured.
- The 128k layout costs about 6% shallow speed versus the 64k one (23.6 vs 25.0), same at depth.
- Not tried: q8_0 KV (slow on these cards per earlier tests), the DSpark drafter (needs PR #32218),
  the ggml-org Q8_0 file, vision.

## Recommended serve line
```
LD_LIBRARY_PATH=~/llama-cuda12-inkling/lib ~/llama-cuda12-inkling/bin/llama-server \
  -m ~/models/inkling-2-mini/Inkling-2-Mini-UD-Q4_K_XL.gguf --jinja -c 131072 \
  -sm layer -ngl 99 -ts 42,6 -ot 'blk\.([0-9]|1[01])\.ffn_.*_exps=CUDA1' -fa on \
  --temp 1.0 --top-p 1.0 --top-k 0 --min-p 0.0
```
Use `-c 65536 -ot 'blk\.[0-5]\.ffn_.*_exps=CUDA1'` for ~6% more speed at short context.
