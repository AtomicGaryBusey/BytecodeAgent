#!/bin/bash
# Codex GPT-6 Luna apps battery (named by the user 2026-11-23 00:5x: "GPT-6 Luna apps", to use the week's remaining
# ChatGPT Pro plan before its reset). Fills its missing row in the apps table. Codex CLI 0.171.0 (audited 11-22,
# pinned; Luna's function and hex rows ran on 0.157.1/0.160.0), effort pinned at medium (CODEX_PINNED_EFFORT, the
# catalog default, unchanged in the 11-22 live catalog), 3 calls at once like every Codex run. Hex programs already
# ran (0/16). A usage-limit or aborted stop exits 3 for review
# (re-run resumes: step() skips finished cells).
cd /home/aharmon/BytecodeAgent; . eval/runs/chain-lib.sh; T=20261123
step eval/runs/apps-codex-gpt-6-luna-$T 96 --tasks apps --model codex:gpt-6-luna --jobs 3 --max-calls 400 || exit 3
echo ALLDONE
