#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# Stop whatever llama-server listens on :8085 (by PID, never by pattern).
pid=$(ss -ltnp | grep ':8085 ' | grep -o 'pid=[0-9]*' | cut -d= -f2)
[ -n "$pid" ] && kill "$pid"
for _ in $(seq 1 20); do ss -ltn | grep -q ':8085 ' || break; sleep 1; done
sleep 2
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader
