#!/bin/bash
# gpt-5.3-codex through GitHub Copilot, the full set (user 2026-12-01: "Codex only" for December's credits; Kimi K3's
# hex programs and apps wait for January). Copilot CLI 1.0.107 / SDK 1.0.29; the Responses `text` key is
# {"verbosity": "low"} only, audited 12-01 (eval/audits/copilot-gpt-5.3-codex-20261201); smoke 5/5 at ~0.46 credits a
# call. Copilot's default effort (medium), 2 calls at a time, Copilot Pro AI credits (overage off). Each step after the
# first runs only while >= 30% of the month's credits remain (the readout is account-wide: MAI's use counts).
cd /home/aharmon/BytecodeAgent; . eval/runs/chain-lib.sh; T=20261201
left() { .venv/bin/python -c "
import json,glob
v=[(json.loads(l).get('usage') or {}).get('plan_remaining_pct') for f in sorted(glob.glob('eval/runs/*copilot-gpt-5.3-codex*-$T/*/baseline/attempts.jsonl')) for l in open(f)]
v=[x for x in v if isinstance(x,(int,float))]; print(int(min(v)) if v else 100)"; }
gatecredits() { l=$(left); echo "$(date +%T) Copilot credits remaining: $l%"; [ "$l" -ge 30 ] || { echo "below 30%: stopping before $1"; exit 4; }; }
for m in gpt-5.3-codex; do
  X="--model copilot:$m --jobs 2"; D=copilot-$m-$T
  gatecredits "$m functions"; step eval/runs/$D 224 --tasks all $X --max-calls 900 || exit 3
  gatecredits "$m hex functions"; step eval/runs/hex-$D 16 --tasks round1 --paths hex $X --max-calls 70 || exit 3
  gatecredits "$m apps"; step eval/runs/apps-$D 96 --tasks apps $X --max-calls 400 || exit 3
  n=$(gate eval/runs/hex-$D); echo "$m hex functions within four: $n/16"
  if [ "$n" -ge 12 ]; then gatecredits "$m hex programs"; step eval/runs/apps-hex-$D 16 --tasks apps --paths hex --samples 1 $X --max-calls 70 || exit 3; else echo "$m gate not met"; fi
done
echo "ALLDONE $(date '+%m-%d %T')"
