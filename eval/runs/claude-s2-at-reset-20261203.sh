#!/bin/bash
# At the 15:00 weekly reset (user 2026-12-03 14:4x): stop the Opus 4.8 + Sonnet 5.5 second sample (it was approved only
# for the expiring usage, "until 15:00"), then finish Fable 5.2's and Mythos 5.2's second sample on the new week's
# usage ("Finish after 15:00"). Stops by run dir through eval/stop.py, never by pattern.
cd /home/aharmon/BytecodeAgent
now=$(date +%s); t=$(date -d 'today 15:00:30' +%s); [ $t -gt $now ] && sleep $((t-now))
echo "$(date +%T) stopping apps-hex-claude-s2b-20261203"; .venv/bin/python eval/stop.py --run apps-hex-claude-s2b-20261203
sleep 20
echo "$(date +%T) resuming apps-hex-claude-s2-20261203 (Fable 5.2 + Mythos 5.2)"; eval/runs/apps-hex-claude-s2-20261203.sh
echo "ALLDONE $(date '+%m-%d %T')"
