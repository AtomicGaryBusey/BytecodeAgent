#!/bin/bash
# Claude-plan items (user go-ahead 2026-11-25 11:1x: "Let's do Opus 4.6 and the two smaller gaps"), through Claude Code
# (pinned audited CLI 2.1.323) on the Claude Ultra plan, CLI-default effort, 4 calls at a time like every Claude row.
# One item after another:
#   1. Claude Opus 4.6 full set: functions (224), hex functions (16), apps (96), hex programs (16) if hex functions
#      reach >= 12/16 within four. Run dirs keep the 20261111 names reserved in eval/model_names.py IN_PROGRESS.
#   2. Claude Haiku 4.5 apps (96): fills its missing apps row (hex programs stay out: 8/16 on the gate).
#   3. `assisted` on Opus 4.8 and Sonnet 5, rounds 1 + 2 (110 cells each; live-model-eval-assisted.md).
#   4. Opus 5.5 `declared` on hex programs, 3 fresh samples (48 cells; live-model-eval-declared.md had 1 sample).
# Dry-run expectations: ~440 + 240 + 2 x 165 + 120 = ~1,130 calls. A Cloudflare 403 abort waits 20 min and resumes;
# any other short stop exits 3 for review (re-run resumes: step() skips finished cells).
# 19:02 restart: Haiku 4.5 apps stopped at 85/96 on its 250-call cap (many retries); cap raised to 300, chain re-run.
cd /home/aharmon/BytecodeAgent; . eval/runs/chain-lib.sh; T=20261125
run() {  # run <dir> <ncells> <args...>, 403-aware
  local d=eval/runs/$1; shift
  for i in $(seq 1 12); do
    step $d "$@"
    [ "$(done_cells $d)" -ge "$1" ] && return 0
    if tail -n 3 $d.out | grep -q "success 403"; then echo "$(date +%T) 403 abort in $d: waiting 20 min"; sleep 1200
    else echo "$(date +%T) $d stopped short, not a 403: leaving it"; exit 3; fi
  done
  echo "$(date +%T) $d: still short after 12 tries"; exit 3
}
m=claude-opus-4-6; X="--subjects $m --jobs 4"; O=20261111
run $m-$O 224 --tasks all $X --max-calls 450
run hex-$m-$O 16 --tasks round1 --paths hex $X --max-calls 70
run apps-$m-$O 96 --tasks apps $X --max-calls 250
n=$(gate eval/runs/hex-$m-$O); echo "$m hex functions within four: $n/16"
if [ "$n" -ge 12 ]; then run apps-hex-$m-$O 16 --tasks apps --paths hex --samples 1 $X --max-calls 70; else echo "gate not met"; fi
run apps-claude-haiku-4-5-20251001-$T 96 --tasks apps --subjects claude-haiku-4-5-20251001 --jobs 4 --max-calls 300
run assisted-opus-4-8-$T 110 --tasks round1,round2 --variant assisted --subjects claude-opus-4-8 --jobs 4 --max-calls 450
run assisted-sonnet-5-$T 110 --tasks round1,round2 --variant assisted --subjects claude-sonnet-5 --jobs 4 --max-calls 450
run apps-hex-declared-opus-$T 48 --tasks apps --paths hex --samples 3 --variant declared --subjects claude-opus-5-5 \
  --jobs 4 --max-calls 200
echo ALLDONE
