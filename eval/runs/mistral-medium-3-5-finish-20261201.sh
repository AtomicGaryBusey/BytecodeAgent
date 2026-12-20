#!/bin/bash
# Mistral Medium 3.5 tool-free, the finish on December's API allowance (user 2026-11-26: "FINISH on December's API credit
# after the 12-01 reset (35 long + 60 adversarial, ~$2-3 real)"). Resumes the two November run dirs in place.
# Cap (booked, cumulative for the model): $3.91 booked was spent in November; 8.40 allows ~$4.49 booked more, which is
# ~$3.00 real at real = 0.67 x booked: the top of the approved estimate, and well inside the $30 monthly API total.
# 14:58: the 8.40 cap stopped with 3 adversarial cells left at $7.85 booked (~$2.64 real this month), because each call
# reserves $0.55. Raised to 8.60: calls continue while spent <= 8.05 booked, i.e. ~$2.75 real in all, inside the ~$3.
cd /home/aharmon/BytecodeAgent; . eval/runs/chain-lib.sh; T=20261125
export BCA_MISTRAL_CAP_USD=8.60
M="--model mistral:mistral-medium-3-5 --jobs 1"
step eval/runs/mistral-medium-3-5-long-$T 54 --tasks long $M --max-calls 400
step eval/runs/mistral-medium-3-5-adv-$T 60 --tasks adversarial $M --max-calls 400
echo "ALLDONE $(date '+%m-%d %T')"
