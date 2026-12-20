#!/bin/bash
# IBM Bob Shell agent-harness study (user, 2026-12-16): "Separate harness row", "Full set", overage off on the
# account, key reused from ~/.config/cba/bob.env. Bob Shell 2.1.0 (COBOL Agent's install, audited there), tier
# premium; Bob wraps our system prompt in its own (vendor_bob docstring), so the row is reported apart.
# Run-wide cap: 40 Bobcoins of the trial's ~50 (BCA_BOB_CAP_COINS; ledger ~/.local/state/bca/bob-spend.json).
# Smoke 12-16: 1 probe + 3 app calls, 0.033 Bobcoins (~0.01 a call). Resumes in place.
cd /home/aharmon/BytecodeAgent; . eval/runs/chain-lib.sh; T=20261216
export BCA_BOB_CAP_COINS=40
X="--model bob:premium --jobs 2"; s=bob-premium
step eval/runs/$s-$T 224 --tasks all $X --max-calls 500
step eval/runs/hex-$s-$T 16 --tasks round1 --paths hex $X --max-calls 70
step eval/runs/apps-$s-$T 96 --tasks apps $X --max-calls 300
n=$(gate eval/runs/hex-$s-$T); echo "bob:premium hex functions within four: $n/16"
if [ "$n" -ge 12 ]; then step eval/runs/apps-hex-$s-$T 16 --tasks apps --paths hex --samples 1 $X --max-calls 70; else echo "bob:premium: gate not met"; fi
echo ALLDONE
