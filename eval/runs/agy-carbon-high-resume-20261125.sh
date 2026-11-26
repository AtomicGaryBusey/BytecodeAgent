#!/bin/bash
# Resume Gemini 4 Carbon High after the Antigravity quota stop (14:44:02 PST 11-25: "Individual quota reached ...
# Resets in 3h16m53s", i.e. ~18:01). Sleeps to 18:05, re-runs the chain (step() resumes); if it stops on quota again
# it waits 30 min and retries, up to 16 times. Any other stop is left for review.
cd /home/aharmon/BytecodeAgent; S=eval/runs/agy-carbon-high-20261125.sh; L=eval/runs/agy-carbon-high-20261125.log
sleep $(( $(date -d "18:05" +%s) - $(date +%s) ))
for i in $(seq 1 16); do
  bash $S >> $L 2>&1; rc=$?
  tail -n 2 $L | grep -q ALLDONE && { echo "$(date +%T) done"; exit 0; }
  tail -n 1 $L | grep -q "quota or abort" && grep -q "RESOURCE_EXHAUSTED" <(tail -n 5 eval/runs/agy-carbon-high-20261125*.out 2>/dev/null; tail -n 5 eval/runs/*-agy-carbon-high-20261125.out 2>/dev/null) || { echo "$(date +%T) stopped (rc $rc), not a quota stop: leaving it"; exit 3; }
  echo "$(date +%T) quota again: waiting 30 min"; sleep 1800
done
