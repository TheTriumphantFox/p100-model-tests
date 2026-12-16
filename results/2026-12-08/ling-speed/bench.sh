#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# llama-bench on Ling (fixed build, Vultr IQ3_M) with the server's load path: no mmap, fitter on with the
# server's 1 GiB margin and 128k context reserved, flash attention. Extra args pass through.
#   bench.sh <tag> [llama-bench args...]
TAG=$1; shift
B=/home/hm/llama-cuda12-ling-fix
export LD_LIBRARY_PATH=$B/lib
exec $B/bin/llama-bench -m /var/lib/ollama/candidates-2026-12/ling-3.2-air/vultr-IQ3_M/Ling-3.2-air-IQ3_M.gguf \
  -lm none -fa on -o md "$@" 2> "bench-$TAG.err" | tee "bench-$TAG.md"
