#!/bin/bash
# Meta Muse Glimmer 30B, BF16 (the reference quant; FP8 follows), on the user's DGX Spark cluster. The user
# 2026-11-25 17:0x: two Glimmer quants prepared, "Once maintenance on the cluster is complete I'll bring them up and
# you can benchmark"; Aurora SRE reported BF16 live 2026-11-26 11:52Z. Tool-free, like every local row.
# Serving (Aurora SRE, 2026-11-26): meta-models/Muse-Glimmer-30B, BF16, 29.8B dense, vLLM 0.31.0 (aurora-vllm-ray
# 26.10, the same image and commit 88641915 MiMo ran on), TP=2 over two Sparks, official DFlash drafter, context
# 131,072, KV ~940k tokens; always reasons (`enable_thinking: false` is ignored), reasoning in reasoning_content.
# The route is named per quant (Muse-Glimmer-30B-BF16): after a swap the other quant's name returns 404, and every
# stream chunk must name the route, so a run can never score the wrong weights. Endpoint and key in
# ~/.config/bca/glimmer-30b.env (+ the shared key file), not in the repo. Acceptance check 2026-11-26 04:07 PST on
# the gym-eval alias, and on the named route (live 16:50Z) before launch: eval/audits/muse-glimmer-30b-bf16-20261126/.
# Token-budget mode, streaming, the same chain and gate as MiMo. Parallelism per battery (Aurora SRE's measurements:
# per-stream 29.2/25.9/21.2/16.5 tok/s at 1/2/4/8 streams; the binding limit is LiteLLM's per-chunk timeout, which a
# stream does not hit): functions at 4, hex functions at 8, apps and hex programs at 2 (Aurora's limit for apps).
# A 5-cell smoke first (>= 3/5 within four). Any stop exits 3 for review (re-run resumes).
cd /home/aharmon/BytecodeAgent; . eval/runs/chain-lib.sh; . ~/.config/bca/glimmer-30b.env; T=20261126
M="--model vllm:Muse-Glimmer-30B-BF16@budget"; D=glimmer-30b-bf16-budget-$T
BCA_VLLM_SLOTS=4 step eval/runs/smoke-$D 5 --tasks sum_to,gcd,popcount,fib,bmax --paths stream --isas x86_64 $M --jobs 4 --max-calls 20 || exit 3
ok=$(gate eval/runs/smoke-$D); echo "Glimmer BF16 smoke within four: $ok/5"; [ "$ok" -ge 3 ] || { echo "smoke failed"; exit 3; }
BCA_VLLM_SLOTS=4 step eval/runs/$D 224 --tasks all $M --jobs 4 --max-calls 900 || exit 3
BCA_VLLM_SLOTS=8 step eval/runs/hex-$D 16 --tasks round1 --paths hex $M --jobs 8 --max-calls 70 || exit 3
BCA_VLLM_SLOTS=2 step eval/runs/apps-$D 96 --tasks apps $M --jobs 2 --max-calls 400 || exit 3
n=$(gate eval/runs/hex-$D); echo "Glimmer BF16 hex functions within four: $n/16"
if [ "$n" -ge 12 ]; then BCA_VLLM_SLOTS=2 step eval/runs/apps-hex-$D 16 --tasks apps --paths hex --samples 1 $M --jobs 2 --max-calls 70; else echo "gate not met"; fi
echo ALLDONE
