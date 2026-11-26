#!/bin/bash
# Continuation of eval/runs/mistral-medium-3-5-20261125.sh (same go-ahead, same $2.90 booked cap for the model). Round 1
# stopped at 40/48 on that script's own --max-calls 120 (not the dollar cap: $0.69 booked spent; Medium 3.5 through
# the API writes short answers but needs many attempts). Finish round 1, then round 2 with what is left of the cap;
# a cap stop leaves the run partial and it is reported so.
cd /home/aharmon/BytecodeAgent; . eval/runs/chain-lib.sh; T=20261125
export BCA_MISTRAL_CAP_USD=2.90
M="--model mistral:mistral-medium-3-5 --jobs 1"  # 1 at once from 13:11: each call reserves $0.55, so 2 at once stopped at $1.80 of $2.90
step eval/runs/mistral-medium-3-5-r1-$T 48 --tasks round1 $M --max-calls 200
step eval/runs/mistral-medium-3-5-r2-$T 62 --tasks round2 $M --max-calls 400
echo ALLDONE
