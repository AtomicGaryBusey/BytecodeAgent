#!/bin/bash
# Xiaomi MiMo-V2.6-Flash-MOPD on the user's DGX Spark cluster (queued by the user 2026-11-16; go-ahead 2026-11-22).
# Served by the Aurora SRE session behind the same LiteLLM gateway as Qwen3.8-Flash-Next; the endpoint and key live
# in ~/.config/bca/mimo-flash-mopd.env (+ the shared key file), not in the repo. Config (Aurora SRE, 2026-11-22):
# vLLM 0.31.0 (NGC 26.10) + Ray, TP=2 over two Sparks, checkpoint XiaomiMiMo/MiMo-V2.6-Flash-MOPD @ 5220c3f51306
# (official FP8, not re-quantised; 309B MoE, 15B active), MTP speculative decoding with 1 draft token, max-model-len
# 131072 (KV pool ~275k tokens), mimo reasoning parser; thinking on at the template default, checkpoint sampling
# (T 1.0, top_p 0.95). Acceptance check 11-22 (eval/audits/mimo_acceptance.py): reasoning only in
# reasoning_content, every chunk names the route. Token-budget mode (no wall-clock limit), 2 calls at once (the
# key's limit), the same chain and gate as Flash-Next. A stopped step exits 3 for review (re-run resumes).
# Parallelism per battery (user 2026-11-22 16:1x, key limit raised to 8): the binding limit is LiteLLM's 3600 s
# request timeout (a cut call is an infra error, retried, never scored), measured per-stream decode 38/28/20/13.5
# tok/s at 1/2/4/8 streams. Functions (budgets up to 49,152 tokens on round2/long) at 4 (~2,460 s worst case);
# hex functions (round1, 32,768) at 8 (~2,430 s); apps and hex programs (81,920) at 2 (~2,930 s). Scoring is by
# token budget, so concurrency does not change what is scored, only how fast the run goes.
cd /home/aharmon/BytecodeAgent; . eval/runs/chain-lib.sh; . ~/.config/bca/mimo-flash-mopd.env; T=20261122
M="--model vllm:MiMo-V2.6-Flash-MOPD@budget"
BCA_VLLM_SLOTS=4 step eval/runs/mimo-flash-mopd-budget-$T 224 --tasks all $M --jobs 4 --max-calls 900 || exit 3
BCA_VLLM_SLOTS=8 step eval/runs/hex-mimo-flash-mopd-budget-$T 16 --tasks round1 --paths hex $M --jobs 8 --max-calls 70 || exit 3
BCA_VLLM_SLOTS=2 step eval/runs/apps-mimo-flash-mopd-budget-$T 96 --tasks apps $M --jobs 2 --max-calls 400 || exit 3
n=$(gate eval/runs/hex-mimo-flash-mopd-budget-$T); echo "MiMo-V2.6-Flash-MOPD hex functions within four: $n/16"
if [ "$n" -ge 12 ]; then BCA_VLLM_SLOTS=2 step eval/runs/apps-hex-mimo-flash-mopd-budget-$T 16 --tasks apps --paths hex --samples 1 $M --jobs 2 --max-calls 70; else echo "gate not met"; fi
echo ALLDONE
