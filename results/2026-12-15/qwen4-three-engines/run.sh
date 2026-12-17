#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# Qwen4-35B-A3B UD-Q4_K_XL on both P100s, five engine set-ups, same requests (bench.py), fresh start per arm. Written 2026-12-15.
#   B  live setup: Strata 0.2.28 server, engine 0.1.77, old draft layer     M  B with Qwen's 2026-12-07 draft layer
#   N  Strata 0.2.32, engine 0.1.81 (own home folder, new draft layer)      Q  q4e (Scream-P100 64a73ef), one chat, card exchange through RAM
#   K1 Strata 0.2.25 + P100 kernels + DFlash2, card 0 only (author's setup) K2 the same on both cards
# usage: run.sh [--quick] ARM...      Flash-Next (strata.service) comes back at the end, whatever happens.
set -u
cd "$(dirname "$0")"; D=$PWD; T=$HOME/AI/q4e-test; PORT=8093; PG=""
Q=""; [ "${1:-}" = --quick ] && { Q=--quick; shift; }
say() { echo "$(date '+%-I:%M:%S %p') $*" | tee -a run.log; }
stop() { [ -n "$PG" ] && { kill -TERM -- -"$PG" 2>/dev/null; for i in $(seq 20); do kill -0 -- -"$PG" 2>/dev/null || break; sleep 1; done; kill -9 -- -"$PG" 2>/dev/null; PG=""; rm -f .pgid; sleep 3; }; }
restore() { stop; kill "${WP:-0}" 2>/dev/null; model-swap strata >> run.log 2>&1; say "restored: strata.service $(systemctl --user is-active strata)"; }
trap restore EXIT; trap 'exit 130' INT TERM
( [ -f memory.csv ] || echo "epoch,avail_gib,swap_gib,gpu0,gpu1,w0,w1" > memory.csv
  while :; do a=$(awk '/^MemAvailable:/{print $2}' /proc/meminfo); s=$(awk '/^SwapTotal:/{t=$2}/^SwapFree:/{f=$2}END{print t-f}' /proc/meminfo)
  g=$(nvidia-smi --query-gpu=memory.used,power.draw --format=csv,noheader,nounits | awk -F', ' '{m=m","$1;w=w","$2}END{print m w}')
  awk -v t=$(date +%s) -v a=$a -v s=$s -v g="$g" 'BEGIN{printf "%d,%.2f,%.2f%s\n",t,a/1048576,s/1048576,g}' >> memory.csv
  if [ "$a" -lt $((3*1048576)) ]; then say "RAM floor: $((a/1024)) MiB available, stopping the test server"; p=$(cat .pgid 2>/dev/null); [ -n "$p" ] && kill -9 -- -"$p"; fi; sleep 5; done ) & WP=$!
systemctl --user stop strata.service strata-qwen4.service strata-collab.service llama-inkling.service llama-nemotron.service llama-kolibri.service llama-ling.service; stop_model pi >/dev/null 2>&1; sleep 3
say "run $Q: $* ; cards $(nvidia-smi --query-gpu=memory.used --format=csv,noheader | paste -sd' ')"
n=0
for arm in "$@"; do n=$((n+1)); L="$arm-$(date +%H%M)"; EV=()
  case $arm in
    B|M) SD=$HOME/AI/Strata-0.2.28/terminal; PY=$SD/.venv/bin/python; C=$D/configs/$arm.json; EV=(XDG_CONFIG_HOME=$HOME/AI/Strata-0.2.28/.xdg-config);;
    N) SD=$T/strata-0.2.32/terminal; PY=$SD/.venv/bin/python; C=$D/configs/N.json; H=$T/home-232; EV=(HOME=$H XDG_CONFIG_HOME=$H/.config XDG_DATA_HOME=$H/.local/share XDG_STATE_HOME=$H/.local/state XDG_CACHE_HOME=$H/.cache);;
    Q|Q4) SD=$T/qdata/strata-v0.2.9; PY=$SD/.venv/bin/python; C=$D/configs/$arm.json; EV=(LD_LIBRARY_PATH=$T/cuda12-lib);;
    K*) SD=$T/strata-0.2.25/terminal; PY=$T/strata-0.2.25/.venv/bin/python; C=$D/configs/$arm.json; H=$T/home-225; mkdir -p $H; EV=(HOME=$H XDG_CONFIG_HOME=$H/.config XDG_DATA_HOME=$H/.local/share XDG_STATE_HOME=$H/.local/state LD_LIBRARY_PATH=$T/cuda12-lib);;
  esac
  t0=$(date +%s)
  ( cd "$SD" && exec env "${EV[@]}" setsid "$PY" serve/server.py --engine strata --config "$C" --port $PORT --host 127.0.0.1 ) > "server-$L.log" 2>&1 < /dev/null &
  sleep 2; PG=$(pgrep -f "serve/server.py --engine strata --config $C" | head -1); PG=$(ps -o pgid= -p "${PG:-0}" 2>/dev/null | tr -d ' '); echo "$PG" > .pgid
  ok=1; until curl -sf -m 3 "http://127.0.0.1:$PORT/v1/models" >/dev/null; do { [ $(( $(date +%s)-t0 )) -gt 600 ] || ! kill -0 -- -"$PG" 2>/dev/null; } && { ok=0; break; }; sleep 1; done
  [ $ok = 1 ] || { say "$L FAILED to start: $(grep -iE 'error|fail|cannot|refus' "server-$L.log" | tail -3 | cut -c1-300)"; stop; continue; }
  curl -s -m 600 "http://127.0.0.1:$PORT/v1/chat/completions" -H 'Content-Type: application/json' -d '{"messages":[{"role":"user","content":"Say OK."}],"max_tokens":64,"reasoning_effort":"low"}' > "first-$L.json"
  say "$L up in $(( $(date +%s)-t0 )) s; VRAM $(nvidia-smi --query-gpu=memory.used --format=csv,noheader | paste -sd' '); RAM available $(awk '/^MemAvailable:/{printf "%.1f GiB",$2/1048576}' /proc/meminfo)"
  ck=""; grep -q "CHECKED $arm\$" run.log 2>/dev/null || ck=--checks; [ -n "$Q" ] && ck=""
  timeout 3000 python3 ${BENCH:-bench.py} $PORT "$L" $ck $Q > "bench-$L.out" 2>&1; say "$L bench exit $?"; [ -n "$ck" ] && echo "CHECKED $arm" >> run.log
  stop
done
say "all arms done"
