#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
cd "$(dirname "$0")"
OT='blk\.([0-9]|1[01])\.ffn_.*_exps=CUDA1'
./bench.sh A-fa1 -ts 42/6 -ot "$OT" -fa 1
./bench.sh B-fa0 -ts 42/6 -ot "$OT" -fa 0
grep -q 'out of memory\|failed' B-fa0.log && ./bench.sh B-fa0-ub128 -ts 42/6 -ot "$OT" -fa 0 -ub 128
echo stage1 done $(date '+%-I:%M %p')
