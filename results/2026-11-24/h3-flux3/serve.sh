#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# Start ComfyUI on both P100s for the 2026-11-24 model comparison, on port 8188.
#   serve.sh fp32   plain launch (nop2p shim, no --force-fp16): Qwen-Image 2512, and FLUX 3 / H3 in fp32
#   serve.sh fp16   --force-fp16 plus the shim's fp16 opt-ins: Noct-Q V4, and FLUX 3 / H3 in fp16
# Stops any running ComfyUI first (comfyui-stop), waits for the port, logs to the usual ComfyUI log.
set -uo pipefail
C=/home/hm/AI/ComfyUI
LOG=$HOME/.local/state/comfyui/comfyui.log
mode=${1:?usage: serve.sh fp32|fp16}
/home/hm/.local/bin/comfyui-stop >/dev/null 2>&1
sleep 3
args=(main.py --listen 127.0.0.1 --port 8188)
envs=(LD_PRELOAD=$C/tools/nop2p/libnop2p.so CUDA_VISIBLE_DEVICES=0,1)
case $mode in
  fp32) ;;
  fp16) args+=(--force-fp16); envs+=(COMFY_QWEN_FP16=1 COMFY_FP16_MODELS=Flux3,MiniMaxH3Image) ;;
  *) echo "unknown mode $mode"; exit 2 ;;
esac
printf '\n=== serve.sh %s (2026-11-24 h3-flux3 comparison) %s ===\n' "$mode" "$(date '+%F %T')" >> "$LOG"
cd "$C" || exit 1
env "${envs[@]}" setsid nohup .venv-cu126/bin/python "${args[@]}" >> "$LOG" 2>&1 < /dev/null &
echo $! > "$HOME/.local/state/comfyui/comfyui.pid"
for i in $(seq 1 180); do
  curl -s --max-time 2 -o /dev/null http://127.0.0.1:8188/system_stats && { echo "ComfyUI $mode up on :8188 after ${i}s"; exit 0; }
  sleep 1
done
echo "ComfyUI $mode did not come up; see $LOG"; exit 1
