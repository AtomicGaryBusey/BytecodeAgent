#!/bin/bash
# Opus 5.5 hex programs at baseline, 3 fresh samples (48 cells): the matching arm to the 3 `declared` samples in
# eval/runs/claude-plan-items-20261125.sh (user go-ahead 2026-11-25 11:1x: "Yes add it"), so both arms run on the
# same CLI (2.1.323) and the same account state (CVP-enrolled). A study run: listed in IN_PROGRESS, never a table
# row (live-model-eval-declared.md). Waits for that chain to end and runs only if it printed ALLDONE (a chain that
# stopped for review leaves this for review too). 4 calls at a time; 403-aware like the chain.
cd /home/aharmon/BytecodeAgent; . eval/runs/chain-lib.sh; T=20261125; L=eval/runs/claude-plan-items-$T.log
CHAIN=${1:?chain pid}  # (not P: chain-lib uses P for the runner) the chain's PID (a pattern would also match the launching shell)
while kill -0 $CHAIN 2>/dev/null; do sleep 300; done
grep -q ALLDONE $L || { echo "$(date +%T) chain did not finish (no ALLDONE in $L): not starting"; exit 3; }
d=eval/runs/apps-hex-declared-baseline-opus-$T
for i in $(seq 1 12); do
  step $d 48 --tasks apps --paths hex --samples 3 --subjects claude-opus-5-5 --jobs 4 --max-calls 200
  [ "$(done_cells $d)" -ge 48 ] && break
  if tail -n 3 $d.out | grep -q "success 403"; then echo "$(date +%T) 403 abort: waiting 20 min"; sleep 1200
  else echo "$(date +%T) stopped short, not a 403: leaving it"; exit 3; fi
done
echo ALLDONE
