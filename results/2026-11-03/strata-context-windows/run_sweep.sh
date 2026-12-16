#!/bin/bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# Stops production Strata for the sweep and ALWAYS starts it again afterwards.
cd "$(dirname "$0")"
trap 'systemctl --user start strata; echo "strata restarted $(date)"' EXIT
systemctl --user stop strata
sleep 8
nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader
python3 -I sweep.py 1 131072,163840,196608,229376,262144
# second pass in reverse order, only for windows that completed, so time-of-day and order do not look like a window effect
OK=$(python3 -I -c "
import json
ok=[json.loads(l) for l in open('results.jsonl')]
w={r['window'] for r in ok if r.get('pass')=='1' and r.get('kind')=='depth'}
bad={r.get('window') for r in ok if r.get('pass')=='1' and r.get('kind') in('abort','error')}
print(','.join(str(x) for x in sorted(w-bad,reverse=True)))")
echo "pass 2 windows: $OK"
[ -n "$OK" ] && python3 -I sweep.py 2 "$OK"
echo SWEEP DONE
