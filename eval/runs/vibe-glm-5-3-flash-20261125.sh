#!/bin/bash
# GLM-5.3 Flash (Mistral-hosted, `vibe:zai-glm-5-3-flash`) in the Mistral Vibe agent-harness study (user 2026-11-25 14:4x:
# "Let's do GLM-5.3 Flash now", moved up from after the 12-01 reset to use the Vibe Pro allowance before it resets).
# Vibe 3.1.2, the audited version the Large 4 / Medium 3.5 rows ran on (reinstalled 11-25 after an auto-update to
# 3.1.5; auto-update now off in ~/.vibe/config.toml). Catalog default thinking `high`. Smoke 6/6 within four (5 first).
# Same chain as eval/runs/vibe-study-20261111.sh: four function batteries, hex functions, apps, hex programs if hex
# functions reach >= 12/16 within four. Reported apart from the tool-free rows. Resumable (step()); stops exit 3.
cd /home/aharmon/BytecodeAgent; . eval/runs/chain-lib.sh; T=20261125
M="--model vibe:zai-glm-5-3-flash --jobs 4"
step eval/runs/vibe-glm-5-3-flash-$T 224 --tasks all $M --max-calls 900 || exit 3
step eval/runs/hex-vibe-glm-5-3-flash-$T 16 --tasks round1 --paths hex $M --max-calls 70 || exit 3
step eval/runs/apps-vibe-glm-5-3-flash-$T 96 --tasks apps $M --max-calls 400 || exit 3
n=$(gate eval/runs/hex-vibe-glm-5-3-flash-$T); echo "GLM-5.3 Flash hex functions within four: $n/16"
if [ "$n" -ge 12 ]; then step eval/runs/apps-hex-vibe-glm-5-3-flash-$T 16 --tasks apps --paths hex --samples 1 --model vibe:zai-glm-5-3-flash --jobs 2 --max-calls 70; else echo "gate not met"; fi
echo ALLDONE
