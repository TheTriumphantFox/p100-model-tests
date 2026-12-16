#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# CUDA1 expert tier vs layer split 36 (PLAN.md). Usage: run_tier.sh sizing | run_tier.sh measure
# Each start goes through ../phase0/run_arm.py (watchdog by PID, floor 3 GiB). The service must be stopped first.
set -u
cd "$(dirname "$0")"
PY=~/AI/Strata/.venv/bin/python
RUN=../phase0/run_arm.py
P=~/AI/Strata/expert-profile-mix-2026-11-09.bin
COMMON=(--profile "$P" --vision '{"cuda_device": 1}' --env STRATA_PREFILL_CPU_SHARE=0 --env STRATA_DECODE_TIMING=1)
WORK=(--workload both --bench128k --image ../phase0/vision-test.png)
B0=(--set-arg=--vram-reserve-mib=1000 --set-arg=--vram-reserve-later-mib=1000)
B1=("${B0[@]}" --drop-arg=--resident-experts)
B1M=("${B0[@]}" --drop-arg=--resident-experts --xarg=--mmap-experts)
T=(--set-arg=--vram-reserve-mib=1000 --drop-arg=--vram-reserve-later-mib=1 --drop-arg=--resident-experts --cfg-del=gpu
   --env CUDA_DEVICE_ORDER=PCI_BUS_ID --env CUDA_VISIBLE_DEVICES=0,1
   --xarg=--expert-cache-device1 --xarg=auto --xarg=--remote-expert-opt)
TM=(--set-arg=--vram-reserve-mib=1000 --drop-arg=--vram-reserve-later-mib=1 --drop-arg=--resident-experts --cfg-del=gpu
    --env CUDA_DEVICE_ORDER=PCI_BUS_ID --env CUDA_VISIBLE_DEVICES=0,1
    --xarg=--expert-cache-device1 --xarg=7000 --xarg=--remote-expert-opt --xarg=--mmap-experts)
arm() { local name=$1; shift; echo "$(date +%T) start $name"; $PY $RUN "../expert-tier/$name" "${COMMON[@]}" "$@" > "$name.out" 2>&1; echo "$(date +%T) done $name ($?)"; sleep 15; }
case "${1:-}" in
  sizing)  arm T-sizing --workload none "${T[@]}" ;;
  sizing-mmap) arm T-mmap-sizing --workload smoke "${T[@]}" --xarg=--mmap-experts ;;
  measure) arm B0-r1 "${WORK[@]}" "${B0[@]}"; arm T-r1 "${WORK[@]}" "${T[@]}"; arm B1-r1 "${WORK[@]}" "${B1[@]}"
           arm B1-r2 "${WORK[@]}" "${B1[@]}"; arm T-r2 "${WORK[@]}" "${T[@]}"; arm B0-r2 "${WORK[@]}" "${B0[@]}" ;;
  measure-mmap) arm B0-r1 "${WORK[@]}" "${B0[@]}"; arm Tm-r1 "${WORK[@]}" "${TM[@]}"; arm B1m-r1 "${WORK[@]}" "${B1M[@]}"
           arm B1m-r2 "${WORK[@]}" "${B1M[@]}"; arm Tm-r2 "${WORK[@]}" "${TM[@]}"; arm B0-r2 "${WORK[@]}" "${B0[@]}" ;;
  *) echo "usage: $0 sizing|measure"; exit 2 ;;
esac
echo "$(date +%T) all done"
