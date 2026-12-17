# Qwen4-35B-A3B on two P100s: q4e, Strata 0.2.32 and the P100 kernels against our live setup

the test box, 2026-12-15, 9:50 to 11:58 PM Eastern. Same model everywhere (Unsloth UD-Q4_K_XL), 131,072 context, two Tesla P100 16 GB (x16 and x4).

## Answer

**q4e is the fastest by a clear margin, and passed every check.** Against the live setup (Strata 0.2.28) it writes 1.8x as fast, edits code 2.8x as fast, reads prompts 1.8x as fast, and finished the 23-turn coding session in 229 s against 389-393 s. Hopping between two chats costs it nothing extra.

- **Strata 0.2.32: a tie** with our engine once both have the new draft layer. No speed reason to install it.
- **New draft layer alone (arm M): small.** +1 % on normal writing, +4 % on greedy, +1 % on edits, +5 to 6 % in the coding session.
- **P100 kernels: second place.** 1.4 to 1.7x our writing speed, and the one-card setup leaves a whole P100 free.

Nothing live was changed. Flash-Next was back and answering at 11:58 PM.

## Setups

| Arm | What |
|---|---|
| B | live: Strata 0.2.28 server, engine 0.1.77, draft layer from 12-04 |
| M | B with Qwen's 12-07 draft layer, nothing else |
| N | Strata 0.2.32, engine 0.1.81, 12-07 draft layer |
| K1 | Strata 0.2.25 + zzzprojectpage P100 kernels + DFlash2 drafter, card 0 only (the author's setup) |
| K2 | same kernels, both cards, 12-07 MTP drafter |
| Q | q4e (Megla123/Scream-P100 64a73ef), one-chat profile, card-to-card copies through RAM (`Q4E_XCHG=host`) |
| Q4 | q4e, four-chat profile, same otherwise |

## Speed (first start / second start)

Run order B Q K1 K2 M N N M K2 K1 Q B, a fresh start each time. Rates are tok/s, means over the prompts.

| | Writing, temp 1.0 | Writing, temp 0 | Code edits | Session: writing | Session: reading | Session: waiting for first tokens | Session: total | Tokens written |
|---|---|---|---|---|---|---|---|---|
| B | 69.3 / 69.3 | 73.0 / 72.9 | 111 / 112 | 69.7 / 68.7 | 905 / 907 | 356 / 356 s | 393 / 389 s | 2562 / 2285 |
| M | 70.2 / 70.3 | 75.6 / 75.6 | 112 / 113 | 73.0 / 72.8 | 906 / 907 | 356 / 355 s | 391 / 386 s | 2553 / 2256 |
| N | 70.5 / 70.8 | 75.9 / 76.1 | 112 / 113 | 73.2 / 73.0 | 907 / 906 | 356 / 356 s | 391 / 388 s | 2553 / 2330 |
| K1 | 96.2 / 99.8 | 102.4 / 105.7 | 188 / 189 | 89.1 / 90.9 | 1074 / 1077 | 300 / 299 s | 339 / 336 s | 3424 / 3289 |
| K2 | 105.3 / 104.3 | 110.2 / 109.7 | 183 / 184 | 107.8 / 108.8 | 1129 / 1125 | 286 / 287 s | 318 / 315 s | 3539 / 3117 |
| **Q** | **123.1 / 123.3** | **141.9 / 142.0** | **306 / 307** | **113.0 / 112.9** | **1654 / 1656** | **195 / 195 s** | **229 / 229 s** | 3871 / 3871 |

Q4 had one quick start: 123.4, 142.0 and 307, the same as Q.

## Checks (first start of each arm)

Arithmetic, code, tool call, picture and a code hidden in a 112,855-token prompt: **all passed on B, M, N, K1, K2 and Q.** All edits in the full run came back correct. Q4 was checked on edits and hopping only.

First token on the 112,855-token prompt (one read each): K2 61.0 s, Q 66.3 s, K1 94.7 s, N 97.0 s, B and M 97.1 s.

Garbled tool-call text over both coding sessions (46 turns an arm): B 1, M 1, N 1 (the same turn, same text), K2 1, K1 0, Q 0. Too few to rank the engines. 0.2.32 does not fix the one the live engine writes.

## Hopping between two chats (`hop.py`, one start each)

Chat A is about 36k tokens, chat B about 28k.

| First token | B | K2 | Q | Q4 |
|---|---|---|---|---|
| A, new | 32.6 s | 26.6 s | 20.4 s | 22.6 s |
| B, new | 26.4 s | 22.5 s | 16.1 s | 17.7 s |
| back to A | 0.32 s | 0.31 s | 0.37 s | 0.38 s |
| back to B | 0.29 s | 0.30 s | 0.42 s | 0.43 s |
| both at once: second chat starts after | 3.7 s | 2.4 s | 1.9 s | 0.4 s |
| both at once: all done in | 6.4 s | 4.3 s | 3.4 s | 2.6 s |

Every arm kept both chats. The one-chat profile only makes the second request wait its turn. The four-chat profile reads about 10 % slower and serves both together (84 and 90 tok/s each). Only two chats were tried; four were not.

## Cost

| | Up in | Card memory | RAM left, lowest in the full test | Average power, both cards |
|---|---|---|---|---|
| B | 20-21 s | 13.4 + 14.8 GiB | 27.7 GiB | 276-289 W |
| K1 | 12 s | 15.7 GiB + 0 | 26.7 GiB | 209-212 W |
| K2 | 19 s | 11.9 + 14.5 GiB | 25.0 GiB | 226-231 W |
| Q | 22-23 s | 16.0 + 16.0 GiB (full) | 33.6 GiB | 309-316 W |

Loads were warm (model files already in the page cache). No GPU errors in the kernel log.

## What muddies the comparison

- **Output length.** Q wrote about 60 % more tokens than B in the coding session, K1 and K2 about 40 %, mostly thinking (it thought on 20 of 23 turns, B on 13). Replies were capped at 256 tokens. So Q's total time understates its lead. Why it thinks more is not settled: the older servers (Q v0.2.9, K 0.2.25) are one candidate, sampling another.
- **Cache precision.** q4e keeps its context at f16, the others at int8. That favours q4e on quality, not on speed.
- **Quality was only spot-checked.** Five checks, the edits and 46 coding turns are not a quality benchmark, and no long unattended job was run on q4e.
- **q4e's card-to-card copies** went through RAM. Direct copies were not tried.
- K1 uses another drafter (DFlash2) than K2, so K1 against K2 is not a pure one-card, two-card comparison.

## Found along the way

- **Kernels + DFlash2 on two cards crashes**: `native ERR dflash2: the taps buffer moved after capture`, and requests fail. It looks like a bug in that project when the model is split across cards. K2 uses the MTP drafter instead, which ran clean. Config kept as `configs/K2-dflash2-crashes.json`. Not reported upstream.
- q4e's setup rewrites the first model file in place, so it was given its own copy.

## Went live 2026-12-16

The owner said yes; `model-swap qwen4` and pi's `qwen4` run q4e's four-chat profile since 5:32 AM (`~/AI/q4e/`, `q4e-qwen4.service`). Checked through pi: thinking off, low and high, a picture, a bug found and fixed, file reading, two coding jobs at once, swaps both ways. Undo: `~/AI/q4e/undo-switch.sh --yes`.


- The uncensored twin (a refusal vector on Strata) does not carry over. Strata 0.2.28 stays for it (`model-swap qwen4-uncensored`, :8087); q4e can also run an abliterated model file, untested here.
- Both cards are full, so nothing else can use them while it is loaded. `model-swap` already clears them.
- Still untested: a long unattended job such as /run-clock.

## Files and cleanup

- `bench.py`, `hop.py`, `run.sh` (always puts Flash-Next back), `summary.py` (prints the speed table), `configs/`, `results.jsonl`, `hop.jsonl`, `memory.csv`, `run.log`, logs per start, `quick-pass/` (first short pass, with K3 = K2's setup on one card).
- Engines: `~/AI/q4e-test/` on the test box. q4e's parts moved to `~/AI/q4e/` and `~/models/qwen4-35b-a3b/q4e/` on 2026-12-16, with links left behind. What remains only serves the other arms; `data-232/` is the big one at 25 GB.
- Remove the test leftovers: `rm -rf ~/AI/q4e-test` (the links go, the live q4e stays).
