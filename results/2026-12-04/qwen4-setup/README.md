# Qwen4-35B-A3B setup on the P100s (2026-12-04)

Answer first: Unsloth's UD-Q4_K_XL loads fully on the two cards at 64k context and answers correctly. In the smoke test it generated at 50 and 63 tok/s with the built-in MTP head on. The model was up 12 seconds in total.

## What is where
- Model: `~/models/qwen4-35b-a3b/` (UD-Q4_K_XL, two files, 36.2 GB; `mmproj-F16.gguf`; Unsloth's READMEs). All three files SHA-256 match Hugging Face.
- llama.cpp: `~/llama-cuda12-qwen4/` (tag b12992, commit a274a39, sm_60, CUDA 12.6), built by `~/Projects/Tests/scripts/build_llama_cuda12.sh` with `OUT=~/llama-cuda12-qwen4 REF=b12992`. Log: `build.log`.
- Serve script: `~/llama-cuda12-qwen4/serve-qwen4.sh`, port 8083, 64k context, engram table on CPU (`-ot per_layer_token_embd=CPU`), MTP depth 2, vision on. Env knobs: `CTX`, `PORT`, `MTP=0`, `VISION=0`. No systemd unit or pi provider yet.
- It shares the P100s with Strata: `systemctl --user stop strata` first, start it again after.

## Smoke test (`smoke.sh`, folder `smoke-1217`)
The server ran under `timeout 175`, so the model could never run more than 3 minutes. Strata was stopped first and started again at the end.

| | |
|---|---|
| load (files warm in page cache from the checksum pass) | 7 s |
| VRAM loaded, 64k ctx | 13,355 + 14,043 MiB |
| GFCI question, effort low | 153 tokens at 49.7 tok/s, drafts 75/154 accepted |
| is_prime, effort low | 107 tokens at 62.6 tok/s, drafts 63/86 accepted |

Both answers were correct and on task. A cold load from disk was not measured. There was no run without MTP, so whether MTP helps here is not known yet.
