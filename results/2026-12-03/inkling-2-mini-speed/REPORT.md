# Inkling 2 Mini speed: layout, FA, KV type, thinking effort

2026-12-03, 12:39 PM to 1:32 PM (Eastern), the test box, two P100s, b12940 build in `~/llama-cuda12-inkling`,
UD-Q4_K_XL. Asked for after the clock run ("if we can get the speed up, it sounds like it might be usable").
The :8080 router and `serve-inkling.sh` were not touched; `llama-inkling.service` stayed stopped.

## Result
**The depth falloff was the layer split, not attention.** Keeping every layer and all KV on card 0 and
sending only the run-once experts to card 1 (layout C2) gives 28.1 tok/s shallow, 25.2 at 32k and 22.8 at 64k.
The served layout gives 23.3 / 10.8 at 32k (and about 6 at the clock run's ~100k).

C2 flags: `-sm layer -ngl 99 -ts 1,0 -ot 'blk\.([0-5]|1[89]|2[0-3])\.ffn_.*_exps=CUDA1' -fa on`.
At 128k with f16 KV the server loads at 13.0 GB on card 0 and 8.9 GB on card 1 (served layout: 14.4 + 7.9).

## llama-bench (`-p 512 -n 128`, 2 reps; 64k rows 1 rep)

| layout | pp512 | tg128 | pp512 @ 32k | tg128 @ 32k | tg128 @ 64k |
|---|---|---|---|---|---|
| A: served (`-ts 42/6`, experts blk 0-11 on card 1), FA on | 275.7 | 23.3 | 223.1 | 10.8 | |
| B: A with FA off (`-ub 128`; default ub ran out of memory) | 156.7 | 22.3 | 64.3 | 9.7 | |
| C: loop core (blk 6-17) experts on card 0, `-ts 42/6` | 287.2 | 24.4 | 230.5 | 11.0 | |
| **C2: all layers and KV on card 0 (`-ts 1/0`), run-once experts on card 1** | **321.7** | **28.1** | **257.9** | **25.2** | **22.8** |
| C2 + q8_0 KV | 320.5 | 26.8 | 256.9 | 23.9 | 21.6 |
| D: A + q8_0 KV | 269.4 | 22.9 | 220.7 | 13.8 | |

Files: `A-fa1.md`, `B-fa0*.md`, `C-core0.md`, `C2-core0-alllayers0.md`, `C2-d64k-*.md`, `C2-d32k-q8_0.md`, `D-q8kv.md`.

Why: the verbose load (`verbose-A.log`) shows `-ts 42/6` puts logical layers 43-47 (the last loop pass)
with their KV and recurrent state on card 1, while their weights alias to blocks on card 0. Moving the loop
core's experts alone (C) did nothing; keeping all attention, KV and recurrent state on one card fixed it.
The SWA cache is correctly small (1536 cells, 40 layers); 8 full-attention layer visits hold the long KV.
FA is not the culprit: off is slower at every depth. q8_0 KV helps the split layout (D) but costs about 5%
on C2, so f16 while it fits.

## Thinking effort (C2 server at 128k, `effort.py`, one coding prompt, max 6000 tokens, temp 1.0)
`reasoning_effort` in the request body reaches the template: a bogus value returns the template's 500.
The template default is 0.9 (high). Decode held 26.8-27.0 tok/s throughout.

| effort | tokens (2 replies) | finished | wall |
|---|---|---|---|
| low (0.2) | 3126, 2478 | both | 117 s, 92 s |
| medium (0.7) | 6000, 4181 | 1 of 2 | 224 s, 155 s |
| high (0.9) | 6000, 6000 | 0 of 2 (all thinking, no answer) | 224 s each |

Answer quality: low rep 0 correct; low rep 1 buggy (`-printf ... -print0` lists files twice, `head -n` on
NUL data); medium rep 1 wrong (never sorts). Two replies a level is too few to rank quality; the token cost
is clear. Effort sits early in the prompt, so changing it mid-session drops the prompt cache.
The server also has `--reasoning-effort LEVEL` to set a default. Whether pi sends `reasoning_effort` is still
unchecked.

## Not done
- `serve-inkling.sh` still has the old layout. Changing it (C2 flags, maybe `--reasoning-effort low`) waits for the owner.
- pi `contextWindow`, a newer llama.cpp, drafters (`draft-dspark`, `draft-dflash2` are in this build).
- C2 at 100k+ depth, and above 128k context (card 0 has ~3 GB spare at 128k f16).

## Applied 4:22 PM (the owner's go)
`serve-inkling.sh` now runs C2 with `--reasoning-effort low` (old script `serve-inkling.sh.bak-pre-c2-20261203`);
`llama-inkling` restarted, healthy at 13.0 + 8.9 GB.

pi check through a logging relay on :8083 (scratch copy of models.json, real config untouched): pi sends
`reasoning_effort: "medium"` on every request when no `--thinking` is given, which overrides the server
default. The task (read 7 files, write a table and a paragraph, run `wc -l`) took 5 requests and 75 s;
decode 26.4-27.1 tok/s up to 7.3k context, prefill ~280 tok/s; the output was correct.

## Moved to b12969 at 4:36 PM (the owner's yes)
`serve-inkling.sh` now sets `ROOT=/home/hm/llama-cuda12-inkling-b12969` (backup `serve-inkling.sh.bak-pre-b12969-20261203`);
unit description updated (backup `llama-inkling.service.bak-20261203`). Same VRAM (13.0 + 8.9 GB); one short reply
decoded 30.0 tok/s (b12940 gave 27). b12969's bench numbers are in `../new-engines/REPORT.md`.
