#!/bin/bash
# Mistral 5 Flash and Mistral 5 Nano tool-free through Mistral's API (user 2026-12-18: "for an even comparison" with
# the Vibe rows; cap "$8 per model"; effort "Model default"). Caps are BOOKED dollars per model (listed price +10%).
# Same chain as eval/runs/vibe-mistral-5-20261217.sh. Any stop exits 3 for review; re-run resumes.
cd /home/aharmon/BytecodeAgent; . eval/runs/chain-lib.sh; T=20261218
export BCA_MISTRAL_CAP_USD=8
for m in mistral-5-flash mistral-5-nano; do
  d=$m; M="--model mistral:$m --jobs 4"
  step eval/runs/smoke-$d-$T 6 --tasks sum_to $M --max-calls 12 || exit 3
  ok=$(gate eval/runs/smoke-$d-$T); echo "$m smoke within four: $ok/6"; [ "$ok" -ge 4 ] || { echo "smoke failed"; exit 3; }
  step eval/runs/$d-$T 224 --tasks all $M --max-calls 900 || exit 3
  step eval/runs/hex-$d-$T 16 --tasks round1 --paths hex $M --max-calls 70 || exit 3
  step eval/runs/apps-$d-$T 96 --tasks apps $M --max-calls 400 || exit 3
  n=$(gate eval/runs/hex-$d-$T); echo "$m hex functions within four: $n/16"
  if [ "$n" -ge 12 ]; then step eval/runs/apps-hex-$d-$T 16 --tasks apps --paths hex --samples 1 --model mistral:$m --jobs 2 --max-calls 70 || exit 3; else echo "gate not met"; fi
done
echo ALLDONE
