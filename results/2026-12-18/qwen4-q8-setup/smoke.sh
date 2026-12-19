#!/bin/bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# Q8_K_XL load test on Strata 0.2.28, :8088. Always restores Flash-Next (strata.service).
T=$(dirname "$(readlink -f "$0")"); cd "$T"
S=$HOME/AI/Strata-0.2.28/terminal
restore() { [ -n "$SRV" ] && kill $SRV 2>/dev/null; sleep 5; pkill -f 'strata-qwen4-35b-a3b-ud-q8_k_xl.json' 2>/dev/null; [ -n "$MON" ] && kill $MON 2>/dev/null
  systemctl --user start strata.service; echo "restored: strata $(systemctl --user is-active strata) $(date '+%-I:%M:%S %p')"; }
trap restore EXIT
echo "start $(date '+%-I:%M:%S %p')"
systemctl --user stop strata.service; sleep 3
( while :; do echo "$(date +%s) $(awk '/MemAvailable/{printf "%.1f",$2/1048576}' /proc/meminfo) $(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | paste -sd' ')"; sleep 5; done ) > mem.txt & MON=$!
cd $S; XDG_CONFIG_HOME=$HOME/AI/Strata-0.2.28/.xdg-config .venv/bin/python serve/server.py --engine strata --config strata-qwen4-35b-a3b-ud-q8_k_xl.json --port 8088 > "$T/server.out" 2>&1 & SRV=$!
cd "$T"; t0=$(date +%s)
for i in $(seq 1 180); do curl -sf localhost:8088/health >/dev/null && break; kill -0 $SRV 2>/dev/null || { echo "server exited"; tail -30 server.out; exit 1; }; sleep 5; done
echo "health after $(( $(date +%s)-t0 )) s"
for p in "What is 17 times 23? Answer with the number only." "Explain in about 150 words why a 20 A circuit uses 12 AWG copper wire in a house."; do
  s=$(date +%s.%N); r=$(curl -s localhost:8088/v1/chat/completions -H 'content-type: application/json' -d "$(jq -n --arg p "$p" '{model:"qwen4-35b-a3b",messages:[{role:"user",content:$p}],max_tokens:2000,reasoning_effort:"low"}')"); e=$(date +%s.%N)
  echo "$r" > "reply-$(date +%s).json"; n=$(echo "$r" | jq '.usage.completion_tokens'); echo "--- ${p:0:40}... tokens=$n wall=$(echo "$e-$s"|bc) s tok/s=$(echo "scale=1;$n/($e-$s)"|bc)"; echo "$r" | jq -r '.choices[0].message.content' | head -20
done
echo "lowest MemAvailable GiB: $(awk '{print $2}' mem.txt | sort -n | head -1); peak VRAM: $(awk '{print $3, $4}' mem.txt | sort -n | tail -1)"
grep -iE 'expert|resident|vram|GiB|tok/s|spec|accept' server.out | tail -15
