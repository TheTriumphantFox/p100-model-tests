#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# Flash-Next IQ3_S on both P100s: L = live setup (Strata 0.2.24, layer split 36), S = strata-split-2 (Scream-P100 64a73ef, 64 GB mode).
# Same requests (bench.py), fresh start per arm, one at a time, each in a capped memory scope. Written 2026-12-16.
# usage: run.sh [--quick|--loadonly] ARM...     Flash-Next (strata.service) comes back at the end, whatever happens.
set -u
cd "$(dirname "$0")"; D=$PWD; T=$HOME/AI/split2-test; PORT=8093; UNIT=""; CAP=${CAP:-56G}; FLOOR_MIB=${FLOOR_MIB:-1500}
Q=""; case "${1:-}" in --quick|--loadonly|--tune) Q=$1; shift;; esac
say() { echo "$(date '+%-I:%M:%S %p') $*" | tee -a run.log; }
avail() { awk '/^MemAvailable:/{printf "%d",$2/1024}' /proc/meminfo; }
stop() { [ -n "$UNIT" ] && { systemctl --user stop "$UNIT" 2>/dev/null; UNIT=""; rm -f .unit; sleep 4; }; }
restore() { stop; kill "${WP:-0}" 2>/dev/null; model-swap strata >> run.log 2>&1; say "restored: strata.service $(systemctl --user is-active strata)"; }
trap restore EXIT; trap 'exit 130' INT TERM
[ -f memory.csv ] || echo "epoch,unit,avail_mib,swap_mib,gpu0,gpu1" > memory.csv
( i=0; while :; do a=$(avail); u=$(cat .unit 2>/dev/null)
  if [ "$a" -lt "$FLOOR_MIB" ] && [ -n "$u" ]; then systemctl --user kill -s KILL "$u"; say "RAM floor: $a MiB available, killed $u"; fi
  i=$((i+1)); [ $((i%2)) = 0 ] && echo "$(date +%s),$u,$a,$(awk '/^SwapTotal:/{t=$2}/^SwapFree:/{f=$2}END{printf "%d",(t-f)/1024}' /proc/meminfo),$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | paste -sd,)" >> memory.csv
  sleep 0.25; done ) & WP=$!
busy=$(curl -s -m 3 localhost:8090/health | grep -o '"loaded": *true'); [ -n "$busy" ] && [ -z "${FORCE:-}" ] && { say "Flash-Next is loaded (someone may be using it); FORCE=1 to go on"; trap - EXIT; kill $WP; exit 3; }
systemctl --user stop strata.service; sleep 3
say "run $Q: $* ; cards $(nvidia-smi --query-gpu=memory.used --format=csv,noheader | paste -sd' '); RAM $(avail) MiB; cap $CAP"
for arm in "$@"; do L="$arm-$(date +%H%M)"
  case $arm in
    L) SD=$HOME/AI/Strata-0.2.24/terminal; X=();;   # as strata.service runs it: no cap
    S*) SD=$T/strata-v0.2.9; X=(-p MemoryMax=$CAP -p MemorySwapMax=0 -E LD_LIBRARY_PATH=$HOME/AI/q4e/lib);; esac
  UNIT="split2-$L"; echo "$UNIT" > .unit; t0=$(date +%s)
  systemd-run --user -q --collect --unit="$UNIT" "${X[@]}" -p OOMPolicy=kill -p LimitMEMLOCK=infinity -p WorkingDirectory=$SD \
    -p StandardOutput=append:$D/server-$L.log -p StandardError=append:$D/server-$L.log \
    "$SD/.venv/bin/python" serve/server.py --engine strata --config "$D/configs/$arm.json" --port $PORT --host 127.0.0.1
  ok=1; until curl -sf -m 3 "http://127.0.0.1:$PORT/v1/models" >/dev/null; do { [ $(( $(date +%s)-t0 )) -gt 900 ] || ! systemctl --user -q is-active "$UNIT"; } && { ok=0; break; }; sleep 1; done
  [ $ok = 1 ] || { say "$L FAILED to start after $(( $(date +%s)-t0 )) s: $(tail -3 server-$L.log | cut -c1-400)"; stop; continue; }
  curl -s -m 600 "http://127.0.0.1:$PORT/v1/chat/completions" -H 'Content-Type: application/json' -d '{"messages":[{"role":"user","content":"What is 17 * 23? Just the number."}],"max_tokens":400,"reasoning_effort":"low"}' > "first-$L.json"
  say "$L first answer $(( $(date +%s)-t0 )) s after start; VRAM $(nvidia-smi --query-gpu=memory.used --format=csv,noheader | paste -sd' '); RAM available $(avail) MiB; $(head -c 300 first-$L.json | tr '\n' ' ')"
  [ "$Q" = --loadonly ] && { [ "$arm" = S5 ] && { python3 picture.py $PORT | tee -a run.log; say "after picture: RAM available $(avail) MiB"; }; stop; continue; }
  ck=""; { [ "$Q" = --quick ] || ! grep -q "CHECKED $arm\$" run.log; } && ck=--checks; [ "$Q" = --tune ] && ck=""
  timeout 4500 python3 bench.py $PORT "$L" $ck ${Q/--loadonly/} > "bench-$L.out" 2>&1; say "$L bench exit $?; RAM available $(avail) MiB"
  [ "$Q" = --tune ] && ck=""; [ -n "$ck" ] && [ -z "$Q" ] && echo "CHECKED $arm" >> run.log
  stop
done
say "all arms done"
