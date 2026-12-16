#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
cd "$(dirname "$0")"
ROOT=/home/hm/llama-cuda12-inkling-b12969; export LD_LIBRARY_PATH=$ROOT/lib
M=/home/hm/models/inkling-2-mini/Inkling-2-Mini-UD-Q4_K_XL.gguf
OTC='blk\.([0-5]|1[89]|2[0-3])\.ffn_.*_exps=CUDA1'
n=b12969-C2; echo "# $n $(date '+%-I:%M %p')" > $n.md
$ROOT/bin/llama-bench -m $M -ngl 99 -ts 1/0 -ot "$OTC" -fa 1 -p 512 -n 128 -d 0,32768 -r 2 >> $n.md 2> $n.log; echo "exit $?" >> $n.md
n=b12969-C2-d64k; echo "# $n $(date '+%-I:%M %p')" > $n.md
$ROOT/bin/llama-bench -m $M -ngl 99 -ts 1/0 -ot "$OTC" -fa 1 -p 0 -n 128 -d 65536 -r 1 >> $n.md 2> $n.log; echo "exit $?" >> $n.md
echo llama-new done $(date '+%-I:%M %p')
