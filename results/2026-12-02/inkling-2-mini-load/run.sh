#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# run.sh <label> <ctx> [extra llama-server flags...]: serve Inkling 2 Mini on :8083, check, measure, stop.
set -uo pipefail
R=$(cd "$(dirname "$0")" && pwd); ROOT=/home/hm/llama-cuda12-inkling
M=/home/hm/models/inkling-2-mini
LABEL=$1; CTX=$2; shift 2
export LD_LIBRARY_PATH="$ROOT/lib" PORT=8083 KV_AB_OUT="$R"
setsid "$ROOT/bin/llama-server" --model "$M/Inkling-2-Mini-UD-Q4_K_XL.gguf" --host 127.0.0.1 --port 8083 \
  --ctx-size "$CTX" --split-mode layer --flash-attn on --jinja --parallel 1 \
  --temp 1.0 --top-p 1.0 --top-k 0 --min-p 0.0 "$@" > "$R/$LABEL.server.log" 2>&1 &
PID=$!
trap 'kill -- -$PID 2>/dev/null; wait $PID 2>/dev/null' EXIT
for i in $(seq 1 600); do
  curl -sf http://127.0.0.1:8083/health >/dev/null 2>&1 && break
  kill -0 $PID 2>/dev/null || { echo "$LABEL: CANNOT LOAD"; tail -15 "$R/$LABEL.server.log"; exit 1; }
  sleep 1
done
echo "=== $LABEL ctx=$CTX ready in ${i}s"
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader | tee "$R/$LABEL.vram.txt"
timeout 1800 python3 -I "$R/chat_check.py" 8083 "$R/$LABEL.chat.json" || echo "chat check failed rc=$?"
timeout 1800 python3 -I "$R/measure.py" "$LABEL" ${DEEP_WORDS:-4000} || echo "measure failed rc=$?"
