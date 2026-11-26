#!/bin/bash
# Claude Opus 4.5 full set (user go-ahead 2026-11-19 18:39: "Let's knock out Opus 4.5"), through Claude Code (the
# pinned audited CLI) on the Claude Ultra plan, CLI-default effort, 4 calls at a time, the same settings as every other
# Claude row: functions (224), hex functions (16), apps (96), then hex programs (16) if hex functions reach >= 12/16
# within four. Run dirs keep the 20261111 names reserved in eval/model_names.py IN_PROGRESS. Resumable: a Cloudflare
# 403 abort waits 20 min and resumes; any other short stop exits 3 and is left for review. Opus 4.6 stays held.
cd /home/aharmon/BytecodeAgent; . eval/runs/chain-lib.sh; T=20261111; m=claude-opus-4-5-20251101; X="--subjects $m --jobs 4"
for r in "$m-$T 224 --tasks all $X --max-calls 450" "hex-$m-$T 16 --tasks round1 --paths hex $X --max-calls 70" \
         "apps-$m-$T 96 --tasks apps $X --max-calls 250" "GATE" \
         "apps-hex-$m-$T 16 --tasks apps --paths hex --samples 1 $X --max-calls 70"; do
  if [ "$r" = GATE ]; then n=$(gate eval/runs/hex-$m-$T); echo "$m hex functions within four: $n/16"; [ "$n" -ge 12 ] || break; continue; fi
  set -- $r; d=eval/runs/$1; shift
  for i in $(seq 1 12); do
    step $d "$@"
    [ "$(done_cells $d)" -ge "$1" ] && break
    if tail -n 3 $d.out | grep -q "success 403"; then echo "$(date +%T) 403 abort in $d: waiting 20 min"; sleep 1200
    else echo "$(date +%T) $d stopped short, not a 403: leaving it"; exit 3; fi
  done
done
echo ALLDONE
