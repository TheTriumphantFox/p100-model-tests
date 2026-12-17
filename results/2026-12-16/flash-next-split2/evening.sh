#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# Started by the one-time user timer split2-evening at 7 PM on 2026-12-16. Waits up to 90 min for Flash-Next to be idle, then runs the full comparison.
cd "$(dirname "$0")"; export PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin
for i in $(seq 90); do curl -s -m 3 localhost:8090/health | grep -q '"loaded": *true' || { pgrep -f lane_run.py >/dev/null || break; }; sleep 60; done
pgrep -f lane_run.py >/dev/null && { echo "$(date '+%-I:%M:%S %p') evening run skipped: a pricing run is going" >> run.log; exit 0; }
CAP=58G exec bash run.sh S5 L S5 L
