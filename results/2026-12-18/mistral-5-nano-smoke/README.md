# Mistral 5 Nano on the P100s: first test (2026-12-18, 9:58 to 10:50 PM, the test box)

**Answer: it runs well. PASS 5 of 5 in every arm, 26 tok/s writing and 191 tok/s prompt reading at 50k tokens, with
about 27 GB of RAM still free.** That is a little faster than Ling-3.2-air (~23.5 tok/s) in the same setup (model
bigger than the cards, experts partly in RAM), and far behind Qwen4 on q4e (123 tok/s), which fits on the cards.
The MXFP4 format is not a problem on the P100s. Two settings changed from the first serve script: **fusion stays on**
(+9 %, and the model doesn't need Glimmer's workaround) and **MTP stays off** (20 % slower).

Nothing live was switched: not in `model-swap` or pi. Flash-Next was back and answered at 10:50 PM (391, 33 tok/s,
after its usual ~40 s lazy reload).

## Setup
- Model: `NemoChonk-Nano-95B-A7B-Preview` (Mistral 5 Nano, 95B total / 6.7B active, 512 experts), ggml-org MXFP4 GGUF
  (53.4 GB, the model's native format), MTP sidecar (3.5 GB), mmproj Q8_0 (1.8 GB), in `~/models/mistral-5-nano/`,
  pinned to repo commit 48991d10, SHA-256 match HF.
- Engine: llama.cpp master e922afc (`~/llama-cuda12-nano`), started by the real serve script
  `~/llama-cuda12-nano/serve-nano.sh`: 128k context, fitter places layers (no `-ngl`), `--load-mode none`,
  `-ub 1024 -b 2048`, flash attention, `--jinja`. Card memory after load ~14.4 and ~15.1 GB.
- Thinking was on (the model's default; reasoning kept in the reply's `reasoning_content`). Sampling from the GGUF.
- `run.sh` stops Strata and the :8080 router, starts the server, runs the tests, kills it and restarts both units in
  a trap. `smoke.py` is the Glimmer/MoE-trio smoke test (max_tokens 8192); `speed.py` asks three distinct long
  questions (prose, code, JSON; 1,700 to 4,400 tokens each with thinking) for writing speed.
- Load was 23 to 28 s in every arm, but **warm**: the file was still in the page cache from the download. A cold load
  from the NVMe was not measured.

## Results

| Arm | Settings | Smoke | Writing, long replies (tok/s) | Lowest free RAM |
|---|---|---|---|---|
| A | fusion off, vision on CPU (first script defaults) | 5/5 | 23.84 | 26.4 GB |
| B | A + MTP, 2 draft tokens | 5/5 | 19.01 | 17.4 GB |
| B1 | A + MTP, 1 draft token | (speed only) | 19.75 | 19.2 GB |
| C | fusion on, vision on the cards | 5/5 | 25.66 | 27.3 GB |
| **D** | **fusion on, vision on CPU (new defaults)** | (speed only) | **26.09** | 28.1 GB |

Per prompt, writing barely moves (A: 23.7 to 24.0; D: 26.05 to 26.19), so the arm differences are well outside
run-to-run noise.

Smoke details (arm A; C was the same with ~13 % faster writing):
- arith "391", is_prime code, tool call `get_weather({"city": "Springfield"})`, picture "A red circle is on the left,
  and the number 47 is on the right."
- Needle: the 32k setting of the filler tokenized to **49,961 tokens**; found "6142", prompt read at 191.9 tok/s
  (264 s), writing at that depth 22.1 tok/s (23.9 with fusion on).
- Arm C put the picture before the needle with the vision encoder on the cards, the order that broke Glimmer; both
  passed, so Nano doesn't have Glimmer's vision bug either.

## What each finding means
- **Fusion**: Glimmer aborted at warmup on this commit without `GGML_CUDA_DISABLE_FUSION=1`. Nano doesn't, and fusion
  is worth +9 % writing (D vs A). The serve script now leaves fusion on; `NOFUSION=1` turns it off.
- **Vision encoder**: works on the cards too (C), but writing is a tie with it on the CPU (25.7 vs 26.1) and the CPU
  leaves card memory for experts, so the default stays on the CPU; `MMPROJ_GPU=1` moves it.
- **MTP**: 70 to 80 % of drafts accepted, yet 17 to 20 % slower, the same story as Ling: checking several tokens at
  once pulls in more of the experts kept in RAM. It also costs 7 to 9 GB more RAM. Measured with fusion off;
  MTP with fusion on was not run, and the 20 % gap is bigger than fusion's 9 %, so I don't expect it to flip.
  llama.cpp #35025 (open) targets MTP speed and the Monday watch will flag its merge.
- **Arm labels**: arms C and D were run with the first script's knob `FUSION=1` (turn fusion on); the script now uses
  `NOFUSION=1` instead, with fusion on by default.

## Not covered
- Accuracy beyond the five checks (no MMLU-Pro, Polyglot or /run-clock), a real pi agent session, a cold load,
  contexts past 50k, and how the long answers read (only their first lines were looked at).

## Files
`run.sh`, `smoke.py`, `speed.py`; per arm `server-<arm>.log`, `smoke-<arm>.json`, `speed-<arm>.json`, `mon-<arm>.txt`
(every 2 s: time, MemAvailable MiB, per-card memory and busy %).
