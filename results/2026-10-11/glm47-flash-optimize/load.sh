#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# Start GLM-4.7-Flash Q6_K on :8085 with the given extra flags and report memory.
#   ./load.sh <name> [llama-server flags...]   -> logs/<name>.log, server left running
# Stop it with ./stop.sh.
cd "$(dirname "$0")"
mkdir -p logs
name=$1; shift
export LD_LIBRARY_PATH=$HOME/llama-cuda12/lib NCCL_P2P_DISABLE=1
log=logs/$name.log
setsid "$HOME/llama-cuda12/bin/llama-server" -m "$HOME/models/glm-4.7-flash_q6_k.gguf" \
    -ngl 999 -fa on --fit off --jinja --parallel 1 -lv 4 \
    --host 127.0.0.1 --port 8085 "$@" > "$log" 2>&1 < /dev/null &
for _ in $(seq 1 120); do
    sleep 1
    grep -qE "listening on|exiting due to|failed to|out of memory|cudaMalloc failed" "$log" && break
    kill -0 $! 2>/dev/null || break
done
grep -E "KV buffer|CUDA[0-9] (model|compute) buffer|CUDA_Host (model|compute) buffer|llama_kv_cache|listening on|failed|out of memory|split_mode|n_ctx  " "$log" | cut -c1-160
nvidia-smi --query-gpu=index,memory.used,memory.total --format=csv,noheader
