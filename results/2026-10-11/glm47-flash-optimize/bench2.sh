#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# Sweep 2: KV type (K and V must match on deepseek2), row split, ubatch.
# Tensor split is not implemented for deepseek2 in this build (50631b3).
cd "$(dirname "$0")"
export LD_LIBRARY_PATH=$HOME/llama-cuda12/lib NCCL_P2P_DISABLE=1
B=$HOME/llama-cuda12/bin/llama-bench
M=$HOME/models/glm-4.7-flash_q6_k.gguf
run() { echo "== $*"; timeout 1800 "$B" -m "$M" -ngl 999 -fa 1 -o md "$@" 2>&1 | grep -E "^\||error"; }
{
run -sm layer -ctk q8_0 -ctv q8_0 -d 0,16384 -p 2048 -n 128 -ub 512 -r 2
run -sm row   -ctk f16  -ctv f16  -d 0,16384 -p 2048 -n 128 -ub 512 -r 2
run -sm layer -ctk f16  -ctv f16  -d 16384 -p 2048 -n 0 -ub 256,1024,2048 -b 2048 -r 1
echo BENCH2_DONE
} > bench2.md
