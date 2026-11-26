#!/bin/bash
# Two more Vibe agent-harness study rows on the Vibe Pro allowance before its 12-01 reset (user 2026-11-25 15:0x: "Yes"
# to GLM-5.3 and DeepSeek V4.1 Flash, both Mistral-hosted, after GLM-5.3 Flash). Vibe 3.1.2 (audited; auto-update off),
# thinking `high` like every Vibe row. Each: a 6-cell smoke (must pass >= 4 within four), then the same chain as
# eval/runs/vibe-glm-5-3-flash-20261125.sh. Harness comparisons with their tool-free Fireworks rows; never main-table rows.
# Waits for the GLM-5.3 Flash chain (PID as $1; held in CHAIN, since chain-lib uses P for the runner: 20:13 exit 127). Any stop exits 3 for review; re-run resumes.
cd /home/aharmon/BytecodeAgent; . eval/runs/chain-lib.sh; T=20261125
CHAIN=${1:?flash chain pid}; while kill -0 $CHAIN 2>/dev/null; do sleep 120; done
for pair in "glm-5-3:glm-5-3" "deepseek-v4-1-flash-1017:deepseek-v4-1-flash"; do
  m=${pair%%:*}; d=${pair##*:}; M="--model vibe:$m --jobs 4"
  step eval/runs/smoke-vibe-$d-$T 6 --tasks sum_to $M --max-calls 12 || exit 3
  ok=$(gate eval/runs/smoke-vibe-$d-$T); echo "$m smoke within four: $ok/6"; [ "$ok" -ge 4 ] || { echo "smoke failed"; exit 3; }
  step eval/runs/vibe-$d-$T 224 --tasks all $M --max-calls 900 || exit 3
  step eval/runs/hex-vibe-$d-$T 16 --tasks round1 --paths hex $M --max-calls 70 || exit 3
  step eval/runs/apps-vibe-$d-$T 96 --tasks apps $M --max-calls 400 || exit 3
  n=$(gate eval/runs/hex-vibe-$d-$T); echo "$m hex functions within four: $n/16"
  if [ "$n" -ge 12 ]; then step eval/runs/apps-hex-vibe-$d-$T 16 --tasks apps --paths hex --samples 1 --model vibe:$m --jobs 2 --max-calls 70 || exit 3; else echo "gate not met"; fi
done
echo ALLDONE
