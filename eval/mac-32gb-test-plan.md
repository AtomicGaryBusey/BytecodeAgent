# Test plan: the best model that fits a 32 GB Mac (2026-11-30)

**User decisions, 2026-11-30:** (1) a 128 GB M5 Max Mac is available for the Mac stages, with a 32 GB machine
emulated by capping GPU memory; (2) Qwen3.8-27B is in (off the backlog for this study); (3) the screens run on the
Aurora cluster, not this machine, arranged directly with Aurora SRE (asked 11-30); (4) the memory rule: the stock
32 GB default cap, ~21 GB (approved 11-30; exact figure to be read on a real 32 GB Mac); (5) the M5 Max is reached
only through the user, who serves each model with Bionic's local server; Mac steps are sent to the user as exact
instructions.

The question (user, 2026-11-30): what is the best model that runs on a macOS machine with 32 GB of unified memory in
total? This is a new dimension: the existing local rows run on a 128 GB DGX Spark or a two-Spark cluster, so none of
them answers it. Nothing here starts without the user's go-ahead.

## 1. What "fits" means

A model fits only if its **weights, KV cache for the context the benchmark needs, and runtime buffers** all sit
inside the GPU memory macOS will give it, with macOS and a normal desktop still running.

- **GPU budget (approved by the user 11-30).** One explicit cap for every model, set on the
  128 GB M5 Max with `iogpu.wired_limit_mb`: the default cap a stock 32 GB Mac gives the GPU (about two-thirds of
  memory, ~21 GB; the exact figure to be read from a stock 32 GB Mac or Apple's documentation, not assumed). It
  works on a managed work Mac and at home alike, with no sudo. A 24 GB raised-cap figure is noted only for models
  that miss the main cap narrowly. The M5 Max is far faster than a 32 GB Mac's chip, so its tokens/s are reported
  as an upper bound, not as a 32 GB Mac's speed.
- **Background.** macOS caps the GPU working set below total memory (Metal's `recommendedMaxWorkingSetSize`). The cap
  can be raised with an undocumented sysctl (`iogpu.wired_limit_mb`, commonly 24,576 on 32 GB), but that needs sudo,
  resets at reboot, and is unlikely to be allowed on a managed work Mac. **Primary rule: the default cap, measured on
  the real Mac, one figure for every model** (expected about 21-22 GB; to be measured). A raised-cap tier (24 GB) is
  optional and reported apart.
- **Context is the binding part.** The token budgets are per call: round1 32,768, round2 and long 49,152,
  adversarial 24,576, apps 81,920 output tokens. For a 27-31B dense model at 4 bits (16-19 GB of weights), the KV
  cache for 50-90k tokens at 16-bit can be as large as the weights, so many models fit by weights but not by
  context. Models with small KV (sliding-window or hybrid attention, few KV heads) gain here, and that is a real
  property of running on such a Mac, so it counts.
- **Uniform rule, no per-model tuning:** every model gets the same memory cap and the same KV-cache type (16-bit;
  8-bit as one uniform alternative if almost nothing fits). Its context is then the largest that fits, measured, not
  chosen. Where context < prompt + battery budget, the call's budget is cut to what fits, recorded, and scored as-is.
- **Quantisation is the point here, not a speed trick:** weights are 4-bit (Q4_K_M GGUF) unless the publisher ships
  an official low-bit build (gpt-oss's native MXFP4; QAT builds where they exist), or an 8-bit build fits whole.

## 2. Short list (sizes at Q4_K_M, about 0.6 GB per billion parameters; to be checked at Stage 0)

| # | Model | Shape | Weights | Why it is on the list |
|---|---|---|---|---|
| 1 | **Qwen3.8-27B** | 27B dense, hybrid (16 of 64 layers full attention) | 19.4 GB (ggml-org Q4_K_M; KV ~64 KB/token) | Most-cited 32 GB pick in current guides. In by the user's decision 11-30. |
| 2 | **Meta Muse Glimmer 30B** | 29.8B dense | ~18 GB | We have BF16 (93/224) and FP8 (90/224) rows: measures exactly what 4-bit and a 32 GB context cap cost. |
| 3 | **Gemma 4 26B A4B** | 25.2B MoE, 3.8B active | ~15 GB | Fast (MoE), Apache 2.0, 256K context; not yet tested anywhere here. |
| 4 | **Gemma 4 31B** | 31B dense | ~19 GB | Google's quality-first size; tight at 4 bits once context is added. |
| 5 | **Qwen3.6-35B-A3B** | 35B MoE, 3B active, hybrid (10 of 40 full) | 20.5 GB (ggml-org Q4_K_M; KV ~20 KB/token) | Second most-cited pick and fast; very tight under a ~22 GB cap. Our 8% row was Ollama Q8 under the old wall-clock rule, so it deserves a token-budget retest. |
| 6 | **Devstral Small 2** | 24B dense | ~14 GB | Mistral's coding model; leaves the most room for context. |
| 7 | **gpt-oss-20b** | 21B MoE, native MXFP4 | 12.1 GB (ggml-org; KV ~24 KB/token) | No quantisation loss (ships 4-bit); fits easily. |
| 8 | **ServiceNow Apriel-1.6-15B-Thinker** | 15B dense | ~16 GB at 8 bits | Wanted subject; BF16 row exists (44/224), so this measures quantisation loss again. |

Optional ninth: **Nemotron 3 Nano** (30B MoE, about 3B active) if a slot opens. Out: Qwen3.8-Flash-Next (125B) and
MiMo (309B) cannot fit; Kolibri-1 and the 2026-11 releases with unknown sizes (Mellum 2.1, Inkling 2 Mini) only once
their sizes are confirmed.

## 3. Stages

**Stage 0: fit check on the M5 Max under the cap (hours, no scoring).** For each model, load the 4-bit GGUF under the cap and record weights,
KV bytes per token, the largest context that fits, and tokens/s. Drop any model that cannot hold even round1's
context (32,768 + prompt). This needs nothing new beyond llama.cpp.

**Stage 1: screen on the Aurora cluster (days).** Run the same GGUF files under llama.cpp (llama-server) on the Sparks, one model per Spark, with the context
fixed to the Stage 0 figure, so scores match what the Mac would produce (same weights and context; the kernels
differ, so results are close, not bit-identical). The Spark is much faster than a 32 GB Mac and runs unattended.
Batteries: round1 + round2 (110 cells), as the earlier local screens, with the same zero-tool contract, prompts,
four attempts and token-budget rule. Keep the top three.

**Stage 2: full set for the top three (cluster).** Functions (224), hex functions (16), apps (96), and hex programs if
hex functions reach >= 12/16 within four, the same chain and gate as every local row.

**Stage 3: confirm on the M5 Max under the 32 GB cap (the winner, plus the runner-up if close).** Run round1 (48 cells) through
the same build on the Mac to show the Spark scores transfer (and say so if they do not), and record peak memory,
memory pressure, swap and tokens/s with a normal desktop open. Optionally time an MLX build of the same model for
speed only (it is a different quantisation, so it does not change the score).

## 4. What is reported

A separate table, "Fits a 32 GB Mac", never mixed into the main local table: each model's score under the 32 GB
configuration, its context, peak memory and Mac tokens/s. Where a full-precision row exists (Glimmer, Apriel), the
quantisation-plus-context cost is stated with a significance test. "Best" = the most functions passed within four
under the cap, with first attempt and apps as the tie-breakers, and Mac speed reported alongside but not scored.

## 5. Work needed before Stage 1

- DONE 11-30: the `llamacpp:<alias>@budget` route (bca/liveeval/vendor_llamacpp.py, a VllmSubject variant;
  tests/test_liveeval_vendor_llamacpp.py). Audited build b12774 (llama.cpp v1.1.0, commit 17152752); per-slot
  context from /props; a call that fills the context before its budget scores as reaching the budget, with the cut
  noted; settings BCA_LLAMACPP_* (URL, KEY_FILE, SLOTS, DECLARED_VERSION, DECLARED_MAX_MODEL_LEN).
- Serving on the cluster: Aurora SRE (asked 11-30): pinned llama-server build, per-model named routes, -c = slots x
  the Mac context (llama-server splits -c across slots), GGUF source and hash recorded.
- Access to the M5 Max for Stages 0 and 3 (how it is reached is still to be arranged).

## 6. Time and cost

No API spend; local electricity only. Rough Spark time per model at 4 bits: MoE models (3-4B active) about a day
for the 110-cell screen; 24-31B dense models two to four days. The whole plan is about 2-3 weeks of Spark time if
run one model at a time, less if the cluster takes some of it.

Sources for sizes and community picks (secondary, to be checked against model cards at Stage 0): Rapid-MLX
(github.com/raullenchai/Rapid-MLX), LLMCheck (llmcheck.net), hashnode's local-coding guide, Google's Gemma 4 model
card (ai.google.dev/gemma/docs/core/model_card_4), and the Qwen3.8-Flash-Next model card on Hugging Face.
