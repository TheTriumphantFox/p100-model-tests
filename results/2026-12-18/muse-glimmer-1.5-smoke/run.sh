#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# Muse-Glimmer-1.5-30B UD-Q4_K_XL smoke test on :8088. Stops Strata, starts llama-server, runs smoke.py,
# kills the server and always restarts Strata (trap). Hard cap via CAP seconds.
# usage: run.sh <build dir> <label> [--vision] [extra llama-server args...]
set -u
ROOT=$1; LABEL=$2; shift 2
VIS=(); SMOKEVIS=()
if [ "${1:-}" = --vision ]; then VIS=(--mmproj /home/hm/models/muse-glimmer-1.5-30b/mmproj-Muse-Glimmer-1.5-30B-Q8_0.gguf); SMOKEVIS=(--vision); shift; fi
D=$(dirname "$(realpath "$0")"); CTX=${CTX:-32768}; DEPTH=${DEPTH:-24000}; CAP=${CAP:-900}
PID=
cleanup() { [ -n "$PID" ] && kill "$PID" 2>/dev/null && wait "$PID" 2>/dev/null; systemctl --user start strata.service; echo "strata: $(systemctl --user is-active strata.service)"; }
trap cleanup EXIT
systemctl --user stop strata.service
sleep 2; nvidia-smi --query-gpu=index,memory.used --format=csv,noheader
export LD_LIBRARY_PATH="$ROOT/lib"
T0=$(date +%s)
"$ROOT/bin/llama-server" -m /home/hm/models/muse-glimmer-1.5-30b/Muse-Glimmer-1.5-30B-UD-Q4_K_XL.gguf "${VIS[@]}" \
  --alias muse-glimmer-1.5-30b --host 127.0.0.1 --port 8088 --jinja -c "$CTX" --parallel 1 -fa on "$@" \
  > "$D/server-$LABEL.log" 2>&1 &
PID=$!
for i in $(seq 1 180); do
  kill -0 $PID 2>/dev/null || { echo "SERVER DIED"; tail -25 "$D/server-$LABEL.log"; exit 1; }
  curl -sf localhost:8088/health >/dev/null && break; sleep 1
done
echo "up after $(( $(date +%s) - T0 )) s"
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader
if [ "${TEST:-smoke}" = diag ]; then timeout "$CAP" python3 -I "$D/diag.py" 8088 "$D/diag-$LABEL.json"; else timeout "$CAP" python3 -I "$D/smoke.py" 8088 "$D/smoke-$LABEL.json" "${SMOKEVIS[@]}" --depth "$DEPTH"; fi
free -g | sed -n 2p
