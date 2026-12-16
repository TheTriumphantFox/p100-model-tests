#!/usr/bin/env bash
# SECURITY: historical driver; may stop services, kill processes, or edit live presets.
if [ "${P100_ALLOW_ARCHIVED_DRIVER:-}" != "1" ]; then
  printf '%s\n' 'Refusing archived driver. Review SECURITY.md; explicitly set P100_ALLOW_ARCHIVED_DRIVER=1 only in a disposable test environment.' >&2
  exit 2
fi
# Run once the P100s are free of other tests: free both cards, re-run Strata 0.2.28's setup so it sizes on free
# cards and takes the BF16 picture reader, then the A/B (ab.sh). Flash-Next (strata.service) comes back at the end.
set -u
cd "$(dirname "$0")"
trap 'systemctl --user is-active -q strata || model-swap strata >> ab.log 2>&1; echo "go.sh end: strata $(systemctl --user is-active strata) $(date "+%-I:%M %p")" | tee -a ab.log' EXIT
systemctl --user stop llama-qwen4.service llama-nemotron.service llama-kolibri.service llama-ling.service llama-inkling.service strata.service
stop_model pi > /dev/null 2>&1 || true
sleep 3
echo "cards before setup: $(nvidia-smi --query-gpu=memory.used --format=csv,noheader | paste -sd' ') $(date '+%-I:%M %p')" | tee -a ab.log
M=$HOME/models/qwen4-35b-a3b
( cd ~/AI/Strata-0.2.28 && XDG_CONFIG_HOME=$HOME/AI/Strata-0.2.28/.xdg-config ./setup.sh --family qwen4-35b-a3b --model UD-Q4_K_XL \
    --gguf-dir $M/UD-Q4_K_XL --gguf-file mmproj=$M/mmproj-BF16.gguf --data-dir $HOME/AI/Strata-0.2.28-data \
    --cuda 12 --context 131072 --kv int8 --vision gpu --mtp on --no-start --no-browser --yes ) > strata-setup-2.log 2>&1 < /dev/null
rc=$?
echo "setup re-run exit $rc $(date '+%-I:%M %p')" | tee -a ab.log
[ $rc -eq 0 ] || exit 1
CFG=$HOME/AI/Strata-0.2.28/terminal/strata-qwen4-35b-a3b-ud-q4_k_xl.json
cp "$CFG" config-used.json
trap - EXIT
exec ./ab.sh "$CFG"
