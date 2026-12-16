#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# 2026-12-08 Ling on ik_llama.cpp (acb18b1, own #33079-style RoPE fix, fused MoE on by default) with the
# RAM-side experts repacked at load (-rtr). Placement copies mainline's fitter: layers 0-12 on card 0,
# the rest on card 1, experts of layers 13-33 in RAM. If card memory runs out, B moves two more layers' experts to RAM.
# Same tests as run_speed.sh; reference: mainline with -ub 1024 -b 2048, 23.4-23.6 decode, 177.7 prompt.
set -u
cd "$(dirname "$0")"
P=progress.log
say() { echo "$(date '+%-I:%M %p') $*" | tee -a $P; }
B=/home/hm/ik-llama-cuda12
M=/var/lib/ollama/candidates-2026-12/ling-3.2-air/vultr-IQ3_M/Ling-3.2-air-IQ3_M.gguf
try() { # label cpu-layer-regex
  local label=$1 cpu=$2
  say "$label: loading (experts of blk.$cpu in RAM)"
  LD_LIBRARY_PATH=$B/lib $B/bin/llama-server -m $M --alias ling-3.2-air --host 127.0.0.1 --port 8086 \
    --jinja -c 131072 --parallel 1 -fa on --no-mmap -rtr -t 6 -ub 1024 -b 2048 \
    -ngl 99 -ts 13,30 -ot "blk\.$cpu\.ffn_(up|down|gate)_exps\.=CPU" > "server-$label.log" 2>&1 &
  local pid=$! t=0
  until curl -sf http://127.0.0.1:8086/health >/dev/null; do
    kill -0 $pid 2>/dev/null || { say "$label: SERVER DIED: $(grep -i -E 'error|out of memory|failed' server-$label.log | tail -1 | cut -c1-200)"; return 1; }
    sleep 5; t=$((t+5)); [ $t -gt 1500 ] && { say "$label: no health after 25 min"; kill $pid; return 1; }
  done
  say "$label: loaded in ${t}s, VRAM $(nvidia-smi --query-gpu=memory.used --format=csv,noheader | paste -sd/), RAM used $(free -g | awk '/Mem/{print $3}') GiB"
  python3 -I ling_ab.py --label "$label" --tests short,short,longdoc,aime 2>&1 | while read -r l; do say "$l"; done
  kill $pid; wait $pid 2>/dev/null
  for i in $(seq 1 30); do [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ] && break; sleep 2; done
}
systemctl --user stop strata; sleep 3
try ikA '(1[3-9]|2[0-9]|3[0-3])' || try ikB '(1[2-9]|2[0-9]|3[0-4])'
say "starting Flash-Next again"
systemctl --user start strata
for i in $(seq 1 60); do curl -sf http://127.0.0.1:8090/health >/dev/null && { say "Flash-Next up"; break; }; sleep 5; done
say "ALL DONE"
