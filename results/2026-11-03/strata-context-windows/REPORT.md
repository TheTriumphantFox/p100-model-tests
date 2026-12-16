# Strata compaction and context windows, 2026-11-03

Status: finished. Windows up to 262,144 load and fill on this machine with little speed cost. Compaction with thinking
on still fails at a 20,480 cap, and `compact-thinking-off.ts` fixes the failing case tested.

## Setup

Qwen3.8 Flash-Next IQ3_S on Strata, two Tesla P100 16 GB cards, 63 GB RAM. pi 1.4.0.
`maxTokens` 20480, `reserveTokens` 20480, `fit_max_tokens` on.

## Compaction

pi's manual compaction over RPC on copies of two sessions, one attempt per row. The original session files were not
changed.

| Session copy | Thinking | Result | Requests (tokens generated) | Time |
|---|---|---|---|---|
| Minecraft | high | Failed: turn prefix summary hit the token cap | 14,018, then 20,480 (still thinking at 20,451) | 844 s |
| Minecraft | off | Succeeded, 32,070 character summary | 9,089, then 732 | 302 s |
| Texture repair delegation | off | Succeeded, 55,406 character summary | 15,212, then 1,248 | 470 s |

The Strata log for the texture repair delegation also shows a 38,537-token request reaching the 20,480 cap five times
with thinking on.

Raising `maxTokens` alone does not fix compaction. Thinking off worked in both attempts here. Summaries keep growing,
so a later compaction could reach the cap with thinking off too. That was not tested.

### With `~/.pi/agent/extensions/compact-thinking-off.ts`

The extension runs pi's own `compact()` with thinking off for the `strata`, `llamacpp` and `ling` providers. pi does
not send summary requests through `before_provider_request`, so a payload edit cannot do this.

| Check on a session copy, session level high | Result |
|---|---|
| Minecraft compaction | Succeeded in 344 s: 9,262 + 870 tokens, no thinking lines in the server log, session level stayed high |
| One turn on the compacted copy | Answered from kept context (pack format 97) |
| File lists, with the prior compaction marked as extension-made | 28 prior paths, 0 lost |

Not tested: a summary reaching the cap with thinking off, where the extension shows an error and cancels the compaction.

## Context window sweep

Five windows, two passes (second in reverse order), one engine start per window. Thinking off, temp 0, 512 generated
tokens per sample, three samples per depth, Strata's own source and docs as the prompt. 168 samples, all 512 tokens.
No errors, and the RAM watchdog did not trip. Started 17:30, finished 20:04.

Decode tok/s, median of the 6 samples at each point:

| Depth (tokens) | 131,072 | 163,840 | 196,608 | 229,376 | 262,144 |
|---|---:|---:|---:|---:|---:|
| 20,000 | 37.4 | 37.8 | 39.0 | 36.9 | 36.4 |
| 60,000 | 37.2 | 37.1 | 37.0 | 36.6 | 36.7 |
| 110,000 | 34.1 | 34.4 | 35.1 | 34.5 | 33.5 |
| 150,000 | | 35.3 | 35.0 | 34.5 | 34.1 |
| 190,000 | | | 34.4 | 34.0 | 33.8 |
| Window - 2,048 | 35.0 | 33.7 | 33.5 | 34.3 | 32.3 |

At the same depth, doubling the window cost 1-3% on medians (20,000: 37.4 to 36.4; 110,000: 34.1 to 33.5), with a
per-depth spread of about 1 tok/s between samples. Filling the 262,144 window cost about 11% against 20,000 tokens.

| Window | Expert slots, pass 1 / 2 | Cache hit, median | VRAM free at load (MiB) | Lowest available RAM (MiB) | Estimated full read (min) |
|---|---|---|---|---|---|
| 131,072 | 10,721 / 10,589 | 91.2% | 544 / 542 | 4,075 | 5.7 |
| 163,840 | 10,466 / 10,332 | 90.8% | 542 / 544 | 5,064 | 7.2 |
| 196,608 | 10,209 / 10,209 | 90.2% | 542 / 542 | 5,099 | 8.9 |
| 229,376 | 9,956 / 9,956 | 89.8% | 542 / 542 | 5,060 | 10.4 |
| 262,144 | 9,699 / 9,699 | 89.0% | 542 / 542 | 5,222 | 12.2 |

Full read is the filled depth divided by the run's mean read speed. The run read in steps, so this was not timed as one
read. Read speed fell with depth: about 398 tok/s at 20,000-60,000, 340 by 190,000, 300 for the last stretch at
260,000. The 4,075 MiB at 131,072 appeared only in pass 2 at the deepest point, against about 5,250 MiB at the same
point in pass 1, so it is more likely other processes than the window, though that was not checked. In
`compaction/ext-second.out` compaction did not run ("Nothing to compact"), so its "lost" lists mean nothing. Two runs got fewer CUDA0 slots in pass 2 for reasons not investigated, with no visible
speed effect.

Each 32,768 tokens took about 257 expert slots, or 78 per 10,000 tokens, and VRAM free stayed flat, so the automatic
cache sizing absorbs the K/V growth.

### Not tested

- Switching conversations. Strata's docs say the engine parks the outgoing K/V in RAM. At about 13 KB per token, a full
  262,144 window would be about 3.4 GB against the roughly 5 GB available here.
- Thinking on, tool use, or real coding sessions at these depths.
- Whether answers stay good deep in a window. This measures speed and fit only.
- Windows between the five tested, or above 262,144, which need experimental rope scaling.

## Files

Raw results are in this directory: `results.jsonl`, `analysis.txt` (from `analyze.py`), `sweep.out`, `runs/`,
`compaction/`. The stopped runs are in `aborted-first-run/` and `aborted-restart-1713/`. `run_sweep.sh` stops production
Strata for its duration. The session copies used for compaction were deleted, because they held private session text
and this folder may be mirrored publicly. Only their result records and server logs remain.

## Restart at 17:13

After the user's stop, a parallel branch of the Claude Code session wrongly restarted the sweep at 17:13 as the transient
unit `strata-window-sweep`. It was stopped at about 17:14, after loading the 131,072 window, and produced no decode measurements.
Its files (one load record) are in `aborted-restart-1713/`.

## Outcome

Production moved from 131,072 to 196,608 at 21:20 the same evening. On the first load: 39 s to the first reply, 540 MiB of
VRAM free, 4,669 + 5,489 expert slots. Real sessions at this window are not covered by this report.
