#!/bin/bash
# A second, independent sample of the 16 hex programs for the top Claude rows (user 2026-12-03 14:2x: burn the
# week's last 23% of Claude-plan usage before it expires at ~15:00; no new Claude models exist: claude-mythos-5 is
# 404, and every other model the CLI knows already has a full row). Same command as the first samples
# (apps-hex-claude-20261001, apps-hex-fable52-mythos-20261110), in a new run dir so those stay untouched. Pinned
# Claude Code 2.1.323, each model's CLI default effort. Stopped at plan expiry; a partial sample is reported as such.
cd /home/aharmon/BytecodeAgent
.venv/bin/python -m bca.liveeval run --run-dir eval/runs/apps-hex-claude-s2-20261203 --tasks apps --paths hex --samples 1 \
  --subjects claude-opus-5-5,claude-fable-5-2,claude-mythos-5-2 --jobs 2 --max-calls 200 >> eval/runs/apps-hex-claude-s2-20261203.out 2>&1
echo "exit $? $(date '+%m-%d %T')"
