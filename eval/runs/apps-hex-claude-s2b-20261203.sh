#!/bin/bash
# Second hex-program sample, part 2 (user 2026-12-03 14:3x): Fable 5.2 and Mythos 5.2 hit the separate Fable model
# limit (resets 15:00), so the rest of the expiring weekly usage goes to the next two strongest non-Fable rows, Opus 4.8
# and Sonnet 5.5 (first samples in apps-hex-claude-20261001). Same command; pinned Claude Code 2.1.323; CLI default
# effort. Stopped at the 15:00 reset; a partial sample is reported as such.
# 15:1x: the user chose to finish the last 5 tests (3 Opus 4.8, 2 Sonnet 5.5) on the new week's usage; resumed in place.
cd /home/aharmon/BytecodeAgent
.venv/bin/python -m bca.liveeval run --run-dir eval/runs/apps-hex-claude-s2b-20261203 --tasks apps --paths hex --samples 1 \
  --subjects claude-opus-4-8,claude-sonnet-5-5 --jobs 4 --max-calls 140 >> eval/runs/apps-hex-claude-s2b-20261203.out 2>&1
echo "exit $? $(date '+%m-%d %T')"
