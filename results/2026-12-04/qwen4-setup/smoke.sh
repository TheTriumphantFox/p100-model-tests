#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# One short smoke test of serve-qwen4.sh. Hard cap: the server is started under
# `timeout 175`, so the model never runs longer than 3 minutes even if this script dies.
# Strata is stopped first and started again at the end.
set -u
cd "$(dirname "$0")"
OUT=smoke-$(date +%H%M)
mkdir -p "$OUT"
PORT=8083

restore() {
  [ -n "${SPID:-}" ] && kill "$SPID" 2>/dev/null; wait "${SPID:-}" 2>/dev/null
  systemctl --user start strata
  echo "strata: $(systemctl --user is-active strata)" | tee -a "$OUT/summary.txt"
}
trap restore EXIT

systemctl --user stop strata
sleep 3
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader | tee "$OUT/vram-before.txt"

T0=$(date +%s)
timeout --kill-after=5 175 /home/hm/llama-cuda12-qwen4/serve-qwen4.sh -v > "$OUT/server.log" 2>&1 &
SPID=$!

until curl -sf "http://127.0.0.1:$PORT/health" >/dev/null; do
  kill -0 "$SPID" 2>/dev/null || { echo "server exited during load" | tee "$OUT/summary.txt"; exit 1; }
  [ $(( $(date +%s) - T0 )) -gt 120 ] && { echo "not ready after 120 s" | tee "$OUT/summary.txt"; exit 1; }
  sleep 1
done
LOAD=$(( $(date +%s) - T0 ))
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader > "$OUT/vram-loaded.txt"

ask() {  # $1 name, $2 effort, $3 prompt
  jq -n --arg p "$3" --arg e "$2" '{model:"qwen4-35b-a3b",messages:[{role:"user",content:$p}],
        max_tokens:1500, reasoning_effort:$e}' > "$OUT/$1.req.json"
  curl -s --max-time 60 "http://127.0.0.1:$PORT/v1/chat/completions" \
    -H 'Content-Type: application/json' -d @"$OUT/$1.req.json" > "$OUT/$1.json"
}
ask short low "In two sentences: why does a GFCI trip when current leaks to ground?"
ask code  low "Write a Python function is_prime(n) and nothing else."

{
  echo "load seconds: $LOAD"
  echo "vram loaded (MiB): $(tr '\n' ' ' < "$OUT/vram-loaded.txt")"
  for n in short code; do
    jq -r --arg n "$n" '"\($n): prompt \(.timings.prompt_n) tok @ \(.timings.prompt_per_second|floor) tok/s, gen \(.timings.predicted_n) tok @ \(.timings.predicted_per_second*10|floor/10) tok/s, drafts accepted \(.timings.draft_n_accepted // "?")/\(.timings.draft_n // "?")"' "$OUT/$n.json" 2>/dev/null \
      || echo "$n: no usable reply ($(head -c 300 "$OUT/$n.json"))"
  done
  echo "total seconds model was up: $(( $(date +%s) - T0 ))"
} | tee "$OUT/summary.txt"
