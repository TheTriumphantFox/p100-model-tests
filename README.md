# P100 model tests

Local LLMs tested on two Tesla P100-PCIE-16GB cards (32 GB VRAM, 61 GB RAM): accuracy, file
editing with test feedback, tool use, speed and tuning. There are also planner tests for the AIOS
prototype and two rounds of ComfyUI image and audio models. September to December 2026.

**Browse the results:** https://thetriumphantfox.github.io/p100-model-tests/

## The short version (15 December 2026)

- **Everyday model:** Qwen3.8-Flash-Next IQ3_S on the Strata engine, 38–40 tok/s in agent turns
  with a 192k window. This quant has no accuracy score yet.
- **Best measured accuracy:** qwen3.6-27b-abliterated and Qwen3.8-27B UD-Q6_K, which the tests
  cannot separate.
- **Fastest new model:** Qwen4-35B-A3B on Strata, 67–70 tok/s. Not scored for accuracy yet.

The results page has the numbers, the caveats and what is still unmeasured.

## Safe use and publication

See [SECURITY.md](SECURITY.md) before running benchmark code or publishing new results.
Python sandboxes clear inherited secrets; Aider uses network-disabled rootless
containers and a restricted inference bridge. Archived drivers are disabled by
default. Publication checks, CSP refresh instructions, and security tests are
documented there. Scores and measurements in the raw results are never edited.

## Layout

| Path | What |
|---|---|
| `index.html` | The results page (GitHub Pages). |
| `results/YYYY-MM-DD/<subject>/` | One folder per test: write-up (`REPORT.md`, `RESULTS.md` or `FINAL.md`), per-run JSON, drivers and logs. |
| `results/WORKSPACE-README.md` | The private workspace's index as of early October. Kept for its notes on the first runs; the results page is the current index. |
| `rig/` | The full-stack planner / reviewer / reporter rig. |
| `scripts/` | Reusable benchmark scripts, the HBM bandwidth kernel, and the CUDA sm_60 build scripts for llama.cpp and Strata. |
| `dataset_manifest.json` | Sources and licences of the benchmark datasets. |

## Not included

- **Model weights** (GGUF, 2–84 GB each). They are too big for Git. The results page has the full inventory.
- **Datasets.** Download them with `scripts/download_benchmarks.py`; sources are in `dataset_manifest.json`.
- **Most generated images** from the 2 September RealVisXL run (2,953 PNGs, 1.1 GB). Their CLIP
  scores and manifests are kept, and a best/worst sample per category is in `site/gallery/`.
- **Raw outputs of the 7 October ComfyUI run** (676 PNGs and 342 audio clips, 1.1 GB). Per-item
  results, scores and downscaled samples are in `results/2026-10-07/comfyui-image-audio/`.

- **Some raw files from 6 October on.** Those folders hold the report, scripts and measurements.
  Agent session logs, replies on private workloads and uncensored outputs are left out, so a report
  may name a file that is not here. Personal details are replaced with neutral ones.

The 1–6 September runs predate the P100s. Their speed figures are not comparable with the later ones.

Dataset content (HumanEval, MMLU-Pro, tau-bench, GenEval, T2I-CompBench) remains under its upstream licences.
