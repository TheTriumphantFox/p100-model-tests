#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# usage: bench.sh NAME [extra llama-bench args...]   (writes NAME.md and NAME.log in this folder)
cd "$(dirname "$0")"
ROOT=/home/hm/llama-cuda12-inkling
export LD_LIBRARY_PATH=$ROOT/lib
name=$1; shift
echo "# $name  $(date '+%F %-I:%M %p')" > "$name.md"
echo "args: $*" >> "$name.md"
"$ROOT/bin/llama-bench" -m /home/hm/models/inkling-2-mini/Inkling-2-Mini-UD-Q4_K_XL.gguf \
  -ngl 99 -sm layer -p 512 -n 128 -d 0,32768 -r 2 "$@" >> "$name.md" 2> "$name.log"
echo "exit $?" >> "$name.md"
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader >> "$name.log"
