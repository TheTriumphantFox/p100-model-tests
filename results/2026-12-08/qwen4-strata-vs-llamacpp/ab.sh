#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# Qwen4-35B-A3B UD-Q4_K_XL, same files: llama.cpp b12992 (llama-qwen4.service, :8083, 128k, MTP 2, vision)
# against Strata 0.2.28 (its setup config, 128k, int8 KV, MTP, vision, test port 8093). Four fresh starts, L S S L.
# Checks (tool call, vision, 60k needle) on each arm's first start. Flash-Next (strata.service) comes back at the end.
# usage: ab.sh STRATA_CONFIG.json     (run only with the P100s free of other tests)
set -u
cd "$(dirname "$0")"
CFG=$1
SDIR=$HOME/AI/Strata-0.2.28/terminal
PORT_S=8093
SPGID=""

stop_strata_test() {
  if [ -n "$SPGID" ]; then kill -- -"$SPGID" 2>/dev/null; sleep 5; kill -9 -- -"$SPGID" 2>/dev/null; SPGID=""; fi
}
restore() {
  stop_strata_test
  [ -n "${WPID:-}" ] && kill "$WPID" 2>/dev/null
  systemctl --user stop llama-qwen4.service
  model-swap strata >> ab.log 2>&1
  echo "restored: strata.service $(systemctl --user is-active strata) $(date '+%-I:%M %p')" | tee -a ab.log
}
trap restore EXIT

# host-RAM watchdog: samples every 5 s; under 3 GiB MemAvailable it stops whichever test server runs
(
  echo "epoch,mem_avail_gib,swap_used_gib,gpu0_mib,gpu1_mib" > memory-samples.csv
  while true; do
    avail=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)
    swap=$(awk '/^SwapTotal:/ {t=$2} /^SwapFree:/ {f=$2} END {print t-f}' /proc/meminfo)
    gpu=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | paste -sd,)
    awk -v t="$(date +%s)" -v a="$avail" -v s="$swap" -v g="$gpu" 'BEGIN {printf "%s,%.2f,%.2f,%s\n", t, a/1048576, s/1048576, g}' >> memory-samples.csv
    if [ "$avail" -lt $((3 * 1024 * 1024)) ]; then
      echo "$(date '+%-I:%M:%S %p') MemAvailable $((avail / 1024)) MiB under the floor: stopping test servers" | tee -a ab.log
      systemctl --user stop llama-qwen4.service
      pg=$(cat .strata-pgid 2>/dev/null); [ -n "$pg" ] && kill -9 -- -"$pg" 2>/dev/null
    fi
    sleep 5
  done
) &
WPID=$!

loaded() {  # $1 label $2 seconds
  echo "$1 loaded in $2 s; VRAM $(nvidia-smi --query-gpu=memory.used --format=csv,noheader | paste -sd' '); MemAvailable $(awk '/^MemAvailable:/ {printf "%.1f GiB", $2/1048576}' /proc/meminfo)" | tee -a ab.log
}
first_reply() {  # $1 port: one tiny request, so load time includes a real first answer
  curl -s --max-time 900 "http://127.0.0.1:$1/v1/chat/completions" -H 'Content-Type: application/json' \
    -d '{"messages":[{"role":"user","content":"Say OK."}],"max_tokens":64,"reasoning_effort":"low"}' > /dev/null
}

start_llama() {
  stop_strata_test
  local t0=$(date +%s)
  model-swap qwen4 >> ab.log 2>&1 || { echo "llama-qwen4 failed to start" | tee -a ab.log; return 1; }
  first_reply 8083; loaded "$1" $(( $(date +%s) - t0 ))
}
start_strata() {
  systemctl --user stop llama-qwen4.service llama-nemotron.service llama-kolibri.service llama-ling.service llama-inkling.service strata.service
  stop_model pi > /dev/null 2>&1 || true
  sleep 3
  local t0=$(date +%s)
  ( cd "$SDIR" && export XDG_CONFIG_HOME=$HOME/AI/Strata-0.2.28/.xdg-config && exec setsid .venv/bin/python serve/server.py --engine strata --config "$CFG" --port $PORT_S ) >> "strata-$1.server.log" 2>&1 &
  sleep 1; SPGID=$(ps -o pgid= -p $! | tr -d ' '); echo "$SPGID" > .strata-pgid
  until curl -sf "http://127.0.0.1:$PORT_S/v1/models" > /dev/null; do
    [ $(( $(date +%s) - t0 )) -gt 900 ] && { echo "$1: not up after 900 s" | tee -a ab.log; return 1; }
    sleep 2
  done
  first_reply $PORT_S; loaded "$1" $(( $(date +%s) - t0 ))
}

echo "A/B start $(date '+%-I:%M %p'), config $CFG" | tee -a ab.log
for arm in L1 S1 S2 L2; do
  case $arm in
    L*) start_llama "$arm" || continue; port=8083 ;;
    S*) start_strata "$arm" || { stop_strata_test; continue; }; port=$PORT_S ;;
  esac
  checks=""; [ "${arm#?}" = 1 ] && checks=--checks
  timeout 3600 python3 bench.py $port "$arm" $checks >> "bench-$arm.out" 2>&1
  echo "$arm bench exit $? $(date '+%-I:%M %p'); peak VRAM so far $(nvidia-smi --query-gpu=memory.used --format=csv,noheader | paste -sd' ')" | tee -a ab.log
  [ "${arm:0:1}" = S ] && stop_strata_test
done
echo "A/B done $(date '+%-I:%M %p')" | tee -a ab.log
