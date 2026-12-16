# New engines: llama.cpp b12969 and Strata v0.2.24 (Inkling 2 Mini, then Flash-Next)

2026-12-03, 1:40 PM onward (Eastern), the test box, two P100s. the owner: "look into the new llama.cpp and an updated strata.
we might want to new strata anyway", then "run both now". Nothing live was changed: `serve-inkling.sh`, the :8080
router and `~/AI/Strata` (pi's default, :8090) are as they were. `strata.service` was stopped only during the
Flash-Next A/B and restarted by the script's exit trap.

## What was installed (all beside the live copies)
- **llama.cpp b12969** (`74e7f44`) in `~/llama-cuda12-inkling-b12969`, built with
  `~/Projects/Tests/scripts/build_llama_cuda12.sh` (CUDA 12.6 container, sm_60). Log: `llama-build-b12969.log`.
- **Strata v0.2.24** (tag, `70ac2f246`, 2026-12-02) cloned from the local repo into `~/AI/Strata-0.2.24`; its data in
  `~/AI/Strata-0.2.24-data` (49 GB pack + 6.5 GB MTP layer for Flash-Next, tokenizer for Inkling).
  Setup ran with `XDG_CONFIG_HOME=~/AI/Strata-0.2.24/.xdg-config` so the live `~/.config/strata/settings.json` was
  not touched; it read the model files in place (`--gguf-dir`), nothing copied from `~/models/strata-data`.
  Engines are the signed ready-made CUDA 12 packages: Inkling 0.1.72 in
  `~/.local/share/strata/components/shapes/inkling2/engine/0.1.72-linux-x86_64-cuda-cuda12/`, the Qwen engine 0.1.72 in
  `~/AI/Strata-0.2.24/terminal/engine-cuda12/`. Logs: `strata-setup-inkling.log`, `strata-setup-flashnext.log`.
- **DFlash 2 drafter** `~/models/inkling-2-mini/dflash2.safetensors` (incoai/Inkling-2-Mini-DFlash2 at `4f9088ea`,
  989,975,616 B, SHA-256 `217980ab...54ee`, matches Strata's pin).

## Inkling 2 Mini, UD-Q4_K_XL (same file for every engine)

### llama-bench, C2 layout (`-ts 1/0 -ot 'blk\.([0-5]|1[89]|2[0-3])\.ffn_.*_exps=CUDA1' -fa 1`, f16 KV)
| build | pp512 | tg128 | pp512 @ 32k | tg128 @ 32k | tg128 @ 64k |
|---|---|---|---|---|---|
| b12940 (served build, `../speed/`) | 321.7 | 28.1 | 257.9 | 25.2 | 22.8 |
| **b12969** | 323.7 | **31.1** | 259.6 | **27.7** | **24.7** |

Decode about +10 % at every depth (b12969 adds the Inkling short-conv fusion #33504 and float4 `depth_mix` #33507);
prefill a tie. Files: `b12969-C2*.md`.

### Server against server (`srvbench.py`: same client, same prompts, streaming, 512 tokens, temp 1.0, 2 replies)
Filler is C/C++ source; the real depths came out at 40.7k and 78.8k tokens.

| engine | decode ~0 | decode 40.7k | decode 78.8k | prefill 40.7k | VRAM at load |
|---|---|---|---|---|---|
| llama.cpp b12969, C2, f16 KV, 128k | 30.3 | 26.1 | 22.9 | **257** | 13.0 + 8.9 GB |
| **Strata 0.2.24, two cards (auto split), FP8 KV, 128k, no drafter** | **38.4** | **29.3** | **24.2** | 190 | 11.4 + 9.7 GB |
| Strata 0.2.24, one card + RAM, DFlash 2 drafter | 31.5 | 10.3 | 6.2 | 173 | 15.8 GB + 15.8 GB pinned RAM |

- Strata two-card decodes faster: +27 % short, +12 % at 40.7k, +6 % at 78.8k. llama.cpp prefills about 35 % faster.
- The 78.8k prefill rows are not comparable: llama.cpp reused the 40.7k prefix it had just cached (the filler starts the
  same), Strata processed the whole prompt again (`srvbench.jsonl`).
- Strata cannot draft on a two-card split yet (its #6741). One card with the rest of the experts in RAM gets DFlash 2,
  but the K/V grows on the same card, pushes experts to RAM, and the drafter runs plain steps past 2,048 tokens: it
  collapses at depth. One card is out for agent work.
- Strata's auto split (`GPU1 L0..9, GPU0 L10..23`) cuts the loop core (blocks 6-17) across the cards, the kind of split
  that hurt llama.cpp; a split at 6 or 18 is untried.
- Strata's one-card start through `serve/server.py` with `"drafting": "auto"` came up with `--draft off`: "auto" needs
  the launcher's probe first. `"drafting": "dflash2"` gives the normal (not forced) drafter.
- Stop a test Strata by PID: `pkill -f` on its config name matched my own shell and killed it instead (the trap the
  Strata memory warns about).

## Flash-Next IQ3_S (pi's default and the pricing worker): live v0.1.43.1 against v0.2.24

2:47 to 4:15 PM, `ab_flashnext.sh`: four starts interleaved old, new, old, new; each runs the 25 crawl turns
(three supplier sites tool turns, `phase0/crawl_turns.py`) and the 23 agent turns (`tools/agent_turns_bench.py`, the old
install's client for both), seed 1234, 256 tokens a turn, under `phase0/ram_watchdog.sh`, port 8091.
- **old**: the live `~/AI/Strata/strata-iq3_s.json` as it is.
- **new**: v0.2.24's own setup config (`strata-iq3_s.json`, its 0.1.72 engine, its fresh pack and MTP layer) with the
  live tuning merged in (`strata-iq3_s-livetuned.json`): split 36, mix profile, refusal vector, 1000/1000 MiB
  reserves, conversation cache 8 GiB x 4, `STRATA_STAGE_TRIM=1`, `STRATA_PREFILL_CPU_SHARE=auto`, aliases.
- Both without vision (it takes VRAM from the expert cache); both start from `expert-profile-mix-2026-11-09.bin`.

| arm | crawl decode | crawl prompt t/s | agent decode | agent prompt t/s | wall (all 48 turns) |
|---|---|---|---|---|---|
| old r1 / r2 | 40.2 / 39.9 | 136.6 / 136.9 | 34.9 / 36.3 | 298.1 / 298.2 | 1314 / 1307 s |
| **new r1 / r2** | **42.5 / 41.3** | **179.2 / 180.9** | **40.0 / 38.1** | **329.1 / 329.0** | **1198 / 1215 s** |
| new vs old (means) | +5 % | **+32 %** | **+10 %** | +10 % | **-8 %** |

- Both new starts beat both old starts on every column. The crawl decode gain (+5 %) is small but did not overlap.
- Confound, against the new version: it reserves 256 MiB more per card for later allocations, so it held 5,055
  expert slots on card 0 against 5,248 (4 % fewer), and still won.
- Behaviour proxies matched: tool calls 12/10 vs 13/12 (crawl) and 18/19 vs 19/20 (agent), length stops similar, no
  empty replies. RAM floor (MemAvailable) 7.7 to 8.4 GB on both.
- Not checked: answer quality beyond those counts (different numerics, so text differs), vision on the new version,
  the uncensored alias's per-request projection, and a 128k request.
- Files: `ab/<arm>/{config.json,turns.jsonl,engine.log,server.log,memory-samples.csv}`, `ab_compare.py`.

## What it means
- **Inkling:** Strata two-card is the fastest decode here (38 / 29 / 24 tok/s against llama.cpp b12969's 30 / 26 / 23),
  llama.cpp the faster prefill. Both beat the served layout (23 / 10.8 at 32k) by far.
- **Flash-Next:** v0.2.24 is faster than the live install on both workloads. Switching `strata.service` is a separate go,
  after the 12-05 pricing run; the old folder stays as the undo.
- Disk: `~/AI/Strata-0.2.24` (with its venv and engines), `~/AI/Strata-0.2.24-data` (~56 GB),
  `~/.local/share/strata/components` (Inkling engine), `~/llama-cuda12-inkling-b12969`, the 0.99 GB drafter.
