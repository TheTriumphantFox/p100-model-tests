# FLUX 3 Image Klein and MiniMax H3-Image on the P100s (2026-11-24, the test box)

ComfyUI updated 0.39 → v0.46.3 first. Qwen 2512 and Noct-Q re-renders matched their old outputs pixel for pixel (`smoke/`).
Rollback: `git checkout 7f7fd918` in `~/AI/ComfyUI` plus the venv backup `.venv-cu126.bak-2026-11-24`.

## Files
- `serve.sh fp32|fp16`: start ComfyUI on :8188 with both GPUs (fp16 adds `--force-fp16` and the shim's fp16 opt-ins; Noct-Q needs it).
- `t2i.py MODEL W H SEED NAME PROMPT`: one render (`q2512`, `noctq`, `flux3`, `h3`), prints time, peak VRAM per GPU and peak RAM.
- `run_compare.sh`: 4 prompts x 2 seeds x 4 models at 1664x928 into `compare/`; `sheet.py` builds `compare/sheet*.jpg`.
- `flux3-test/`, `h3-test/`: first tests (fp32 vs fp16, sizes).

## Seconds per image at 1664x928

| Model | New prompt | Same prompt, new seed | First of session | Peak VRAM GPU 0 / 1 | Peak RAM |
|---|---|---|---|---|---|
| Qwen-Image 2512 Q4 + Lightning (4 steps) | 170 | 97 | 295 | 14.6 / 0.3 GB | 26.5 GB |
| Noct-Q V4 (25 steps, cfg 3, CFG split) | 400 | 397 | 571 | 16.3 / 9.5 GB | 28.4 GB |
| FLUX 3 Image Klein Q8 (15 steps) | 144 | 141 | 309 | 8.0 / 1.2 GB | 19.4 GB |
| MiniMax H3-Image int8 (6 steps) | 470-500 | 65 | 982 | 16.1 / 1.9 GB | 43.5 GB + 18 GB zram |

H3's new-prompt cost is disk, not compute: its 26 GB encoder and 21.6 GB model don't fit in RAM together, so each new prompt
re-reads them from the NTFS HDD at ~70-86 MB/s. H3 at its native 2720x1536: 26.4 s/step, 746 s with reloads.
FLUX 3 in fp16: blank image, and no faster (6.07 vs 5.80 s/step). GPU 1 runs at PCIe 3.0 x4.
