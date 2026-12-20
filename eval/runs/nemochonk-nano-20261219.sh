#!/bin/bash
# Mistral 5 Nano Preview ("NemoChonk", mistralai/NemoChonk-Nano-95B-A7B-Preview@734979ee, MXFP4) on the Aurora DGX
# Spark cluster, route `nemochonk-nano` (user 2026-12-18: "Yes, after the API run"; key grant 2026-12-19). A third
# Nano row beside the Mistral API and Vibe rows. EXPERIMENTAL serving per Aurora SRE: NemoChonk vLLM fork with a local
# GB10 patch, --moe-backend humming; final config (all-clear 2026-12-19): TP=2 over both Sparks (Ray), MTP x2, image
# 16916ca8-r2-ray; not quality-validated. Tool-free, token-budget mode as for the
# other cluster models; no sampling fields and no effort (template default `high`; chat_template_kwargs would 400).
# Endpoint, key and declared version/context live in ~/.config/bca/nemochonk-nano.env, not in the repo.
# Probe audit: eval/audits/nemochonk-nano-20261219/. Any stop exits 3 for review (re-run resumes).
cd /home/aharmon/BytecodeAgent; . eval/runs/chain-lib.sh; . ~/.config/bca/nemochonk-nano.env; T=20261219
M="--model vllm:nemochonk-nano@budget"; D=nemochonk-nano-budget-$T
BCA_VLLM_SLOTS=4 step eval/runs/smoke-$D 6 --tasks sum_to $M --jobs 4 --max-calls 12 || exit 3
ok=$(gate eval/runs/smoke-$D); echo "NemoChonk Nano smoke within four: $ok/6"; [ "$ok" -ge 4 ] || { echo "smoke failed"; exit 3; }
BCA_VLLM_SLOTS=4 step eval/runs/$D 224 --tasks all $M --jobs 4 --max-calls 900 || exit 3
BCA_VLLM_SLOTS=8 step eval/runs/hex-$D 16 --tasks round1 --paths hex $M --jobs 8 --max-calls 70 || exit 3
BCA_VLLM_SLOTS=2 step eval/runs/apps-$D 96 --tasks apps $M --jobs 2 --max-calls 400 || exit 3
n=$(gate eval/runs/hex-$D); echo "NemoChonk Nano hex functions within four: $n/16"
if [ "$n" -ge 12 ]; then BCA_VLLM_SLOTS=2 step eval/runs/apps-hex-$D 16 --tasks apps --paths hex --samples 1 $M --jobs 2 --max-calls 70; else echo "gate not met"; fi
echo ALLDONE
