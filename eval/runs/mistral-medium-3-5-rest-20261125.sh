#!/bin/bash
# Mistral Medium 3.5, the last of November's API allowance (user 2026-11-25 13:4x: "do a partial run with the remaining
# $1.51"). Portal: $28.49 of $30 used after rounds 1 + 2, which cost $1.54 real for $2.31 booked (real = 0.67 x booked).
# Cap (booked, cumulative for the model): 4.45 = 2.31 spent + 2.14 more, i.e. at most ~$1.43 real more, so the month
# stays under $30. Each call reserves $0.55 booked, so it actually stops near $3.90 booked (~$1.07 real more).
# Long battery first (54 cells), then adversarial (60), one call at a time; whatever the cap stops is reported partial.
cd /home/aharmon/BytecodeAgent; . eval/runs/chain-lib.sh; T=20261125
export BCA_MISTRAL_CAP_USD=4.45
M="--model mistral:mistral-medium-3-5 --jobs 1"
step eval/runs/mistral-medium-3-5-long-$T 54 --tasks long $M --max-calls 400
step eval/runs/mistral-medium-3-5-adv-$T 60 --tasks adversarial $M --max-calls 400
echo ALLDONE
