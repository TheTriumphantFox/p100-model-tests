# Ling-3.2-air: the RoPE fix (llama.cpp #33079) and Vultr's smaller IQ3_M, 2026-12-08

Run unattended 8:02 to 9:06 PM Eastern on the test box's two P100s (`run_all.sh`, unit `ling-ab-20261208`), after
Minecraft closed. Same flags in every round: `-c 131072 --parallel 1 -fa on --load-mode none --jinja`, no vision,
sampling from the GGUF (temp 1.0, top-k 20, top-p 0.95). Every request had a fresh nonce, so no prompt cache.

Builds:
- old: `~/llama-cuda12-qwen4` (b12992, a274a39), the build `model-swap ling` uses.
- fix: `~/llama-cuda12-ling-fix`, the same commit plus `ling-rope-33079.patch` (the runtime diff from the issue,
  22 lines in `src/models/bailingmoe3.cpp`), built by `build_llama_cuda12.sh` with `PATCH=`.

Files: bartowski IQ3_M (69.3 GB, two parts) and Vultr IQ3_M (59.7 GB), both on the Seagate.

## Results

| round | load | VRAM (card 0 / 1) | RAM | story decode | AIME 2025 I #5 (answer 279) | 20k-token summary: prompt / decode |
|---|---|---|---|---|---|---|
| old + bartowski | 495 s | 15.0 / 15.2 GB | 40 GiB | 22.5, 22.4 | no answer: hit 16,384 tokens (12.4 min), 6.5 % repeats | 124.1 / 21.6 |
| fix + bartowski | 495 s | 15.0 / 15.2 GB | 41 GiB | 22.3, 22.2 | right, 6,245 tokens (4.7 min); right, 2,743 (2.1 min) | 124.2 / 21.4 |
| fix + Vultr | 330 s | 15.0 / 15.0 GB | 33 GiB | 23.5, 23.6 | right, 3,185 tokens (2.3 min); right, 7,530 (5.4 min) | 136.1 / 22.4 |

Repeat share is the part of the output's 8-word sequences that repeat an earlier one (the issue tester's measure).

## What it says

- **The fix ends the runaway thinking on this problem**: 0 of 1 unfixed, 2 of 2 fixed (both answers checked by
  hand: N = 2304 by sound working). That is three attempts, so it agrees with the issue thread rather than proving
  it alone. The unfixed attempt's text wasn't saved (only its last 300 characters; full outputs from round 2 on),
  so whether it looped tightly or wandered is unknown; 6.5 % repeats is far below the 69-84 % the issue tester saw.
- **The fix costs nothing measurable here**: story decode 22.2-22.3 vs 22.4-22.5, summary prompt 124.2 vs 124.1.
  The tester's ~10 % loss was Vulkan on an AMD card.
- **Vultr's file is a little faster and much lighter**: decode +5 %, prompt +10 %, 8 GiB less RAM, loads 2.75 min
  sooner, and it solved the problem both times. My guess before the run was +15-25 % decode; it came in well under.
- Not measured: quality beyond one math problem and one summary; vision with the fix (the issue says pictures are
  only partly covered); long agent sessions (the 12-07 clock test is the real proof).

Files: `results.jsonl` (one line per request), `outputs/` (full thinking and answer, rounds 2 and 3),
`progress.log`, `server-*.log`, `ling_ab.py`, `serve.sh`, `run_all.sh`.
