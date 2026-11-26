#!/bin/bash
# Codex GPT-6.2 Sol and Astra (user 2026-11-22: "Yes proceed", after the plan for OpenAI's keep-prefix-unchanged
# guide). ChatGPT Pro plan, Codex CLI 0.171.0 (audited 11-22, eval/audits/codex-0.171.0-20261122; pinned): for
# GPT-6.2 our SYSTEM_PROMPT is the first developer input item, no top-level `instructions`, no tools. Effort
# pinned at the live catalog default as for every Codex row (both `low`, read 11-22). 3 calls at once. Smoke 5/5
# first attempt for each. Full set per model: functions -> hex functions -> apps -> hex programs (gate 12/16).
# A usage-limit or aborted stop exits 3 for review (re-run resumes: step() skips finished runs).
cd /home/aharmon/BytecodeAgent; . eval/runs/chain-lib.sh; T=20261122
for m in sol astra; do
  M="--model codex:gpt-6.2-$m --jobs 3"
  step eval/runs/codex-gpt-6.2-$m-$T 224 --tasks all $M --max-calls 900 || exit 3
  step eval/runs/hex-codex-gpt-6.2-$m-$T 16 --tasks round1 --paths hex $M --max-calls 70 || exit 3
  step eval/runs/apps-codex-gpt-6.2-$m-$T 96 --tasks apps $M --max-calls 400 || exit 3
  n=$(gate eval/runs/hex-codex-gpt-6.2-$m-$T); echo "GPT-6.2 $m hex functions within four: $n/16"
  if [ "$n" -ge 12 ]; then step eval/runs/apps-hex-codex-gpt-6.2-$m-$T 16 --tasks apps --paths hex --samples 1 $M --max-calls 70 || exit 3; fi
done
echo ALLDONE
