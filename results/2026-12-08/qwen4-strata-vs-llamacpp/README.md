# Qwen4-35B-A3B UD-Q4_K_XL: Strata 0.2.28 against llama.cpp b12992 (2026-12-08)

**Answer: Strata 0.2.28 is faster everywhere on our exact files, by about 1.4x on short replies, 1.5 to 1.7x on decode at depth, 2 to 4x on prompt reading, and 2.4x on the whole agent session. It costs about 26 GiB more host RAM and loads 10 to 20 s slower. Every check passed on both.**

Same GGUF files (our `~/models/qwen4-35b-a3b/UD-Q4_K_XL`, hashes match Strata's pins), same requests, same sampling
(temperature 1.0, top-p 0.95, top-k 20, seed 1234, reasoning effort high), both P100s free of anything else.
Four fresh starts in the order L1 S1 S2 L2, 5:19 to 6:16 AM Eastern. Flash-Next (strata.service) was back up at 6:16 AM.

- L = llama.cpp b12992, `llama-qwen4.service` (:8083), 128k context, MTP 2, vision on.
- S = Strata 0.2.28 (`~/AI/Strata-0.2.28`), its own setup config (`config-used.json`): 128k, int8 KV, 32k KV kept on the GPU, vision, MTP on, test port 8093.

## Speed

| | L1 | L2 | S1 | S2 |
|---|---|---|---|---|
| Short replies (512 tokens), median decode tok/s | 49.7 | 50.9 | 66.9 | 70.1 |
| Agent turns 2.5k to 20k: decode tok/s | 50.7 | 53.9 | 71.6 | 70.8 |
| Agent turns 20k to 50k: decode tok/s | 47.1 | 49.5 | 69.1 | 72.7 |
| Agent turns 50k to 80k: decode tok/s | 37.3 | 41.7 | 63.2 | 59.3 |
| Agent turn about 117k: decode tok/s | 34.6 | 35.5 | 62.8 | 59.1 |
| Prompt reading 2.5k to 20k (new tokens/s) | 471 | 512 | 714 | 717 |
| Prompt reading 20k to 50k | 401 | 432 | 957 | 960 |
| Prompt reading 50k to 80k | 301 | 319 | 904 | 907 |
| Prompt reading at about 117k | 239 | 251 | 970 | 971 |
| Whole agent session, 23 turns (wall s) | 991 | 928 | 396 | 390 |
| Needle at 112,855 tokens: time to first token | 340 s | | 97 s | |
| Needle: decode tok/s | 39.2 | | 71.4 | |

Prompt reading is new (uncached) prompt tokens over time to first token, so it includes the start of thinking; both engines reuse the shared prefix between turns about the same way.
The two starts of each engine agree within about 5 %, so the gaps above are real, not start-to-start noise. L2 ran a little faster than L1, likely a warmer page cache.
Strata does not slow with depth the way llama.cpp does: at about 117k it keeps 85 % of its short-reply decode, llama.cpp keeps 70 %.

## Checks (first start of each)

All pass on both: 17 x 23 (391), is_prime code, tool call (get_weather, Springfield), vision (red circle, 47), needle (6142).
The "60k" needle in bench.py is really 112,855 tokens (the filler runs about 22 tokens a line); the name stayed, the number above is the true one.
Agent turns behave alike: tool calls on 20 to 22 of 23 turns in every start, the same mix of grep, read_file and run.

## Cost

| | llama.cpp | Strata 0.2.28 |
|---|---|---|
| Load to first answer | 14 s, 23 s | 36 s, 28 s |
| VRAM after load (GPU0, GPU1) | 14.3, 15.4 GiB | 13.4, 14.8 GiB |
| Peak VRAM during the bench | 14.4, 15.4 GiB | 13.6, 14.9 GiB |
| MemAvailable while loaded | 56.5 GiB | 30.5 GiB |
| Lowest MemAvailable in the whole run | | 26.7 GiB |

Strata holds the experts in RAM (about 20 GiB, part locked for the GPU) plus an 11 GiB conversation cache
(`--conversation-cache-mib N` in the config's args lowers it). It runs its engine at nice +5 because of the Radeon iGPU.
Disk: `~/AI/Strata-0.2.28` plus `~/AI/Strata-0.2.28-data` (about 25 GB, trunk40 view and expert pack) and `~/models/qwen4-35b-a3b/mmproj-BF16.gguf`.

## Things to know

- **Reasoning effort:** llama.cpp's Qwen4 chat template takes only `low`, `high` or `xhigh` and answers 400 to `medium`; Strata accepts `medium`. A first run at 5:16 AM sent `medium` and every llama.cpp request failed; it was stopped and is kept in `aborted-medium-0516/`. pi's `qwen4` provider never sends a reasoning effort (`supportsReasoningEffort: false` in `~/.pi/agent/models.json`), so pi is not affected.
- **Card roles:** setup picked Main = GPU 1 (the x4 slot), Helper = GPU 0, the same as the live Flash-Next.
- **Setup on free cards** changed two things from the first setup (made while Ling held the cards): KV kept on the GPU 4096 to 32768 tokens, and vision wired in, but on the CPU (`"gpu": false`) though `--vision gpu` was asked. Vision still took about 1 s on a small picture.
- **MTP:** the config says MTP on with spec 3, but the server log never says whether drafting fired; not confirmed either way.
- Strata caps thinking at 3072 of a 4096-token reply so the answer has room (`"answer_room": false` turns it off).
- Nothing live was switched: `model-swap qwen4` and the `qwen4` pi provider still run llama.cpp.

## Files

`ab.sh` (the A/B), `go.sh` (setup re-run, then ab.sh), `bench.py` (one start), `results.jsonl` (every request), `bench-*.out`,
`strata-S*.server.log`, `memory-samples.csv` (5 s RAM and VRAM samples), `ab.log`, `config-setup1.json` and `config-used.json`
(Strata's config before and after the setup re-run), `strata-setup.log`, `strata-setup-2.log`.

## Switched (2026-12-08 6:30 AM, the owner's go)

`model-swap qwen4` now starts `strata-qwen4.service` (Strata 0.2.28, this config, **:8083**, its own `.xdg-config`, log `~/AI/Strata-0.2.28/terminal/server-8083.out`).
pi's `qwen4/qwen4-35b-a3b` provider is unchanged apart from its label (same URL; Strata answers to pi's model name).
llama.cpp is still there as `model-swap qwen4-llama` (llama-qwen4.service, same port). Checked after the switch: model-swap up in 30 s,
arithmetic, tool call, vision, and a pi turn that read a file with a tool (7 s). `SuccessExitStatus=1` in the unit, since Strata's server exits 1 on a normal stop.
Undo: `cp ~/.local/bin/model-swap.bak-pre-strata-qwen4-20261208 ~/.local/bin/model-swap` and
`cp ~/.pi/agent/models.json.bak-pre-strata-qwen4-2026-12-08 ~/.pi/agent/models.json` (the unit can stay or go).
