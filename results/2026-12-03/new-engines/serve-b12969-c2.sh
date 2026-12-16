#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# Test server for the C2 layout: all layers and KV on card 0, run-once experts (blk 0-5, 18-23) on card 1.
# usage: serve-test.sh CTX KVTYPE   (e.g. 131072 f16). Same port and alias as llama-inkling.service; that unit must be stopped.
ROOT=/home/hm/llama-cuda12-inkling-b12969; export LD_LIBRARY_PATH="$ROOT/lib"
exec "$ROOT/bin/llama-server" -m /home/hm/models/inkling-2-mini/Inkling-2-Mini-UD-Q4_K_XL.gguf \
  --alias inkling-2-mini --host 127.0.0.1 --port 8081 --jinja -c "$1" --parallel 1 \
  -sm layer -ngl 99 -ts 1,0 -ot 'blk\.([0-5]|1[89]|2[0-3])\.ffn_.*_exps=CUDA1' -fa on \
  -ctk "$2" -ctv "$2" --temp 1.0 --top-p 1.0 --top-k 0 --min-p 0.0
