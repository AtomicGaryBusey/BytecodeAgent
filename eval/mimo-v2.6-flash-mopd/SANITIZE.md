# Sanitised for publication (2026-11-25)

This folder was generalised before it was committed. The serving host's own values were replaced:

| What | Where | Now |
|---|---|---|
| Home-directory paths (models, venv, scripts, logs) | `download-mimo.sh`, both run scripts, both systemd units | `/opt/mimo/...` |
| Service user and group | both systemd units | `mimo` |
| The two nodes' QSFP link addresses | run scripts (including the preflight address checks), download script, `bench/concurrency-bench.py` | `HEAD_IP` / `WORKER_IP`, required environment variables, supplied to the units through `EnvironmentFile=/opt/mimo/mimo.env` (see `mimo.env.example`) |
| The API bind address | head run script, head unit comment, both benchmarks | `API_BIND` (default 127.0.0.1); the benchmarks take `BENCH_URL` |
| Image tag | run scripts | `vllm-ray:26.10` |
| `Conflicts=` on units not in this repo | both systemd units | only the sibling `flash-next-*` units |
| A description of the head node's other services | head run script comment | "the proxy and other services" |

Kept on purpose: the NIC and RDMA device names (the standard DGX Spark ConnectX-7 names), port 8110, the `gym-eval`
route alias, and the measured memory figures.

Not present, and keep it that way: the proxy hostname, API keys or key aliases, Tailscale names, the operator's
email, private addresses, host names and internal issue numbers. The scripts ran as served with the original values;
with the placeholders they need `HEAD_IP`, `WORKER_IP` and (optionally) `API_BIND` set.

Licences: the scripts are ours. The model is MIT-licensed (per its Hugging Face card). This folder ships no
weights, only the pinned download script.
