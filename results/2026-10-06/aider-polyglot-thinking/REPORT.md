# Aider Polyglot, thinking ON: Qwen3.8-27B UD-Q6_K and Flash-Next IQ2_XXS — first 25 (interim)

> **Closed, not resumed.** The second chunk started at 21:00 and was stopped on 7 October after six more
> Flash-Next exercises and none for the Q6_K: long replies kept passing aider's 600 s client timeout and
> retrying. The 25 exercises below are the result.

2026-10-06 08:39 → 13:28. **Interim:** stopped after exercise 25 at the owner's request; exercises
25–50 resume at 21:00 (`polyglot-think-resume.timer`), and this report gets the 50 then.

The 2026-10-01 run was thinking off for every model, and its caveat said thinking on "could
reorder the Qwens". This run tests that for both Qwen3.8 presets, on the same exercises.

## Headline (25 exercises)

**With thinking on, Qwen3.8-27B Q6 scores 20/25. That is the best result on this test so far, and it is
fast.** On thinking off, Qwen3.8-27B Q8 was the weakest Qwen (10/25). With thinking on, Q6 beats it 10–0
(p = 0.002) and beats the thinking-off Flash-Next 9–0. Against the incumbent (16/25, thinking off) it leads 6–2.
That gap is not yet resolvable (p = 0.29). Flash-Next gains little from thinking (11 → 13, 3/1, p = 0.62), and it is
the slowest model in the run.

| Model | thinking | pass@2 | pass@1 | s/exercise | output tok/exercise |
|---|---|---:|---:|---:|---:|
| **qwen3.8-27b-q6-mtp** (UD-Q6_K) | **on** | **20/25 (80%)** | 8 | **186** | 4,826 |
| qwen3.6-27b-abliterated q5_k_m (incumbent) | off | 16/25 (64%) | 6 | 278 | 1,759 |
| qwen3.8-flash-next-iq2 | **on** | 13/25 (52%) | 4 | 505 | 5,078 |
| qwen3.6-35b-a3b UD-Q6_K | off | 13/25 (52%) | 4 | 88 | 2,660 |
| qwen3.8-flash-next-iq2 (10-02) | off | 11/25 (44%) | 7 | 287 | 2,009 |
| qwen3.8-27b Q8_0 | off | 10/25 (40%) | 5 | 442 | 2,216 |

Paired exact McNemar (pass@2; first model passed and second failed / the reverse):

| pair | discordant | p |
|---|---|---:|
| Q6 think vs Flash-Next think | 7/0 | 0.02 |
| Q6 think vs Q8 off (same model, other quant) | 10/0 | 0.002 |
| Q6 think vs incumbent off | 6/2 | 0.29 |
| Q6 think vs 35b-a3b off | 9/2 | 0.07 |
| Flash-Next think vs Flash-Next off (same model and quant) | 3/1 | 0.62 |
| Flash-Next think vs incumbent off | 2/5 | 0.45 |

Full tables, including per-language results: `summary-25.md` (`summarise.py` rebuilds them).

## What it means so far

1. **Thinking is what Qwen3.8-27B was missing on this test.** Thinking off, it was the weakest Qwen here
   even with the best HumanEval on the box. Thinking on, it ranks first. It gets there by fixing failures on the
   second try: pass@1 went 5 → 8, and pass@2 went 10 → 20. Two changes are bundled, though: Q8 → Q6 and off → on.
   Q6 is the *smaller* quant, so the quant change is unlikely to explain a 10–0 result. A
   thinking-off Q6 run would separate the two.
2. **Flash-Next barely moves with thinking.** It gains 2 exercises at 1.8× the time per exercise. That fits its 10-05
   MMLU result: the anti-loop fix makes thinking safe, but not much better.
3. **Speed is no longer a reason to skip Q6.** 186 s/exercise is faster than the incumbent's 278 s with thinking off,
   even though Q6 writes 2.7× the tokens (tensor split + MTP, ~28–36 tok/s). Only the 35b-a3b MoE is faster.
   Caveat: the backends differ (see Setup), so the cross-run times are not like-for-like.

## Setup

- **Harness:** identical to 2026-10-01: aider `benchmark/` at 5dc9490 with `run_test()` unmodified, through
  `scripts/polyglot_run.py` in the `aider-benchmark` podman image. Same `order.txt`, whole format, 2 tries,
  temperature 0, so every exercise pairs with the earlier runs.
- **Thinking on:** `chat_template_kwargs.enable_thinking: true`, max_tokens 12288 (`models.yml`). Reasoning effort
  `medium` and the 6144-token thinking budget come from the **`:8080` production router presets**, the
  2026-10-05 anti-loop configuration (`~/llama-cuda12/models.ini`). Request temp 0 overrides the presets'
  sampling, as in leg A of 2026-10-05/think-fix-full. Reasoning was verified: aider printed the reasoning before
  every reply (`runs/*.stdout`, `► **THINKING**`), but it is not in `.aider.chat.history.md`. The budget cut-off
  message appears 3 times in each model's stdout.
- **Backends differ between runs.** This run: `:8080` presets (Q6: tensor split + MTP, 126k ctx; Flash-Next: `--fit`
  layer split, 128k). The thinking-off runs: the `:8081` bench router (layer split, no MTP, ctx 16384).
  Scores pair fine. Wall times only roughly compare.
- **Driver:** `drive.sh` runs both models on [0,25), then both on [25,50), preflighting each with `probe.py`
  (it must reason and also answer). It ran as the systemd user unit `polyglot-think`. `stop_after_chunk1.sh`
  stopped it after the first chunk.

## Caveats

- **n = 25.** Only the Q6-vs-Flash-Next and Q6-vs-Q8-off gaps are resolvable. Temp 0 is not deterministic on
  this box (10-01), so treat differences of 1–3 exercises as noise.
- Q6 and Q8 differ in both quant and thinking (see above). No thinking-off Q6 run exists yet.
- Zero malformed replies, exceptions or test timeouts for either model.

## Files

`summary-25.md`, `summary.json`, `summarise.py`; `runs/<model>/` (transcripts, `.aider.results.json`,
`progress.jsonl`); `runs/<model>.stdout` (aider output including reasoning); `driver.log`, `preflight.jsonl`;
`drive.sh`, `ctr.sh`, `probe.py`, `stop_after_chunk1.sh`, `models.yml`, `model-metadata.json`, `order.txt`.
