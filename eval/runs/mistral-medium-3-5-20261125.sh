#!/bin/bash
# Mistral Medium 3.5, tool-free, through Mistral's own API (user 2026-11-25: "a Medium run based on available credits
# left"; the user's portal screenshot: $26.95 of the $30 November API allowance used, so $3.05 left). The pair to its
# Vibe agent-harness row. Booked at the aggregators' 1.50 / 7.50 per 1M (Mistral's page does not list Medium 3.5); the
# real rate is unknown, so the cap is set as if real = booked: $2.90 keeps the month under $30 in every case.
# Measured in Vibe, Medium 3.5 writes ~12k output tokens per function call (~$0.09 booked), so $2.90 buys roughly
# 30-60 calls: round 1 only (48 cells), 2 calls at once (each call reserves up to 65,536 output tokens = $0.49
# against the cap). Expect it to stop at the cap partway; the row is then reported as partial. The rest of the
# battery can run after the 12-01 reset if the user wants it.
cd /home/aharmon/BytecodeAgent; . eval/runs/chain-lib.sh; T=20261125
export BCA_MISTRAL_CAP_USD=2.90
step eval/runs/mistral-medium-3-5-r1-$T 48 --tasks round1 --model mistral:mistral-medium-3-5 --jobs 2 --max-calls 120
echo ALLDONE
