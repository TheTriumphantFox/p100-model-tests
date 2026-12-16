#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
cd "$(dirname "$0")"
OTA='blk\.([0-9]|1[01])\.ffn_.*_exps=CUDA1'
OTC='blk\.([0-5]|1[89]|2[0-3])\.ffn_.*_exps=CUDA1'   # loop core (6-17) experts stay on card 0
./bench.sh C-core0 -ts 42/6 -ot "$OTC" -fa 1
./bench.sh C2-core0-alllayers0 -ts 1/0 -ot "$OTC" -fa 1
./bench.sh D-q8kv -ts 42/6 -ot "$OTA" -fa 1 -ctk q8_0 -ctv q8_0
# verbose load for KV/SWA layout (short run)
LD_LIBRARY_PATH=/home/hm/llama-cuda12-inkling/lib /home/hm/llama-cuda12-inkling/bin/llama-bench \
  -m /home/hm/models/inkling-2-mini/Inkling-2-Mini-UD-Q4_K_XL.gguf -ngl 99 -ts 42/6 -ot "$OTA" -fa 1 \
  -p 0 -n 16 -d 4096 -r 1 -v > verbose-A.md 2> verbose-A.log
echo stage2 done $(date '+%-I:%M %p')
