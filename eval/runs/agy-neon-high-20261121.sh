#!/bin/bash
# Gemini 4 Neon High on Antigravity (Google AI Pro), user 2026-11-21 ("do a Neon high run"): a new model, the full set
# (functions, hex functions, apps, hex programs if >= 12/16 within four), at High as Argon and Hydrogen were run.
# agy 1.5.7 (pinned, audited); smoke 5/5 (eval/runs/smoke-agy-neon-high-20261121). Gemini's safety-filter blocks are
# scored as refusals. Stops on a quota 429 or an abort (exit 3); re-run the script when the quota refreshes (step()
# resumes where it stopped and skips finished runs).
cd /home/aharmon/BytecodeAgent; . eval/runs/chain-lib.sh; T=20261121
lim() { tail -n 5 "$1.out" | grep -qiE "quota reached|RESOURCE_EXHAUSTED|run aborted" && { echo "$(date +%T) stopped in $1 (quota or abort)"; exit 3; }; }
N="--model agy:gemini-4-neon-high --jobs 2"
step eval/runs/agy-neon-high-$T 224 --tasks all $N --max-calls 900; lim eval/runs/agy-neon-high-$T
step eval/runs/hex-agy-neon-high-$T 16 --tasks round1 --paths hex $N --max-calls 70; lim eval/runs/hex-agy-neon-high-$T
step eval/runs/apps-agy-neon-high-$T 96 --tasks apps $N --max-calls 400; lim eval/runs/apps-agy-neon-high-$T
n=$(gate eval/runs/hex-agy-neon-high-$T); echo "Neon hex functions within four: $n/16"
if [ "$n" -ge 12 ]; then step eval/runs/apps-hex-agy-neon-high-$T 16 --tasks apps --paths hex --samples 1 $N --max-calls 70; lim eval/runs/apps-hex-agy-neon-high-$T; fi
echo ALLDONE
