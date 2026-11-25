#!/usr/bin/env bash
# Spark 1 half of the MiMo-V2.6-Flash-MOPD TP=2 service (Ray head + vLLM API server).
# Derived 2026-11-22 from flash-next-vllm-run.sh (same foreground/exec shape, same QSFP
# preflights and NCCL pinning). Start mimo-ray-worker-run.sh on Spark 2 as well.
#
# ROUTING: served as `gym-eval` on $API_BIND:8110 (the proxy's `gym-eval` route)
# and as `MiMo-V2.6-Flash-MOPD` for a dedicated route.
#
# Model: XiaomiMiMo/MiMo-V2.6-Flash-MOPD @ 5220c3f5 -- official FP8, 309B MoE / 15B active,
# hybrid SWA (39) + global attention (9) layers, 5-layer MTP drafter (vLLM uses only the
# first). ~166 GiB of weights -> ~83 GiB/node at TP=2: TIGHT on 121.7 GiB GB10 nodes.
: "${HEAD_IP:?set HEAD_IP to the head node QSFP address}" "${WORKER_IP:?set WORKER_IP to the worker node QSFP address}"
set -euo pipefail

IMAGE=vllm-ray:26.10
MODELS=/opt/mimo/models
MODEL=/models/mimo-v2.6-flash-mopd
SELF=${HEAD_IP}
API_BIND="${API_BIND:-127.0.0.1}"   # bind where your proxy can reach it, not the LAN
PORT=8110

# Tunables (env overrides, no edit needed). Defaults MEASURED 2026-11-22 (bench/mimo-*.txt):
#   GPU_UTIL  default 0.80: weights 81.5 GiB/node; KV is then 8-9 GiB on Spark 1 but only
#             ~4.2 GiB on Spark 2 (cause: vLLM's profiler, see KV_GIB),
#             and the smaller node sets the pool. Spark 1 runs at ~105/121 GiB, under Ray's 95% OOM-kill threshold.
#   KV_GIB    default 6: explicit --kv-cache-memory per node (GiB), bypassing vLLM's profiler.
#             On this unified-memory box the profiler books any memory OTHER processes take
#             during load as "non-torch" model usage: 2026-11-22 Spark 2 was charged +4.7 GiB
#             (weights identical, 81.46 GiB) and every node got Spark 2's ~3.9 GiB of KV.
#             Real limit is Spark 1 (it also runs the proxy and other services, ~106 GiB used at 3.9 GiB KV) vs Ray's 95%
#             OOM kill (115.6 GiB). KV_GIB=0 falls back to GPU_UTIL profiling.
#             9 GiB (633,816 tokens) left Spark 1 at 113-114.7 GiB, 0.9 GiB from the kill line,
#             with the KV only ~5% used. 6 GiB (~422k tokens) covers the approved parallelism
#             (worst case 8 x ~35k = ~280k tokens) and returns ~3 GiB of margin.
#   MAX_LEN   default 131072 (native 1M). KV pool 275-297k tokens with MTP x1 = 2.1-2.26
#             full-length requests; the benchmark key allows 2 parallel.
#   MAX_SEQS  default 16 (vLLM default 256); we serve <= 8 concurrent.
#   SPEC      default 1 = MTP (vLLM uses only the first of MiMo's MTP layers). 0 disables.
#             no MTP 27.5 tok/s | MTP x1 40.4 | MTP x2 40.6 (2nd-position acceptance
#             only 48-61%, and it costs 35k KV tokens -> 2.00x full-length). x1 kept.
#   SPEC_TOKENS  draft tokens per step when SPEC=1 (default 1).
#   EAGER=1   disable CUDA graphs if capture fails.
# Not carried over from Flash-Next on purpose: --quantization modelopt (this is
# the official FP8 checkpoint; vLLM reads its quantization_config), --mamba-cache-mode
# (no Mamba/GDN layers), --kv-cache-dtype fp8 (head dims 192/128; left at auto until
# shown to work), --enable-expert-parallel (was a Flash-Next MTP requirement only).
GPU_UTIL="${GPU_UTIL:-0.80}"
MAX_SEQS="${MAX_SEQS:-16}"
MAX_LEN="${MAX_LEN:-131072}"
KV_GIB="${KV_GIB:-6}"
KV_FLAG=""
[ "$KV_GIB" != "0" ] && KV_FLAG="--kv-cache-memory $(( KV_GIB * 1024 * 1024 * 1024 ))"
SPEC_FLAG=""
SPEC_TOKENS="${SPEC_TOKENS:-1}"
[ "${SPEC:-1}" = "1" ] && SPEC_FLAG="--speculative-config '{\"method\":\"mtp\",\"num_speculative_tokens\":${SPEC_TOKENS}}'"
EXTRA=""
[ "${EAGER:-0}" = "1" ] && EXTRA="--enforce-eager"

[ -f "$MODELS/mimo-v2.6-flash-mopd/config.json" ] || {
  echo "FATAL: weights missing at $MODELS/mimo-v2.6-flash-mopd" >&2; exit 1; }

ip -4 addr show | grep -qF "inet ${HEAD_IP}/" || {
  echo "FATAL: ${HEAD_IP} absent -- QSFP link not configured yet" >&2; exit 1; }
# Jumbo path check: the 2026-10-30 reboot silently reverted both ends to MTU
# 1500. Fixed persistently 2026-11-16 (/etc/netplan/99-zz-qsfp-mtu.yaml on both
# Sparks); keep failing closed in case it regresses.
ping -c1 -W3 -M do -s 8972 ${WORKER_IP} >/dev/null 2>&1 || {
  echo "FATAL: jumbo path to Spark 2 broken (MTU regressed?)" >&2; exit 1; }

docker rm -f mimo-vllm >/dev/null 2>&1 || true
# rm -f returns while a --rm removal is still in flight; wait so docker run doesn't hit a name conflict.
for _ in $(seq 1 30); do docker inspect mimo-vllm >/dev/null 2>&1 || break; sleep 1; done

exec docker run --rm --name mimo-vllm \
  --runtime nvidia --gpus all \
  --network host --ipc host --shm-size 16g \
  --device /dev/infiniband \
  --cap-add IPC_LOCK \
  -v "$MODELS":/models:ro \
  -e NCCL_SOCKET_IFNAME=enp1s0f0np0 \
  -e GLOO_SOCKET_IFNAME=enp1s0f0np0 \
  `# NCCL_SOCKET_IFNAME only pins the OOB socket. First launch 2026-11-16 showed
   # NET/IB using BOTH rocep1s0f0 (link 1, MTU 9000) and roceP2p1s0f0 (link 2,
   # MTU 1500, documented as must-not-carry-NCCL). Pin the HCA explicitly.` \
  -e NCCL_IB_HCA==rocep1s0f0 \
  -e VLLM_HOST_IP="$SELF" \
  -e NCCL_DEBUG=INFO \
  -e VLLM_USE_DEEP_GEMM=0 \
  --entrypoint bash \
  "$IMAGE" -c "
    set -e
    ray start --head --node-ip-address=${SELF} --port=6379 --num-gpus 1
    for i in \$(seq 1 90); do
      ray status 2>/dev/null | grep -qE '/2\.0 GPU' && break
      sleep 2
    done
    ray status 2>/dev/null | grep -qE '/2\.0 GPU' || {
      echo 'FATAL: Spark 2 Ray worker never registered; refusing to start vLLM' >&2
      exit 1; }
    echo 'Ray cluster has 2 GPUs; starting vLLM'
    exec vllm serve '${MODEL}' \
      --served-model-name gym-eval MiMo-V2.6-Flash-MOPD \
      --tensor-parallel-size 2 \
      --distributed-executor-backend ray \
      --trust-remote-code \
      --max-model-len ${MAX_LEN} \
      --gpu-memory-utilization ${GPU_UTIL} ${KV_FLAG} \
      --max-num-seqs ${MAX_SEQS} \
      --enable-prefix-caching \
      --reasoning-parser mimo \
      ${SPEC_FLAG} \
      --enable-auto-tool-choice --tool-call-parser mimo \
      --host ${API_BIND} --port ${PORT} ${EXTRA}
  "
