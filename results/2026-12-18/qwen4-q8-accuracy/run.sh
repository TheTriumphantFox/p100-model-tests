#!/bin/bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# Q4 vs Q8 accuracy on the owner's own text, CPU only (llama.cpp b12992 llama-perplexity, KL vs Q8). Restores Flash-Next always.
T=$(dirname "$(readlink -f "$0")"); cd "$T"
P=$HOME/llama-cpu-ppl-src/build/bin/llama-perplexity
Q8=$T/q8/Qwen4-35B-A3B-UD-Q8_K_XL-00001-of-00002.gguf
Q4=$HOME/models/qwen4-35b-a3b/UD-Q4_K_XL/Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf
restore() { [ -n "$MON" ] && kill $MON 2>/dev/null; pkill -f "$P" 2>/dev/null; systemctl --user start strata.service; echo "restored: strata $(systemctl --user is-active strata) $(date '+%-I:%M %p')"; }
trap restore EXIT
echo "start $(date '+%-I:%M %p')"; systemctl --user stop strata.service; sleep 5
( while :; do a=$(awk '/MemAvailable/{printf "%.1f",$2/1048576}' /proc/meminfo); echo "$(date +%s) $a" >> mem.txt
  if awk "BEGIN{exit !($a<3)}"; then echo "LOW RAM $a GiB, stopping" | tee -a run.log; pkill -f "$P"; fi; sleep 5; done ) & MON=$!
for c in english code; do
  echo "== Q8 base $c $(date '+%-I:%M %p')"; $P -m $Q8 -f $c.txt -c 2048 -b 2048 -t 6 --kl-divergence-base q8-$c.kld > q8-$c.log 2>&1 || { echo "Q8 $c failed"; tail -20 q8-$c.log; exit 1; }
  grep -E 'Final estimate' q8-$c.log
  echo "== Q4 vs Q8 $c $(date '+%-I:%M %p')"; $P -m $Q4 -f $c.txt -c 2048 -b 2048 -t 6 --kl-divergence-base q8-$c.kld --kl-divergence > q4-$c.log 2>&1 || { echo "Q4 $c failed"; tail -20 q4-$c.log; exit 1; }
  sed -n '/====== Perplexity statistics/,$p' q4-$c.log | head -60
done
echo "lowest MemAvailable: $(awk '{print $2}' mem.txt | sort -n | head -1) GiB; end $(date '+%-I:%M %p')"
