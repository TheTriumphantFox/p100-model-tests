# GLM-4.7-Flash Q6_K on 2× P100: tuning and pi setup

2026-10-11. Model: bartowski `zai-org_GLM-4.7-Flash-Q6_K.gguf` (24.83 GB, SHA-256 `4c80f552…a2b5eee1`
= HF), now at `~/models/glm-4.7-flash_q6_k.gguf`. Build: stock `~/llama-cuda12` (50631b3).

## Result

Router preset `[glm-4.7-flash]` in `~/llama-cuda12/models.ini`, listed in pi as
`llamacpp/glm-4.7-flash` (contextWindow 126976, maxTokens 16384).

| Setting | Value | Why |
|---|---|---|
| ctx-size | **126976 (124k)** | Full fill peaked 15768 / 15783 MiB: **616 / 601 MiB free**, just above the 0.6 GB floor |
| KV | f16 / f16 | q8_0 is 2–8% slower to decode on sm_60; K and V types must match on deepseek2 |
| split | layer | tensor and row split: "not implemented for architecture 'deepseek2'" in this build |
| batch / ubatch | 2048 / 1024 | +10% prefill and ~145 MiB/card more free than 512/512 (see below) |
| flash-attn | on | off: prefill +25% at 16k but decode 28.7 → 4.7 tok/s |
| sampling | temp 0.7, top-p 1.0, min-p 0.01 | Z.ai's agentic/coding settings (model card) |

pi checks (all via the :8080 router): a bash tool call returned the real kernel and CPU count; a
write → bash → edit → bash task finished in 23 s with write×2, bash×2, edit×2 and 0 tool errors.
Thinking on/off both work (`enable_thinking` in the template, reasoning arrives in
`reasoning_content`). No pi config change besides the model entry.

## Speed

| Depth | Decode tok/s | Prefill tok/s |
|---|---:|---:|
| 0 | 41.5 (42 via router) | 351 (pp2048) |
| 16k | 28.7–28.9 | 105 (pp2048 at depth, ub 512); 205 average filling 0→16k (ub 1024) |
| 127k | **8.0** | 37.7 average filling 0→127k (56 min) |

Attention dominates at depth: MLA here is 20 heads over a 576-wide latent, and sm_60 has no tensor
cores, so prefill and decode both fall roughly with depth. In pi, prompt caching means each turn only
prefills its new tokens, but a long session deep into the window will be slow.

## Findings

- **MLA works**: the KV cache is K only, 576 × 47 layers, 52.9 KiB/token f16 (6768 MiB at 128k),
  V = 0 MiB. A web article claiming ~1 MB/token MHA was wrong.
- **128k f16 does not fit the floor**: 404 / 379 MiB free at load with 512/512.
- **Pipeline parallelism**: with layer split on 2 cards llama.cpp reserves extra compute buffers;
  at ub 1024 they don't fit, it logs "retrying without pipeline parallelism" and ends up with
  smaller buffers (404 vs 570 MiB on CUDA0). With the router's old -b 512 -ub 512 there is only one
  ubatch per batch, so those buffers bought nothing.
- ubatch at 16k depth (llama-bench pp2048): 256 → 94, 512 → 105, 1024 → 116, 2048 → 120 tok/s.
- The GGUF has no MTP/nextn tensors, so no draft-mtp speculation.

## Router change

`serve-devstral.sh` passed `--batch-size 512 --ubatch-size 512` on its command line, which
overrides every preset. Moved both into `models.ini [*]` (same 512/512 values), so other models are
unchanged (checked in the router's resolved args) and GLM can use 2048/1024. Backups:
`*.bak-pre-glm-2026-10-11` beside `models.ini`, `serve-devstral.sh` and `~/.pi/agent/models.json`.

## Files

`load.sh` / `stop.sh` (server on :8085), `fill.py` (fill to depth, sample VRAM), `bench1-split-kv.md`,
`bench2.md`, `bench3-fa0.md`, `fill.jsonl`, `logs/`, `pi-check/`.

## Not done

Quality benchmarks (Sep 19 Q5_K_M: HumanEval 84.8%, MMLU-Pro 55.7%, both below the incumbent;
agentic tool use was never measured, and that is GLM's published strength).
