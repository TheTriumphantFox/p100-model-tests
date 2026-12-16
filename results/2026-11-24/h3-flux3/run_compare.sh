#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# The 2026-11-24 comparison: 4 prompts x 2 seeds x 4 models at 1664x928, results in compare/.
# Order keeps reloads down: fp32 server for q2512, flux3, h3; then fp16 server for noctq.
# Within each model the two seeds of a prompt run back to back, so the text encoding is reused
# (matters for H3, whose 26 GB encoder does not stay in RAM next to its 21.6 GB model).
# Leaves ComfyUI running in fp32 mode at the end (plain comfyui-start setup, on :8188).
set -uo pipefail
D="$(cd "$(dirname "$0")" && pwd)"
O="$D/compare"; mkdir -p "$O"
PY=/home/hm/AI/ComfyUI/.venv-cu126/bin/python
W=1664; H=928

P1="A wide establishing shot of a misty pine forest valley at dawn seen from a distance, a winding river catching the first pink light, layered blue ridges fading into fog, painted in a soft gouache style. Full-bleed, fills the frame edge to edge, no border, no text."
P2="A wide establishing shot of a quiet harbour town at night seen from a distance, warm windows reflected in still water, small fishing boats, a crescent moon, cinematic retro airbrush illustration. Full-bleed, fills the frame edge to edge, no border, no text."
P3="A close-up portrait of an old fisherman in a yellow raincoat, weathered face, grey beard with drops of rain, looking just past the camera, overcast light, photograph, 85mm, shallow depth of field."
P4="A hand-painted wooden sign at a roadside farm stand that reads \"FRESH TOMATOES 3 FOR \$2\" in red and green letters, baskets of ripe tomatoes below it, late summer afternoon light, photograph."
NAMES=(forest harbour fisherman sign)
PROMPTS=("$P1" "$P2" "$P3" "$P4")
SEEDS=(11 22)

run_model() {
  local m=$1
  for i in 0 1 2 3; do
    for s in "${SEEDS[@]}"; do
      "$PY" -I "$D/t2i.py" "$m" $W $H "$s" "cmp-$m-${NAMES[$i]}-s$s" "${PROMPTS[$i]}" --out "$O" | tee -a "$O/results.jsonl"
    done
  done
}

echo "start $(date '+%F %T')" >> "$O/run.log"
"$D/serve.sh" fp32 >> "$O/run.log" 2>&1 || exit 1
for m in q2512 flux3 h3; do run_model $m; echo "$m done $(date '+%T')" >> "$O/run.log"; done
"$D/serve.sh" fp16 >> "$O/run.log" 2>&1 || exit 1
run_model noctq; echo "noctq done $(date '+%T')" >> "$O/run.log"
"$D/serve.sh" fp32 >> "$O/run.log" 2>&1
echo "end $(date '+%F %T')" >> "$O/run.log"
