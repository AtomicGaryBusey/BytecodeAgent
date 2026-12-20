#!/bin/bash
# 32 GB Mac study (eval/mac-32gb-test-plan.md), Stage 1 screen: gpt-oss-20b, ggml-org MXFP4 GGUF @ 41e8a94, on llama.cpp
# v1.1.0 (b12774, commit 17152752) on the Aurora cluster, 131072-token context per slot, 4 slots, token-budget mode.
# User approved 2026-11-30 20:13. Smoke check (5 cells), then round1 + round2 (110 cells). Route settings in ~/.config/bca.
cd /home/aharmon/BytecodeAgent; . eval/runs/chain-lib.sh; . ~/.config/bca/gpt-oss-20b-llamacpp.env; T=20261130
M="--model llamacpp:gpt-oss-20b-mxfp4@budget"; D=mac32-gpt-oss-20b-$T
step eval/runs/smoke-$D 5 --tasks sum_to,gcd,popcount,fib,bmax --paths stream --isas x86_64 $M --jobs 4 --max-calls 20 || exit 3
step eval/runs/$D 110 --tasks round1,round2 $M --jobs 4 --max-calls 440 || exit 3
echo "ALLDONE $(date '+%m-%d %T')"
