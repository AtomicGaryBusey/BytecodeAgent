#!/bin/bash
# Mistral 5 Flash and Mistral 5 Nano in the Vibe agent-harness study (user 2026-12-17: "Vibe harness rows"), on the
# Vibe Pro allowance. Vibe 3.1.2 (audited; auto-update off), thinking `high` like every Vibe row. Each: a 6-cell smoke
# (must pass >= 4 within four), then the same chain as eval/runs/vibe-more-20261125.sh. Never main-table rows.
# Any stop exits 3 for review; re-run resumes.
cd /home/aharmon/BytecodeAgent; . eval/runs/chain-lib.sh; T=20261217
for m in mistral-5-flash mistral-5-nano; do
  d=$m; M="--model vibe:$m --jobs 4"
  step eval/runs/smoke-vibe-$d-$T 6 --tasks sum_to $M --max-calls 12 || exit 3
  ok=$(gate eval/runs/smoke-vibe-$d-$T); echo "$m smoke within four: $ok/6"; [ "$ok" -ge 4 ] || { echo "smoke failed"; exit 3; }
  step eval/runs/vibe-$d-$T 224 --tasks all $M --max-calls 900 || exit 3
  step eval/runs/hex-vibe-$d-$T 16 --tasks round1 --paths hex $M --max-calls 70 || exit 3
  step eval/runs/apps-vibe-$d-$T 96 --tasks apps $M --max-calls 400 || exit 3
  n=$(gate eval/runs/hex-vibe-$d-$T); echo "$m hex functions within four: $n/16"
  if [ "$n" -ge 12 ]; then step eval/runs/apps-hex-vibe-$d-$T 16 --tasks apps --paths hex --samples 1 --model vibe:$m --jobs 2 --max-calls 70 || exit 3; else echo "gate not met"; fi
done
echo ALLDONE
