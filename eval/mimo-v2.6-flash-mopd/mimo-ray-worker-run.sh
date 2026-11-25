#!/usr/bin/env bash
# Spark 2 half of the MiMo-V2.6-Flash-MOPD TP=2 service (Ray worker), 2026-11-22.
# Derived from flash-next-ray-worker-run.sh; only the model check and container name differ.
# Runs in the foreground (--block). Written 2026-11-16.
: "${HEAD_IP:?set HEAD_IP to the head node QSFP address}" "${WORKER_IP:?set WORKER_IP to the worker node QSFP address}"
set -euo pipefail

IMAGE=vllm-ray:26.10     # MUST match the head's image/Ray version
MODELS=/opt/mimo/models
HEAD=${HEAD_IP}
SELF=${WORKER_IP}

ip -4 addr show | grep -qF "inet ${WORKER_IP}/" || {
  echo "FATAL: ${WORKER_IP} absent -- QSFP link not configured yet" >&2; exit 1; }
[ -f "$MODELS/mimo-v2.6-flash-mopd/config.json" ] || {
  echo "FATAL: weights not synced to Spark 2 yet" >&2; exit 1; }

docker rm -f mimo-ray-worker >/dev/null 2>&1 || true
# rm -f returns while a --rm removal is still in flight; wait so docker run doesn't hit a name conflict.
for _ in $(seq 1 30); do docker inspect mimo-ray-worker >/dev/null 2>&1 || break; sleep 1; done

# VLLM_USE_DEEP_GEMM=0 must be set here too: Ray workers inherit this
# container's env, not the head's.
exec docker run --rm --name mimo-ray-worker \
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
  "$IMAGE" -c "exec ray start --address=${HEAD}:6379 --node-ip-address=${SELF} --num-gpus 1 --block"
