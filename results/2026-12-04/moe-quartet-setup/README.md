# Four new MoE models set up for trying and clock runs (2026-12-04 evening, the test box)

the owner's ask (9:27 PM): set up Qwen4-35B-A3B, Nemotron 3.5 Bolt, Kolibri-1 and Ling-3.2-air, context above
100k or as much as runs comfortably, free some RAM, and have all four ready for the clock test.

## How to use them

```
model-swap qwen4|nemotron|kolibri|ling   # stops Strata and the others, starts one, waits until it answers
model-swap status                        # what runs, VRAM per card
model-swap strata                        # back to Flash-Next (pi's default; the pricing run needs it)
```

pi providers (in `~/.pi/agent/models.json`, backup `models.json.bak-pre-moe-quartet-2026-12-04`):
`qwen4/qwen4-35b-a3b`, `nemotron/nemotron-3.5-bolt`, `kolibri/kolibri-1`, `ling/ling-3.2-air`.
For a clock run: `model-swap <name>` first, then `/run-clock <id>` (its preflight checks the server answers).

Everything runs on `~/llama-cuda12-qwen4` (b12992), the only build that knows all four archs.
Serve scripts there (`serve-<name>.sh`), user units `llama-<name>.service` (off at boot; each
conflicts with Strata, Inkling and the other three, so starting one stops the rest).
The pricing run's `run_pi.sh --warm` starts Strata, which stops any test model.

## Results (smoke tests 9:30-11:10 PM, `smoke.py`, one run each)

All four pass every check: arithmetic, code, a tool call, vision where they have it, and a needle
at ~57-60k tokens deep (the "needle_32k" label undercounts; the filler came out at 20 tokens a line).
pi drove each through a real bash tool call (`pi -ne -p --model <provider>/<id>`, all said "Friday"),
and `rc start <id> --dry-run` passed for Ling and Nemotron.

| model | context | VRAM (card 0 / 1) | load | decode, short | decode at ~58k | prefill at ~58k | RAM held |
|---|---|---|---|---|---|---|---|
| Qwen4-35B-A3B | 128k (was 64k) | 14.3 / 15.2 GB | 20 s | 50-60 tok/s (MTP) | 42 | 433 tok/s | engram table, mmap |
| Nemotron 3.5 Bolt | **256k** (native max) | 13.5 / 13.8 GB | 15 s | 28 | 26.5 | 374 | none |
| Kolibri-1 | 128k | 14.8 / 15.3 GB | ~7 min | 31.5 | 28.0 | 180 | ~30 GB |
| Ling-3.2-air | 128k | 14.7 / 14.9 GB | ~8.5 min | 16-21 | 18.7 | 117 | ~40 GB |

- **Nemotron's NVFP4 Mamba layers run on the P100s** (unproven until today) and give correct answers.
  256k costs only 2 GB more than 128k, and decode barely drops with depth.
- **Kolibri and Ling need `--load-mode none`** (now the default in their scripts, `LOAD_MODE=mmap` to go back).
  Over mmap the experts that don't fit the cards stay in the page cache, and a file near or above RAM
  size thrashes off the Seagate: Ling ran 0.3-3.3 tok/s for 20 minutes (`smoke-ling-128k-mmap-partial.jsonl`),
  Kolibri started at 1.2 tok/s and reached 20-25 warm (`smoke-kolibri-128k-mmap.json`). Read into RAM
  once at load, both run full speed from the first request.
- With Ling loaded, MemAvailable is ~17 GB; with Kolibri ~26 GB. No swap used.
- Prefill on Ling and Kolibri is slow (117 and 180 tok/s): a 60k-token prompt takes 5-8 minutes.
  A clock run grows its context turn by turn, so pi's prefix cache carries most of that.

## Not done

- No quality comparison against Flash-Next; these are setup checks, not scores.
- Qwen4 past 128k (native 1M) and Kolibri/Ling past 128k: each step up pushes more experts to RAM.


## Ling's MTP head (2026-12-05 morning, the owner's ask)

`MTP=1` in `serve-ling.sh` turns on the GGUF's next-token head (`blk.42.nextn`, `--spec-type draft-mtp
--spec-draft-n-max 2`). **Verdict: about a tie, so it stays off by default.**

- First try ran out of VRAM on card 0 at the second request (the MTP graphs need ~1.6 GB more than the
  fitter's 1 GB margin leaves). With MTP the script now sets `--fit-target 2816,1536` (`FIT_TARGET`);
  backup `~/llama-cuda12-qwen4/serve-ling.sh.bak-pre-mtp-20261205`.
- `mtp_bench.py` (code, prose, JSON, two reps each, ~500-1300 tokens per reply, GGUF sampling):

| prompt | MTP on (run 1 / run 2) | MTP off | draft accepted |
|---|---|---|---|
| code | 24.1 / 24.4 tok/s | 22.0 | ~73 % |
| prose | 21.0 / 20.9 | 22.2 | ~55 % |
| JSON | 25.3 / 23.5 | 22.3 | ~76 % |
| all | 23.3 / 23.2 | 22.2 | 68 % |

- Easy text gains more (counting 1-40: 27.5 tok/s, 88 % accepted). Prose loses a little.
- Costs: prefill 104 vs 117 tok/s at 58k (the wider margin leaves one more expert layer in RAM), and the
  OOM risk if the margin is ever dropped. Smoke test with MTP passes 5/5 (`smoke-ling-128k-mtp.json`).
- Why so small, i think: with most experts in system RAM, verifying 3 tokens at once touches more
  distinct experts than one token does, so each step costs more and eats most of the ~2.4 tokens it
  yields. Qwen4, which fits on the cards, gains much more from its MTP.
- Per-request `speculative.n_max: 0` is ignored on b12992; an off baseline needs a server started without MTP.
- Today's MTP-off long-reply decode (22.2) is higher than last night's short-reply 16-21: short replies
  measure low, so compare on the bench, not the smoke rows.
