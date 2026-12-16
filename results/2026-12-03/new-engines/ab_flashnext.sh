#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# Flash-Next A/B: live v0.1.43.1 vs v0.2.24 with the live tuning; both without vision; 2 starts each, interleaved.
cd "$(dirname "$0")"
trap 'systemctl --user start strata; echo "strata.service restarted: $(systemctl --user is-active strata) $(date "+%-I:%M %p")"' EXIT
systemctl --user stop strata; echo "strata.service stopped $(date '+%-I:%M %p')"
OLD=(--root ~/AI/Strata --base-config ~/AI/Strata/strata-iq3_s.json --drop-arg=--vision --cfg-del vision --workload both)
NEW=(--root ~/AI/Strata-0.2.24/terminal --base-config ~/AI/Strata-0.2.24/terminal/strata-iq3_s-livetuned.json --workload both)
PY=~/AI/Strata/.venv/bin/python
for r in 1 2; do
  nvidia-smi --query-gpu=index,memory.used --format=csv,noheader | tr '\n' ' '; echo
  $PY run_arm_ab.py old-r$r "${OLD[@]}"
  $PY run_arm_ab.py new-r$r "${NEW[@]}"
done
echo "A/B done $(date '+%-I:%M %p')"
