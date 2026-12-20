#!/bin/bash
# gpt-5.3-codex through Copilot, the rest after the functions (user 2026-12-01 15:3x: "Run until credits end"). The
# functions cost ~653 credits (median 1.7 a call, 4x the smoke's rate), which tripped the 30% floor at 27%. No floor
# here: hex functions, then apps, then hex programs if hex functions reach >= 12/16 within four, until Copilot refuses
# for lack of credits (overage is off, so a refused call is void, nothing is scored, and the run stops). Whatever is
# left resumes in January from the same run dirs.
cd /home/aharmon/BytecodeAgent; . eval/runs/chain-lib.sh; T=20261201
m=gpt-5.3-codex; X="--model copilot:$m --jobs 2"; D=copilot-$m-$T
step eval/runs/hex-$D 16 --tasks round1 --paths hex $X --max-calls 70 || exit 3
step eval/runs/apps-$D 96 --tasks apps $X --max-calls 400 || exit 3
n=$(gate eval/runs/hex-$D); echo "$m hex functions within four: $n/16"
if [ "$n" -ge 12 ]; then step eval/runs/apps-hex-$D 16 --tasks apps --paths hex --samples 1 $X --max-calls 70 || exit 3; else echo "$m gate not met"; fi
echo "ALLDONE $(date '+%m-%d %T')"
