#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# 2026-12-08 Ling A/B, run unattended: waits for Minecraft to close, then
#   1 old  b12992 + bartowski IQ3_M (baseline, loops expected)
#   2 fix  b12992+#33079 patch + bartowski IQ3_M
#   3 fix  b12992+#33079 patch + Vultr IQ3_M
# and starts Flash-Next (strata.service) again at the end. Progress in progress.log.
set -u
cd "$(dirname "$0")"
P=progress.log
say() { echo "$(date '+%-I:%M %p') $*" | tee -a $P; }
OLD=/home/hm/llama-cuda12-qwen4; FIX=/home/hm/llama-cuda12-ling-fix
BART=/var/lib/ollama/candidates-2026-12/ling-3.2-air/Ling-3.2-air-IQ3_M/Ling-3.2-air-IQ3_M-00001-of-00002.gguf
VULTR=/var/lib/ollama/candidates-2026-12/ling-3.2-air/vultr-IQ3_M/Ling-3.2-air-IQ3_M.gguf

busy() { pgrep -f 'java-runtime.*/bin/java' >/dev/null || [ -n "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; }
say "waiting for Minecraft to close and the cards to be empty"
while busy; do sleep 30; done
say "cards free, starting"

phase() { # label build model tests
  local label=$1 build=$2 model=$3 tests=$4
  say "$label: loading"
  ./serve.sh "$build" "$model" > "server-$label.log" 2>&1 &
  local pid=$! t=0
  until curl -sf http://127.0.0.1:8086/health >/dev/null; do
    if ! kill -0 $pid 2>/dev/null; then say "$label: SERVER DIED: $(grep -E ' E ' server-$label.log | tail -1)"; return 1; fi
    sleep 5; t=$((t+5)); [ $t -gt 1800 ] && { say "$label: no health after 30 min, stopping"; kill $pid; return 1; }
  done
  say "$label: loaded in ${t}s, VRAM $(nvidia-smi --query-gpu=memory.used --format=csv,noheader | paste -sd/), RAM used $(free -g | awk '/Mem/{print $3}') GiB"
  if busy_other=$(pgrep -f 'java-runtime.*/bin/java'); then say "$label: WARNING Minecraft is running again"; fi
  python3 -I ling_ab.py --label "$label" --tests "$tests" 2>&1 | while read -r l; do say "$l"; done
  kill $pid; wait $pid 2>/dev/null
  for i in $(seq 1 30); do [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ] && break; sleep 2; done
  say "$label: done"
}

phase old-bartowski "$OLD" "$BART" short,short,aime,longdoc
phase fix-bartowski "$FIX" "$BART" short,short,aime,aime,longdoc
phase fix-vultr     "$FIX" "$VULTR" short,short,aime,aime,longdoc
say "starting Flash-Next again"
systemctl --user start strata
for i in $(seq 1 60); do curl -sf http://127.0.0.1:8090/health >/dev/null && { say "Flash-Next up"; break; }; sleep 5; done
say "ALL DONE"
