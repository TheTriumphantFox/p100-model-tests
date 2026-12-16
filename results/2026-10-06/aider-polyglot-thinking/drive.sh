#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# Aider Polyglot, THINKING ON, the two Qwen3.8 presets on the :8080 production router.
#
# Same harness, order.txt and first-50 prefix as llm-benchmarks/2026-10-01/aider-polyglot-10h (thinking off),
# so every result pairs exercise by exercise with that run. Models alternate in chunks
# ([0,25) for both, then [25,50) for both) so an early stop still leaves a paired prefix.
# Resumable: polyglot_run.py skips exercises that already have .aider.results.json.
#
# Safety: thinking-on preflight per model per chunk (CANNOT LOAD is reported, never scored),
# polyglot_run.py aborts a model after 4 exercises with no output, the container is stopped
# if the router disappears, and a hard wall-clock end (HARD_END, default +36h) stops it all.
set -uo pipefail

R=${R:-/home/hm/Projects/Tests/llm-benchmarks/2026-10-06/aider-polyglot-thinking}
read -r -a MODELS <<< "${MODELS:-qwen3.8-flash-next-iq2 qwen3.8-27b-q6-mtp}"
read -r -a CHUNKS <<< "${CHUNKS:-0:25 25:50}"
declare -A GUESS=([qwen3.8-27b-q6-mtp]=420 [qwen3.8-flash-next-iq2]=600)
AIDER_COMMIT=5dc9490
T0=$(date +%s); END=${HARD_END:-$((T0 + 36 * 3600))}
cd "$R"

log() { echo "[$(date +'%F %T')] $*" | tee -a "$R/driver.log"; }
router_pid() { ss -ltnpH "sport = :8080" 2>/dev/null | grep -oP 'pid=\K[0-9]+' | head -1; }
count_done() { [ -f "$R/runs/$1/progress.jsonl" ] && wc -l < "$R/runs/$1/progress.jsonl" || echo 0; }

run_model() {  # $1 model  $2 start  $3 end
  local m=$1 name="polyglot-think-${1//[^a-zA-Z0-9]/-}"
  CTR_NAME=$name R="$R" "$R/ctr.sh" python3 /scripts/polyglot_run.py run --order /run/order.txt \
    --model-id "$m" --outdir "/run/runs/$m" --settings /run/models.yml \
    --metadata /run/model-metadata.json --start "$2" --end "$3" --deadline "$END" \
    --est-secs "${GUESS[$m]}" --commit-hash "$AIDER_COMMIT" >> "$R/runs/$m.stdout" 2>&1 &
  local cpid=$!
  while kill -0 "$cpid" 2>/dev/null; do
    sleep 5
    if [ "$(date +%s)" -ge "$END" ]; then
      log "!!! HARD END reached -- stopping $m mid-exercise (that exercise is not scored)"
      podman stop -t 10 "$name" >/dev/null 2>&1; break
    fi
    if [ -z "$(router_pid)" ]; then
      log "!!! :8080 router gone during $m -- stopping its container"; podman stop -t 10 "$name" >/dev/null 2>&1; break
    fi
  done
  wait "$cpid"; local rc=$?
  log "$m: rc=$rc, $(count_done "$m") exercises scored"
}

preflight() {
  local m=$1 out
  out=$(python3 "$R/probe.py" "$m" 2>&1)
  echo "$out" >> "$R/preflight.jsonl"
  if python3 -c 'import json,sys; sys.exit(0 if json.loads(sys.argv[1]).get("ok") else 1)' "$out" 2>/dev/null; then
    log "$m: preflight OK -- $out"; return 0
  fi
  log "!!! $m: CANNOT LOAD / CANNOT SERVE THINKING-ON -- $out. Skipped; this is not a score."
  return 1
}

mkdir -p "$R/runs"
log "=== start: models ${MODELS[*]}, chunks ${CHUNKS[*]}, hard end $(date -d @$END +'%F %T')"
[ -z "$(router_pid)" ] && { log "!!! :8080 router is not running -- nothing to test"; exit 1; }
for c in "${CHUNKS[@]}"; do
  s=${c%:*}; e=${c#*:}
  for m in "${MODELS[@]}"; do
    [ "$(date +%s)" -ge "$END" ] && break 2
    [ "$(count_done "$m")" -ge "$e" ] && continue
    log "--- $m [$s,$e)"
    preflight "$m" || continue
    run_model "$m" "$s" "$e"
  done
done
log "=== finished at $(date +'%F %T'), $(( ($(date +%s) - T0) / 60 )) min"
for m in "${MODELS[@]}"; do log "  $m: $(count_done "$m") exercises"; done
