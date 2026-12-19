# Qwen4-35B-A3B: UD-Q4_K_XL vs UD-Q8_K_XL on the owner's own text (2026-12-18)

**Answer: on the owner's text the two quants are a tie. Q4 predicts the text as well as Q8 (perplexity within error, Q4 slightly lower on both). They pick a different top word 9 % (English) and 6 % (code) of the time, but neither is more right on average.**

Method: llama.cpp b12992 (a274a39) `llama-perplexity`, CPU-only build (`~/llama-cpu-ppl-src`), -c 2048, -t 6. Q8 run first with `--kl-divergence-base`, then Q4 scored against it. Flash-Next stopped 10:37 to 10:45 AM (the owner's yes), restored and answering after. Lowest MemAvailable 49.5 GiB.
Text: `english.txt` (the owner's own web copy, work notes and story notes; 4 chunks) and `code.txt` (the owner's Python and JavaScript projects; 5 chunks). About 4k and 5k scored tokens. Both texts stay private and are not in this repo.
Q8 = `UD-Q8_K_XL` shard 1 + the Q8_0 PLE shard (Unsloth names it `UD-Q6_K_XL-00002`; symlinked in `q8/`). Q4 = the original `UD-Q4_K_XL` files.

| | English | code |
|---|---|---|
| perplexity Q4 / Q8 | 6.861 / 6.875 | 3.410 / 3.433 |
| ratio Q4/Q8 | 0.998 ± 0.005 | 0.993 ± 0.004 |
| mean KL, Q4 from Q8 | 0.038 | 0.026 |
| median KL | 0.018 | 0.005 |
| same top word | 91.0 % | 93.9 % |
| RMS change in the right word's probability | 4.8 % | 4.3 % |

Limits: Q8 is the yardstick, not BF16; perplexity measures predicting text, not reasoning or long agent work; small sample (9 chunks). Strata's own probe vs BF16 agrees in direction (top-1 Q4 97.69 %, Q8 97.97 %).
Logs: `q8-*.log`, `q4-*.log`, `run.log`, `mem.txt`. The KL base files (4.3 GB) were deleted after the run.
