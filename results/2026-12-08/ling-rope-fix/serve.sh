#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# Serve Ling for the 2026-12-08 A/B: same flags as ~/llama-cuda12-qwen4/serve-ling.sh minus vision.
#   serve.sh <build dir> <gguf> [port]
ROOT=$1; MODEL=$2; PORT=${3:-8086}
export LD_LIBRARY_PATH="$ROOT/lib"
exec "$ROOT/bin/llama-server" -m "$MODEL" --alias ling-3.2-air --host 127.0.0.1 --port "$PORT" \
  --jinja -c 131072 --parallel 1 -fa on --load-mode none
