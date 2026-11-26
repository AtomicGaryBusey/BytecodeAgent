#!/bin/bash
# GPT-6.2 effort ladder (named by the user 2026-11-23 00:5x, battery chosen 01:0x: "Hex programs + apps"), to use the
# week's remaining ChatGPT Pro plan. Sol and Astra at `medium` and `high` (explicit --effort; the main-table rows stay
# at the pinned catalog default `low`, eval/runs/codex-gpt-6.2-20261122.sh). The long battery was ruled out: at low
# both already pass 52-53 of 54 first. Hex programs and apps are where low leaves room (13/16 and 11/16; 91/96 each).
# Codex CLI 0.171.0 (audited 11-22, pinned), 3 calls at once, same limits as the low runs. Run dirs carry
# `effort-study`, so they stay out of the main tables (live-model-eval-effort.md). All four hex-program arms first
# (short), then the four apps arms. A usage-limit or aborted stop exits 3 for review (re-run resumes after the reset).
cd /home/aharmon/BytecodeAgent; . eval/runs/chain-lib.sh; T=20261123
for m in sol astra; do for e in medium high; do
  step eval/runs/apps-hex-effort-study-gpt-6.2-$m-$e-$T 16 --tasks apps --paths hex --samples 1 \
    --model codex:gpt-6.2-$m --effort $e --jobs 3 --max-calls 70 || exit 3
done; done
for m in sol astra; do for e in medium high; do
  step eval/runs/apps-effort-study-gpt-6.2-$m-$e-$T 96 --tasks apps --model codex:gpt-6.2-$m --effort $e \
    --jobs 3 --max-calls 400 || exit 3
done; done
echo ALLDONE
