# Flash-Next on the P100 split engine (2026-12-16)

Does `strata-split-2` (Scream-P100 64a73ef, the engine beside q4e) run our Flash-Next IQ3_S faster than the live Strata 0.2.24? Asked for by the owner.

**Answer: only when there is a lot of new text to read. Recommendation: keep the live setup.**
It reads big prompts about twice as fast, but it is slower on the small steps that make up most of our real turns, half as fast on edits, and slow on pictures. Estimated over our own pi turns the two tie.
Nothing live was changed. Flash-Next went back on the cards at 8:19 PM and answered afterwards.

## Full comparison, 7:00 to 8:20 PM

Order: split, live, split, live. Two fresh starts each, pictures on for both. Both got the same prompts (23 coding steps, 323,101 new tokens). Where two numbers are shown, they are the two starts.

| | Live (Strata 0.2.24) | Split engine (arm S5) |
|---|---|---|
| Coding session, 23 steps | 921 and 910 s | **547 and 547 s** |
| Reading a 112,885-token prompt (one start each) | 247 s | **124 s** |
| First word, 1,330 to 1,380 new tokens | **5.3 s** | 6.6 to 6.7 s |
| First word, about 4,900 new tokens | 16.7 s | **8.2 s** |
| First word, 310 tokens (one evening start each) | **2.0 s** | 6.3 s |
| First word, about 70 tokens | **1.1 s** | 1.7 to 2.3 s |
| Writing inside the coding steps (median) | **38.1 and 39.8 tok/s** | 34.2 and 34.6 |
| Writing, temperature 0 (median) | 39.5 and 39.7 tok/s | 37.8 and 37.8 |
| Writing, temperature 1.0 (median) | 33.7 and 33.8 tok/s | 35.9 and 37.1 |
| Copying a file with one rename, whole job | **58 s** (57 tok/s) | 108 s (27 tok/s) |
| Picture question, first word (one start each) | **1.6 s** (encoder on a card) | 12.1 s (encoder on the CPU) |
| Start to first answer | **45 s** | 66 to 67 s |
| Lowest free RAM while loading | 17.4 GiB | 3.4 GiB |
| Lowest free RAM afterwards | 12.2 GiB | 10.4 GiB |

Checks: all passed on both (arithmetic, code, tool call, picture, hidden code in the long prompt, every edit). The only failed check of the day was `vision` on the morning's S2 start, where pictures were switched off on purpose. The `BrokenPipeError` in `server-S5-1943.log` is from shutting the server down after its last answer.

## Why the session result does not carry over to our use

The coding session adds a median of about 6,000 new tokens a step. Our real pi turns on Flash-Next since 2026-12-03 (286 turns) add a median of 326, and 76 % add fewer than 1,500. The split engine needs 6 to 7 s for anything from about 300 to 5,000 new tokens; it wins from roughly 1,400 to 2,200 tokens up.

`real_turns.py` puts those real sizes on the measured waits and writing speeds. **This is an estimate, not a run:**

| New tokens in the turn | Turns | Live | Split |
|---|---|---|---|
| under 300 | 136 | 39.9 min | 46.8 min |
| 300 to 1,500 | 80 | 49.6 min | 58.5 min |
| 1,500 to 5,000 | 37 | 29.0 min | 30.5 min |
| over 5,000 | 33 | 55.5 min | 38.9 min |
| **All** | **286** | **173.9 min** | **174.8 min** |

It does not count the edit slowdown, which would favour live. Waits between the measured sizes are straight lines; nothing was measured between 75 and 310 or between 310 and 1,329 new tokens. The turns are the sessions in `~/.pi/agent/sessions`; pricing-run workers were not looked at separately.

## Other things switching would cost
- No session save and restore that I found, so `/collaborate` would lose its saved prompt cache across swaps.
- The refusal vector is a load-time setting (`FNX_CVEC`), so the uncensored name would need its own start. Not tested.
- Not tested either: long unattended work, several chats at once.

## What it took to fit 61 GiB of RAM and these cards
- The project's 64 GB profile did not load: the RAM guard killed it at 1.3 GiB free. Loading needs about 12 GiB on top of the locked experts.
- Works: `FNX_EXPERT_DYN_GIB=10`, `FNX_EXPERT_RAM_GIB=30`, `FNX_ARENA_RESERVE_MIB=900` (512 ran out of video memory in warm-up), context 196,608.
- For the x4 slot: `--lookup 4`, `FNX_RING_X1=1`, `FNX_CLOCK_K=3`, `FNX_PREFETCH_WANT=2` (edits 22 to 28 tok/s). Each missing expert is split over both cards, so it waits for the x4 one. That is probably why edits are slow; a run with both cards on x16 would confirm it.

## Morning short rounds (one start each)
Same picture: 8 coding steps 212 to 218 s split, 371 s live; edits 22 to 28 vs 59 tok/s. All rows are in `results.jsonl`.

## Files
`run.sh` (arms: L live, S the 64 GB profile, S2 fits, S3 and S4 tuned, S5 = S4 with pictures), `evening.sh`, `bench.py`, `summary.py`, `real_turns.py`, `real-turn-sizes.json` (sizes only, no text), `picture.py`, `configs/`, `results.jsonl`, `memory.csv`, `run.log`.
Engine and its files: `~/AI/split2-test/` (13 GB). Undo: `rm -rf ~/AI/split2-test` (model files there are links; the unpacked build image may need `podman unshare rm -rf`).
