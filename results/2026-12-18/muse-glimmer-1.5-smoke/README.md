# Muse-Glimmer-1.5-30B on the P100s: first run (2026-12-18 evening)

**Answer: it runs and passes 5 of 5 (answer, code, tool call, picture, 29k needle) on llama.cpp master e922afc,
with two P100 workarounds. About 14 tok/s writing, ~200 tok/s prompt reading at depth.** Nothing live changed;
Flash-Next was put back after every run and answered afterwards.

## Model
- unsloth/Muse-Glimmer-1.5-30B-GGUF, released this afternoon. Dense 28B (not MoE), 52 layers, 32 heads / 2 KV heads,
  sliding window 2048 on 3 of every 4 layers, 1M context, thinking on, Apache-2.0, vision (image + video).
- Files in `~/models/muse-glimmer-1.5-30b/`: UD-Q4_K_XL (15.7 GB) + mmproj Q8_0 (2.1 GB), SHA-256 match HF (`SHA256SUMS.hf`).
- Whole model on the cards: 7.9 + 8.1 GB at 32k context, so lots of room for more context.

## Builds
- Text runs on our b12992 build (`~/llama-cuda12-qwen4`); the arch was already there for Glimmer 1.
- Glimmer 1.5 vision needs llama.cpp PR #35153 (merged 4:20 PM today, in no release yet): built master e922afc into
  `~/llama-cuda12-glimmer`. podman was down (installed kernel 7.3.9, running 7.3.8, no overlay module), so the build ran
  with a throwaway vfs store via `CONTAINERS_STORAGE_CONF` (deleted afterwards).

## Two P100 workarounds (master e922afc)
1. `GGML_CUDA_DISABLE_FUSION=1`: without it the server aborts at warmup, "too many resources requested for launch" in the
   fused rms_norm to q8_1 kernel (new since b12992; Pascal runs out of registers). Costs nothing measurable: 14.4 vs 14.2 tok/s.
2. `--no-mmproj-offload`: with the vision encoder on CUDA, a picture makes the model write "RRRR..." to the cap (HTTP 500
   from the reply parser), and the server stays damaged: the 29k needle after it failed the same way, while 16k and 24.6k
   passed in a run where the picture came last. With the encoder on the CPU the picture is right and the needle after it
   passes. CPU encode of a small picture: picture + prompt read in about 5 s.

## Numbers (smoke-master-vision-cpu.json)
| test | result | notes |
|---|---|---|
| 17 x 23 | 391 | |
| is_prime | correct | 1,211 tokens incl. thinking, 86 s |
| tool call | get_weather {"city":"Springfield"} | |
| picture | "red circle ... 47" | encoder on CPU |
| needle 29,196 tokens | 6142 | prompt 197 tok/s, 177 s |
| writing speed | 14.3 tok/s (13.9 at 29k deep) | dense 28B; Qwen4 on q4e is 123 |

## Behaviour seen
- It thinks a lot and often copies the input back out in its thinking before answering (the 1k-8k sweep in `diag-fa-on.json`
  ran out of a 600-token cap that way; with 3,000 it answered). Give it a generous max_tokens.
- Sampling from the GGUF: temp 1.0, top-k 64, top-p 0.95.

## Files
`run.sh` (stops Strata, serves on :8088, always restarts Strata), `smoke.py` (copied from 2026-12-04), `diag.py` (length sweep),
`server-*.log`, `smoke-*.json`, `diag*.json`. Failed runs kept: `server-master-vision.log` (fusion crash),
`smoke-master-vision-nofusion.json` (CUDA vision garbage).

## Not done
Not added to `model-swap` or pi; no accuracy benchmark; no long-context speed curve; dflash draft model untried.
