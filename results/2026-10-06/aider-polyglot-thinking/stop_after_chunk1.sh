#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# Owner asked (09:40): stop after the first 25 exercises for both models, resume 25-50 at 21:00.
# drive.sh is already running with CHUNKS="0:25 25:50", and a running bash script must not be
# edited, so this watches its log and stops the unit the moment Q6 finishes its [0,25) chunk,
# before Flash-Next's [25,50) chunk can score anything.
R=/home/hm/Projects/Tests/llm-benchmarks/2026-10-06/aider-polyglot-thinking
log() { echo "[$(date +'%F %T')] $*" | tee -a "$R/driver.log"; }
while systemctl --user is-active -q polyglot-think; do
  if grep -q 'qwen3.8-27b-q6-mtp: rc=' "$R/driver.log"; then
    systemctl --user stop polyglot-think
    for c in $(podman ps --format '{{.Names}}' | grep '^polyglot-think-'); do podman stop -t 10 "$c" >/dev/null; done
    log "=== stopped after chunk [0,25) at the owner's request; 25-50 resumes 21:00 (timer polyglot-think-resume)"
    for f in "$R"/runs/*/progress.jsonl; do log "  $(basename "$(dirname "$f")"): $(wc -l < "$f") exercises"; done
    exit 0
  fi
  sleep 3
done
log "stopper: drive.sh exited on its own before Q6 finished [0,25) -- nothing stopped"
