# MiMo-V2.6-Flash-MOPD on two DGX Sparks (TP=2 + MTP x1)

How the MiMo-V2.6-Flash-MOPD row was served for the BytecodeAgent eval (2026-11-22 to
2026-11-25): the server, its speed, and the DGX Spark-specific lessons, several of which
apply to any large model on these machines. The image, network setup and proxy fixes are the
same as for Qwen3.8-Flash-Next and live in `../qwen3.8-flash-next/` (Dockerfile, netplan).

**Measured 2026-11-22** (`bench/`, temperature 0, thinking off):

| Config | Single-stream decode | Concurrency 2, aggregate | Per stream | KV pool (131k requests) |
|---|---|---|---|---|
| No MTP | 27.5 tok/s | 43.2 | — | 334,655 tokens (2.55x) |
| **MTP x1 (served)** | **40.4** | **58.9** | **30.6** | 296,550 tokens (2.26x), profiled |
| MTP x2 | 40.6 | 59.3 | — | 261,539 tokens (2.00x) |

Throughput vs parallel streams, served config (`bench/mimo-kv9-concurrency.txt`, ~8k-token
prompts, 1024-token outputs):

| Streams | 1 | 2 | 4 | 8 |
|---|---|---|---|---|
| Aggregate tok/s | 33.3 | 49.0 | 66.3 | 86.6 |
| Per stream tok/s | 38.0 | 28.4 | 19.8 | 13.5 |

MTP position-1 acceptance ~90%. TTFT ~0.25 s on short prompts, ~3.8 s on 8k-token prompts.
GPU clocks were capped (`nvidia-smi -lgc 300,2000`) on both nodes for all runs, as for Flash-Next.

**The full eval run** (functions 224/224, hex functions 16/16, apps 96/96, hex programs 16/16)
finished on 2026-11-25: 711 scored attempts on the client side (functions 469, hex functions
32, apps 159, hex programs 51) plus a 5-call smoke check. vLLM's own counters, which reset at
each server restart, cover the last restart (2026-11-22 ~16:33 PST) to the end: 687 requests
finished, 129 of them over 32 minutes, with 0 aborts or engine errors and no proxy timeouts.

## What the eval talked to

- An OpenAI-compatible chat completions endpoint behind a LiteLLM proxy. Model id
  `MiMo-V2.6-Flash-MOPD`; vLLM also serves the alias `gym-eval`. Direct to vLLM, streamed
  chunks carry `"model":"gym-eval"` (the first served name) whichever name was requested; the
  proxy rewrites it to the requested route. The proxy URL and key are not in this repo.
- Thinking on by default; off with `chat_template_kwargs: {"enable_thinking": false}`.
  Reasoning parser `mimo`: reasoning arrives in `reasoning_content`, `content` holds only the
  answer. Tool parser `mimo` returns proper `tool_calls`.
- Sampling: the checkpoint's generation_config (temperature 1.0, top_p 0.95). No override.
- max-model-len 131072 (native is 1M). Proxy `--request_timeout` 3600 s (an idle timeout for
  streams, see "Parallelism" below). Parallelism per battery.

## Model

- `XiaomiMiMo/MiMo-V2.6-Flash-MOPD` @ `5220c3f513065a0426be5e094571cbed0983386e`, the official
  FP8 (e4m3, block-quantised) checkpoint, `MiMoV2ForCausalLM`. 309B MoE / 15B active, 48 layers
  (39 sliding-window 128-token + 9 global attention), 256 experts with 8 active, 3 MTP layers
  (vLLM 0.31 uses only the first). 81.46 GiB of weights per node at TP=2.
- `download-mimo.sh` fetches the pinned revision (the whole repo, including `dflash/` and
  `audio_tokenizer/`, 177,741,180,432 safetensors bytes), checks the exact byte count, and
  rsyncs to the second node.
- Why FP8 across two nodes: there is no smaller official build, and ~166 GiB does not fit in
  one 128 GB Spark.

## Required customizations (each was a failure or a near-miss without it)

| # | What | Where | Without it |
|---|---|---|---|
| 1 | Image, QSFP MTU 9000, `NCCL_IB_HCA==rocep1s0f0`, `VLLM_USE_DEEP_GEMM=0` | `../qwen3.8-flash-next/` (#1-3, #8 there) | Same failures as Flash-Next. vLLM 0.31 (NVIDIA 26.10) registers `MiMoV2ForCausalLM` natively. |
| 2 | **Explicit `--kv-cache-memory`** (`KV_GIB=6`, per node) | head run script | vLLM's profiler measures "non-torch" memory as the change in *system-wide* free memory during load. On unified memory that includes whatever other processes allocate meanwhile: one node was charged +4.7 GiB with identical weights, and the pool, sized to the worst node, varied 3.9-4.75 GiB run to run. Explicit sizing is deterministic and also skips ~8 min of profiling. |
| 3 | **KV_GIB 6, not 9** | head run script | At 9 GiB the head node (which also runs the proxy and other services) peaked at 114.7 GiB, 0.9 GiB from Ray's memory monitor, which kills workers at 95% used (115.6 GiB of 121.7). KV was only ~5% used. 6 GiB = 422,544 tokens = 3.22 full 131k requests. |
| 4 | MTP x1 | run script default `SPEC=1 SPEC_TOKENS=1` | +47% decode. x2 adds nothing (position-2 acceptance 48-61%) and costs 35k KV tokens. Unlike Flash-Next, no expert parallelism is needed. |
| 5 | `--reasoning-parser mimo --tool-call-parser mimo --trust-remote-code` | run script | Reasoning leaks into `content`; tool calls arrive as text. |
| 6 | Wait for the old container to be gone after `docker rm -f` | both run scripts | `docker rm -f` returns while a `--rm` removal is still in flight, so a quick systemd restart hit "container name already in use". |

Deliberately NOT carried over from Flash-Next: `--quantization modelopt` (vLLM reads the
checkpoint's own quantization_config), `--mamba-cache-mode` (no Mamba layers),
`--kv-cache-dtype fp8` (head dims 192/128, untested), `--enable-expert-parallel`.

## Memory on the head node: what to watch

- Ray's monitor computes used memory as MemTotal - MemAvailable, so page cache does not
  count but everything else on the host does. Watch `free -b` on the head, not just vLLM.
- **Swap-in looks like a leak.** At 4 parallel streams the head climbed from ~109 to
  114.1 GiB. The proxy container appeared to grow from 0.3 to 3.1 GiB, but restarting it freed
  only 0.4 GiB: its 4 workers need ~2.8 GiB normally, and had looked small only because they
  were swapped out (7.6 GiB of swap in use on the host). Under load, swapped-out services page
  back in. It settled at ~109 GiB. Before you blame a leak, check `memory.swap.current` per
  cgroup.
- Memory does not grow with stream count: KV is preallocated. Peak used was 111.8-111.9 GiB
  from 1 to 8 streams at 9 GiB KV.
- Arm an alert below the kill line (we used 114-115 GiB, checked every 10-15 s) for any long run.

## Parallelism and the proxy timeout

**The 3600 s proxy timeout does not cap a streamed call's length.** LiteLLM passes
`--request_timeout` to httpx as `Timeout(3600)`, which sets the connect, read, write and pool
timeouts separately: the read timeout applies to each wait for the next chunk, not to the whole
response. A streamed call keeps sending chunks, so it is cut only if it goes 3600 s without one.
(A non-streamed call waits for the whole body in one read, so for it the timeout does act as a
total.) Measured on the client: hex programs at 2 parallel had a median call of 3,673 s, the 8
longest ran 3,960-4,048 s, and one first text arrived at 3,734 s, with no call cut.

The parallelism was chosen as if the timeout were a total, which kept every call well inside it:

| Output budget | Would need per stream (3600 s total) | Max streams (from the table above) |
|---|---|---|
| 81,920 tokens (apps, hex programs) | 22.8 tok/s | 2 |
| 49,152 tokens | 13.7 tok/s | 4 |
| 32,768 tokens | 9.1 tok/s | 8 |

Since scoring is by token budget, not wall time, more parallelism would not have changed the
scores. For streamed calls the real limits are KV capacity (3.2 full 131k requests at 6 GiB) and
how long you are willing to wait. Per-stream rates in the table are for short contexts; decode
slows as a long thinking output grows. The run used functions at 2 (at 4 after a server
restart on 2026-11-22), hex functions at 4, and apps and hex programs at 2. Note: the eval
harness caps its own worker pool at `min(--jobs, 4)`, so `--jobs 8` gives 4.

## Downloading: disable hf-xet for big pulls

On 2026-11-22 hf-xet 1.6.0's adaptive concurrency fell from 64 to 1 ("connection struggling"
while it reported a 1.000 success ratio) during an unrelated large copy on the same host, and
stayed there for ~5 h at ~3 MB/s; after a restart it stalled outright. With
`HF_HUB_DISABLE_XET=1` (plain HTTPS + hf_transfer) the remaining 80 GB took 32 min.
`download-mimo.sh` sets it. Put a stall check on any multi-hour download from the start.

## Serving layout

| Node | Script | systemd unit | Role |
|---|---|---|---|
| head | `mimo-vllm-run.sh` | `systemd/mimo-vllm.service` | Ray head + vLLM API |
| worker | `mimo-ray-worker-run.sh` | `systemd/mimo-ray-worker.service` | Ray worker |

- Units set only site addresses (`EnvironmentFile=`, see `mimo.env.example`), so the run
  script's defaults are the config. One-off overrides: `KV_GIB` (0 = profile), `GPU_UTIL`,
  `MAX_LEN`, `MAX_SEQS`, `SPEC` (0 = no MTP), `SPEC_TOKENS`, `EAGER`.
- Restart policy as for Flash-Next: `StartLimitIntervalSec=0`, RestartSec 60 (head) / 15
  (worker). The head waits 180 s for 2 GPUs, then exits and retries.
- Cold start ~5 min with explicit KV (weights 80-145 s, then graph capture); ~13 min with
  `KV_GIB=0`.
- Verify in the vLLM log: `'speculative_config': {'method': 'mtp', 'num_speculative_tokens': 1}`,
  `kv_cache_memory_bytes': 6442450944`, `GPU KV cache size: 422,544 tokens`, and NCCL
  `NET/IB : Using [0]rocep1s0f0` on both nodes.
- **Before restarting a served model**, check `vllm:num_requests_running` on `/metrics` and
  tell the eval operator: one unannounced restart cut 2 in-flight calls (they were re-run,
  not scored).

## Benchmarks

- `bench/decode-bench.py LABEL`: single-stream and concurrency-2 decode, fixed prompts.
- `bench/concurrency-bench.py LABEL [levels] [max_tokens]`: aggregate and per-stream rates at
  1/2/4/8 streams with distinct ~8k-token prompts (defeats prefix caching), sampling peak used
  memory on the head and, if `WORKER_IP` is set, on the worker over ssh. `BENCH_URL`, `MODEL`
  and `TEMP` are environment overrides.

## Not tried

- The repo's `dflash/` drafter (shipped in the checkpoint). MTP x1 was already fast enough.
- FP8 KV cache and a tuned fused-MoE config for GB10 (vLLM uses its default MoE config).

Site-specific values (paths, addresses, hostnames) are listed in `SANITIZE.md`.
