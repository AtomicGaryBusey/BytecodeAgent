#!/bin/bash
# Codex-plan items named by the user 2026-11-21 ("Yes run the Codex models, the Astra and Sol second long sample, and
# Astra with declared_annotated"), ChatGPT Pro plan, Codex CLI 0.167.0 (audited), effort pinned at the catalog default
# as for every Codex row (gpt-6-astra low, gpt-6-sol medium), 3 calls at once:
#   1. second long-battery sample (54 cells each), GPT-6 Astra then GPT-6 Sol: fresh, independent run dirs, as the
#      Grok second samples (eval/runs/long-s2-grok-20261113.sh); not the models' main-table rows.
#   2. GPT-6 Astra `declared_annotated` on hex programs (16 cells), the pair to apps-hex-declared-astra-20261002.
# A usage-limit or aborted stop exits 3 and is left for review (resume with the same script: step() skips done runs).
cd /home/aharmon/BytecodeAgent; . eval/runs/chain-lib.sh; T=20261121
for r in "long-s2-gpt-6-astra-$T 54 --tasks long --model codex:gpt-6-astra --jobs 3 --max-calls 250" \
         "long-s2-gpt-6-sol-$T 54 --tasks long --model codex:gpt-6-sol --jobs 3 --max-calls 250" \
         "apps-hex-declared-annotated-astra-$T 16 --tasks apps --paths hex --samples 1 --variant declared_annotated --model codex:gpt-6-astra --jobs 3 --max-calls 70"; do
  set -- $r; d=eval/runs/$1; shift
  step $d "$@"
  [ "$(done_cells $d)" -ge "$1" ] || { echo "$(date +%T) $d stopped short: stopping"; exit 3; }
done
echo ALLDONE
