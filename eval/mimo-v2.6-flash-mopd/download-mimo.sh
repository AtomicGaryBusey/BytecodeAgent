#!/usr/bin/env bash
# XiaomiMiMo/MiMo-V2.6-Flash-MOPD (official FP8, 309B MoE / 15B active) for TP=2 across both Sparks.
# Revision PINNED (huggingface_hub verifies LFS sha256 against a fixed commit). Started 2026-11-22.
# Full repo, including dflash/ (drafter) and audio_tokenizer/, so the copy archived to the
# SMB share later is the complete build.
: "${HEAD_IP:?set HEAD_IP to the head node QSFP address}" "${WORKER_IP:?set WORKER_IP to the worker node QSFP address}"
set -euo pipefail
VENV=/opt/mimo/.venv/bin/python
DEST=/opt/mimo/models/mimo-v2.6-flash-mopd
REV=5220c3f513065a0426be5e094571cbed0983386e
EXPECT=177741180432   # total bytes of all *.safetensors at $REV
export HF_HUB_ENABLE_HF_TRANSFER=1
# hf-xet 1.6.0 stalled twice on 2026-11-22: its concurrency controller dropped to 1
# (reporting "connection struggling" at success ratio 1.000) for ~5 h, and after a restart
# it stopped issuing requests mid-shard. Plain HTTPS + hf_transfer instead.
export HF_HUB_DISABLE_XET=1
mkdir -p "$DEST"
echo "=== download start $(date -u +%FT%TZ) ==="
DEST="$DEST" REV="$REV" "$VENV" -I - <<'PY'
import os
from huggingface_hub import snapshot_download
print("SNAPSHOT:", snapshot_download(repo_id="XiaomiMiMo/MiMo-V2.6-Flash-MOPD",
      revision=os.environ["REV"], local_dir=os.environ["DEST"], max_workers=4))
PY
bytes=$(find "$DEST" -type f -name '*.safetensors' -not -path '*/.cache/*' -printf '%s\n' | awk '{s+=$1} END{print s+0}')
echo "safetensors bytes: $bytes (expect $EXPECT)"
[ "$bytes" = "$EXPECT" ] || { echo "FATAL: size mismatch -- incomplete download"; exit 1; }
echo "=== rsync to Spark 2 $(date -u +%FT%TZ) ==="
ssh ${WORKER_IP} "mkdir -p $DEST"
rsync -a --info=progress2 --exclude .cache "$DEST/" "${WORKER_IP}:$DEST/"
echo "=== done $(date -u +%FT%TZ) ==="
