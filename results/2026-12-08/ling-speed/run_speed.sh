#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# 2026-12-08 Ling speed tries on the live setup (fixed build + Vultr IQ3_M), one server load each (~5.5 min):
# decode from two short stories, prompt reading from the 20k-token summary (ling_ab.py). Flash-Next back at the end.
set -u
cd "$(dirname "$0")"
P=progress.log
say() { echo "$(date '+%-I:%M %p') $*" | tee -a $P; }
B=/home/hm/llama-cuda12-ling-fix
M=/var/lib/ollama/candidates-2026-12/ling-3.2-air/vultr-IQ3_M/Ling-3.2-air-IQ3_M.gguf
try() { # label extra-args...
  local label=$1; shift
  say "$label: loading ($*)"
  LD_LIBRARY_PATH=$B/lib $B/bin/llama-server -m $M --alias ling-3.2-air --host 127.0.0.1 --port 8086 \
    --jinja -c ${CTX:-131072} --parallel 1 -fa on --load-mode none "$@" > "server-$label.log" 2>&1 &
  local pid=$! t=0
  until curl -sf http://127.0.0.1:8086/health >/dev/null; do
    kill -0 $pid 2>/dev/null || { say "$label: SERVER DIED: $(grep -E ' E ' server-$label.log | tail -1)"; return 1; }
    sleep 5; t=$((t+5)); [ $t -gt 1500 ] && { say "$label: no health after 25 min"; kill $pid; return 1; }
  done
  say "$label: loaded in ${t}s, VRAM $(nvidia-smi --query-gpu=memory.used --format=csv,noheader | paste -sd/)"
  python3 -I ling_ab.py --label "$label" --tests short,short,longdoc 2>&1 | while read -r l; do say "$l"; done
  kill $pid; wait $pid 2>/dev/null
  for i in $(seq 1 30); do [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ] && break; sleep 2; done
}
try base   -lv 4
try poll100 --poll 100
CTX=65536 try ctx64k
try ub1024 -ub 1024 -b 2048
say "starting Flash-Next again"
systemctl --user start strata
for i in $(seq 1 60); do curl -sf http://127.0.0.1:8090/health >/dev/null && { say "Flash-Next up"; break; }; sleep 5; done
say "ALL DONE"
