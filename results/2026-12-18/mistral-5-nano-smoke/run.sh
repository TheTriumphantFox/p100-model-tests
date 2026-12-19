#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# Mistral 5 Nano test arm. Stops Strata and the :8080 router, starts ~/llama-cuda12-nano/serve-nano.sh (the real serve
# script, so the test covers it), runs the chosen tests, kills the server and always restarts both units (trap).
# usage: [ENV knobs for serve-nano.sh: MTP= FUSION= MMPROJ_GPU= CTX= ...] run.sh <label> <tests: smoke,speed,...>
# DEPTH (needle tokens, default 32000), CAP (seconds per test script, default 1800), LOADCAP (default 900).
set -u
LABEL=$1; TESTS=${2:-smoke,speed}
D=$(dirname "$(realpath "$0")"); DEPTH=${DEPTH:-32000}; CAP=${CAP:-1800}; LOADCAP=${LOADCAP:-900}
PORT=8089; export PORT
PID=; MON=
cleanup() {
  [ -n "$MON" ] && kill "$MON" 2>/dev/null
  if [ -n "$PID" ]; then kill "$PID" 2>/dev/null; wait "$PID" 2>/dev/null; fi
  systemctl --user start llama-router.service strata.service
  echo "after: router $(systemctl --user is-active llama-router.service), strata $(systemctl --user is-active strata.service)"
}
trap cleanup EXIT
systemctl --user stop strata.service llama-router.service
sleep 3; nvidia-smi --query-gpu=index,memory.used --format=csv,noheader
# RAM and GPU monitor: lowest MemAvailable and per-card memory and busy %, every 2 s
( while true; do echo "$(date +%s) $(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo) $(nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader,nounits | tr '\n' ' ')"; sleep 2; done ) > "$D/mon-$LABEL.txt" &
MON=$!
T0=$(date +%s)
setsid /home/hm/llama-cuda12-nano/serve-nano.sh > "$D/server-$LABEL.log" 2>&1 &
PID=$!
for i in $(seq 1 "$LOADCAP"); do
  kill -0 $PID 2>/dev/null || { echo "SERVER DIED"; tail -30 "$D/server-$LABEL.log"; exit 1; }
  curl -sf localhost:$PORT/health >/dev/null && break; sleep 1
done
curl -sf localhost:$PORT/health >/dev/null || { echo "NOT UP after $LOADCAP s"; tail -30 "$D/server-$LABEL.log"; exit 1; }
echo "up after $(( $(date +%s) - T0 )) s"
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader
for t in ${TESTS//,/ }; do
  echo "== $t $(date '+%-I:%M %p')"
  case $t in
    smoke) timeout "$CAP" python3 -I "$D/smoke.py" $PORT "$D/smoke-$LABEL.json" --vision --depth "$DEPTH" ;;
    speed) timeout "$CAP" python3 -I "$D/speed.py" $PORT "$D/speed-$LABEL.json" ;;
    *) echo "unknown test $t" ;;
  esac
done
echo "lowest MemAvailable MiB: $(awk '{print $2}' "$D/mon-$LABEL.txt" | sort -n | head -1)"
