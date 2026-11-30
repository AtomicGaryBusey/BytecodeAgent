#!/bin/bash
# Meta Muse Glimmer 30B, FP8: the second of the two quants the user prepared (go-ahead 2026-11-25 17:0x for both),
# after BF16 (eval/runs/glimmer-30b-bf16-20261126.sh, done 2026-11-28 16:13 PST). Aurora SRE swapped the weights only
# (WEIGHTS=muse-glimmer-30b-fp8; the same vLLM image and commit, launch line, DFlash drafter and settings) on 2026-11-29
# 00:14Z. Route Muse-Glimmer-30B-FP8 (the BF16 name then returns 404, so the run cannot score the wrong weights).
# Everything else as BF16: tool-free, token budget, streaming, the same chain, gate and parallelism (functions 4, hex
# functions 8, apps and hex programs 2). Acceptance check on the named route before launch:
# eval/audits/muse-glimmer-30b-fp8-20261128/. Any stop exits 3 for review (re-run resumes).
cd /home/aharmon/BytecodeAgent; . eval/runs/chain-lib.sh; . ~/.config/bca/glimmer-30b.env; T=20261128
M="--model vllm:Muse-Glimmer-30B-FP8@budget"; D=glimmer-30b-fp8-budget-$T
BCA_VLLM_SLOTS=4 step eval/runs/smoke-$D 5 --tasks sum_to,gcd,popcount,fib,bmax --paths stream --isas x86_64 $M --jobs 4 --max-calls 20 || exit 3
ok=$(gate eval/runs/smoke-$D); echo "Glimmer FP8 smoke within four: $ok/5"; [ "$ok" -ge 3 ] || { echo "smoke failed"; exit 3; }
BCA_VLLM_SLOTS=4 step eval/runs/$D 224 --tasks all $M --jobs 4 --max-calls 900 || exit 3
BCA_VLLM_SLOTS=8 step eval/runs/hex-$D 16 --tasks round1 --paths hex $M --jobs 8 --max-calls 70 || exit 3
BCA_VLLM_SLOTS=2 step eval/runs/apps-$D 96 --tasks apps $M --jobs 2 --max-calls 400 || exit 3
n=$(gate eval/runs/hex-$D); echo "Glimmer FP8 hex functions within four: $n/16"
if [ "$n" -ge 12 ]; then BCA_VLLM_SLOTS=2 step eval/runs/apps-hex-$D 16 --tasks apps --paths hex --samples 1 $M --jobs 2 --max-calls 70; else echo "gate not met"; fi
echo ALLDONE
