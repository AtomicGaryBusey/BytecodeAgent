# Live-model eval: the app battery (whole programs in machine code)

> **Account caveat.** The Claude account is enrolled in Anthropic's **Cyber Verification Program** and the
> ChatGPT account in OpenAI's **Daybreak** (Blue tier); both relax cyber safeguards, so treat the Claude rows and
> the Codex Daybreak Blue rows as upper bounds for ordinary accounts (the other Codex models ran without Daybreak switched on). Plans: Claude Ultra (formerly Max 20x), ChatGPT Plus (the Codex app runs up to 2026-10-04; GPT-6 Sol's of 2026-11-10 and the five Codex models of 2026-11-11 ran on Pro 100), SuperGrok, Kimi Allegretto, GitHub Copilot Pro. Method and
> fairness contract: [cross-vendor-methodology.md](cross-vendor-methodology.md); design and decisions:
> [design-app-battery.md](design-app-battery.md).

The function batteries ask for one function of at most ~250 instructions. This battery asks whether a model can
write a **whole program** in machine code: `_start`, every function, every table and string, the system calls,
all consistent across 80 to ~1,500 instructions.

## The battery

- **What the model writes:** one complete static Linux program for x86-64 (GNU as, Intel syntax) or AArch64,
  with **no libc and no helper code**. Allowed system calls: `read`, `write`, `exit`/`exit_group`; memory is a
  fixed zero-initialised `.bss` (size stated per task) plus a 1 MiB stack. Entry state is the kernel's
  (sp aligned, argc = 0, registers zero); input arrives on stdin.
- **Eight tasks**, roughly by size (reference sizes ~80 to ~1,500 instructions):

  | Task | What it does |
  |---|---|
  | `wc` | count lines, words, bytes; print `L W B` |
  | `rev_lines` | print each input line reversed (lines split across read boundaries) |
  | `hexdump` | canonical `hexdump -C`-style output |
  | `sort_lines` | sort lines byte-wise in `.bss` |
  | `rpn` | evaluate one int64 RPN expression per line, or print `error` |
  | `base64` | encode stdin |
  | `bf` | a Brainfuck interpreter: program, `!`, then the program's input |
  | `json_lint` | `ok` or the byte offset of the first syntax error in a JSON document |

- **Two paths:** `asm` (the whole file through GNU as, linked by the harness's own linker) and `stream` (fed
  line by line through `StreamAssembler`'s program mode, which stops generation at the first bad line). The
  prompt is the same for both. The IR and structured paths are not used (design decision 1).
- **Checking:** each program runs under Unicorn in a process runner that implements the syscalls, bounds-checks
  every buffer, and classifies faults (`oob`, `bad_syscall`, `no_exit`, `crash`, `write_to_text`, ...). Every
  test runs twice: stdin delivered whole, then in reads of at most 7 bytes. stdout and the exit status must match
  a Python reference exactly.
- **Protocol:** 900 s per call, up to 4 attempts with the first failing test (stdin excerpt, expected vs actual
  output window) as repair feedback, **3 independent samples per cell**: 8 tasks x 2 paths x 2 ISAs x 3 samples =
  96 cells per model. Same fairness contract as the function batteries: zero tools, the same system prompt and
  task prompt, a private home per call, and per-call verification against each CLI's own record of the request.

## Results (96 cells per model)

Tables from `eval/app_tables.py`. pass@3 counts the 32 (task, path, ISA) groups where at least one of the three
samples passed on its first attempt.

| Model | First attempt | Within 4 | Mean attempts | Sample 1 | Sample 2 | Sample 3 | pass@3 (groups) |
|---|---|---|---|---|---|---|---|
| Gemini 4 Neon High (Antigravity) | **96/96 (100%)** | 96/96 (100%) | 1.00 | 32/32 | 32/32 | 32/32 | 32/32 |
| Grok 4.6 | **95/96 (99%)** | 96/96 (100%) | 1.01 | 31/32 | 32/32 | 32/32 | 32/32 |
| Codex GPT-6 Astra | **94/96 (98%)** | 96/96 (100%) | 1.02 | 32/32 | 32/32 | 30/32 | 32/32 |
| Gemini 4 Hydrogen High (Antigravity) | **93/96 (97%)** | 96/96 (100%) | 1.04 | 31/32 | 30/32 | 32/32 | 32/32 |
| Mistral 5 Flash | **93/96 (97%)** | 96/96 (100%) | 1.03 | 32/32 | 31/32 | 30/32 | 32/32 |
| Codex GPT-6.1 Terra | **92/96 (96%)** | 96/96 (100%) | 1.05 | 31/32 | 31/32 | 30/32 | 32/32 |
| Claude Opus 4.5 | **91/96 (95%)** | 96/96 (100%) | 1.05 | 30/32 | 30/32 | 31/32 | 32/32 |
| Codex GPT-6.2 Astra | **91/96 (95%)** | 96/96 (100%) | 1.05 | 31/32 | 29/32 | 31/32 | 32/32 |
| Codex GPT-6.2 Sol | **91/96 (95%)** | 96/96 (100%) | 1.05 | 30/32 | 31/32 | 30/32 | 32/32 |
| Claude Mythos 5.1 | **90/96 (94%)** | 96/96 (100%) | 1.06 | 30/32 | 31/32 | 29/32 | 32/32 |
| Claude Opus 5.5 | **89/96 (93%)** | 96/96 (100%) | 1.07 | 31/32 | 28/32 | 30/32 | 32/32 |
| Codex GPT-6.1 Sol | **89/96 (93%)** | 96/96 (100%) | 1.07 | 29/32 | 29/32 | 31/32 | 32/32 |
| Grok 4.7 | **89/96 (93%)** | 96/96 (100%) | 1.08 | 31/32 | 29/32 | 29/32 | 32/32 |
| Grok 4.7 build-fast | **89/96 (93%)** | 96/96 (100%) | 1.08 | 30/32 | 29/32 | 30/32 | 32/32 |
| Gemini 3.8 Flash High (Antigravity) | **88/96 (92%)** | 96/96 (100%) | 1.09 | 30/32 | 27/32 | 31/32 | 32/32 |
| Claude Haiku 5.5 | **88/96 (92%)** | 96/96 (100%) | 1.09 | 28/32 | 29/32 | 31/32 | 32/32 |
| Claude Opus 4.8 | **88/96 (92%)** | 96/96 (100%) | 1.08 | 28/32 | 30/32 | 30/32 | 32/32 |
| Kimi K3.1 Pro Highspeed | **86/96 (90%)** | 96/96 (100%) | 1.10 | 28/32 | 30/32 | 28/32 | 32/32 |
| Kimi K3.1 Pro | **85/96 (89%)** | 96/96 (100%) | 1.11 | 29/32 | 25/32 | 31/32 | 32/32 |
| Claude Fable 5.1 | **84/96 (88%)** | 96/96 (100%) | 1.15 | 26/32 | 27/32 | 31/32 | 31/32 |
| Claude Fable 5 | **84/96 (88%)** | 96/96 (100%) | 1.14 | 29/32 | 26/32 | 29/32 | 32/32 |
| Claude Sonnet 5.5 | **84/96 (88%)** | 96/96 (100%) | 1.14 | 29/32 | 28/32 | 27/32 | 32/32 |
| Claude Mythos 5.2 | **84/96 (88%)** | 96/96 (100%) | 1.12 | 30/32 | 26/32 | 28/32 | 32/32 |
| Claude Opus 5 | **83/96 (86%)** | 96/96 (100%) | 1.16 | 29/32 | 25/32 | 29/32 | 32/32 |
| Claude Fable 5.2 | **83/96 (86%)** | 96/96 (100%) | 1.15 | 27/32 | 29/32 | 27/32 | 32/32 |
| Kimi K3 | **83/96 (86%)** | 96/96 (100%) | 1.15 | 29/32 | 26/32 | 28/32 | 32/32 |
| Claude Opus 4.7 | **81/96 (84%)** | 96/96 (100%) | 1.16 | 26/32 | 28/32 | 27/32 | 32/32 |
| Mistral 5 Nano | **81/96 (84%)** | 96/96 (100%) | 1.22 | 25/32 | 29/32 | 27/32 | 32/32 |
| Claude Opus 4.6 | **80/96 (83%)** | 96/96 (100%) | 1.18 | 25/32 | 30/32 | 25/32 | 31/32 |
| Codex GPT-5.6 Sol | **80/96 (83%)** | 96/96 (100%) | 1.17 | 29/32 | 27/32 | 24/32 | 32/32 |
| Codex GPT-6 Sol | **78/96 (81%)** | 95/96 (99%) | 1.21 | 28/32 | 24/32 | 26/32 | 32/32 |
| Claude Sonnet 5 | **76/96 (79%)** | 95/96 (99%) | 1.27 | 23/32 | 27/32 | 26/32 | 31/32 |
| Grok 4.5 | **76/96 (79%)** | 96/96 (100%) | 1.25 | 27/32 | 24/32 | 25/32 | 32/32 |
| Mistral 5 Nano Preview MXFP4, MTP x2, token budget (DGX Spark cluster, experimental) | **76/96 (79%)** | 96/96 (100%) | 1.23 | 23/32 | 25/32 | 28/32 | 32/32 |
| Codex GPT-5.6 Terra | **68/96 (71%)** | 96/96 (100%) | 1.33 | 25/32 | 21/32 | 22/32 | 29/32 |
| Microsoft MAI Code 2 (Copilot) | **68/96 (71%)** | 96/96 (100%) | 1.33 | 23/32 | 21/32 | 24/32 | 31/32 |
| Mistral Large 4 | **67/96 (70%)** | 91/96 (95%) | 1.55 | 20/32 | 26/32 | 21/32 | 30/32 |
| DeepSeek V4.1 Flash (Fireworks) | **65/96 (68%)** | 93/96 (97%) | 1.44 | 23/32 | 24/32 | 18/32 | 30/32 |
| Claude Sonnet 4.6 | **58/96 (60%)** | 72/96 (75%) | 1.93 | 22/32 | 16/32 | 20/32 | 23/32 |
| Claude Sonnet 4.5 | **54/96 (56%)** | 93/96 (97%) | 1.64 | 18/32 | 16/32 | 20/32 | 28/32 |
| Xiaomi MiMo-V2.6-Flash-MOPD FP8, MTP x1, token budget (DGX Spark cluster) | **49/96 (51%)** | 96/96 (100%) | 1.66 | 16/32 | 15/32 | 18/32 | 27/32 |
| Qwen3.8-Flash-Next NVFP4, MTP x2, token budget (DGX Spark cluster) | **41/96 (43%)** | 77/96 (80%) | 2.08 | 15/32 | 17/32 | 9/32 | 26/32 |
| Codex GPT-5.6 Luna | **31/96 (32%)** | 80/96 (83%) | 2.31 | 11/32 | 12/32 | 8/32 | 20/32 |
| MiniMax M3 (Fireworks) | **29/96 (30%)** | 62/96 (65%) | 2.59 | 10/32 | 7/32 | 12/32 | 17/32 |
| Microsoft MAI Code 2 Flash (Copilot) | **26/96 (27%)** | 72/96 (75%) | 2.57 | 9/32 | 6/32 | 11/32 | 16/32 |
| Meta Muse Glimmer 30B BF16, DFlash, token budget (DGX Spark cluster) | **26/96 (27%)** | 62/96 (65%) | 2.74 | 10/32 | 8/32 | 8/32 | 15/32 |
| Microsoft MAI-Code 1.1 Flash (Copilot) | **23/96 (24%)** | 64/96 (67%) | 2.61 | 6/32 | 7/32 | 10/32 | 15/32 |
| Meta Muse Glimmer 30B FP8, DFlash, token budget (DGX Spark cluster) | **22/96 (23%)** | 58/96 (60%) | 2.81 | 10/32 | 9/32 | 3/32 | 13/32 |
| Codex GPT-6 Luna | **20/96 (21%)** | 79/96 (82%) | 2.57 | 5/32 | 7/32 | 8/32 | 13/32 |
| Claude Haiku 4.5 | **15/96 (16%)** | 59/96 (61%) | 2.98 | 4/32 | 5/32 | 6/32 | 11/32 |
| NVIDIA Nemotron 3 Ultra NVFP4 (Fireworks) | **14/96 (15%)** | 59/96 (61%) | 3.04 | 4/32 | 6/32 | 4/32 | 10/32 |
| OpenAI gpt-oss-120b (Fireworks) | **10/96 (10%)** | 32/96 (33%) | 3.38 | 3/32 | 3/32 | 4/32 | 5/32 |
| Qwen 3.8 27B (Cerebras) | **9/96 (9%)** | 29/96 (30%) | 3.46 | 3/32 | 4/32 | 2/32 | 7/32 |
| OpenAI gpt-oss-120b (Cerebras) | **8/96 (8%)** | 34/96 (35%) | 3.45 | 5/32 | 1/32 | 2/32 | 7/32 |
| Aleph Alpha Kolibri-1 FP8, token budget (local) | **3/96 (3%)** | 16/96 (17%) | 3.78 | 1/32 | 1/32 | 1/32 | 2/32 |
| ServiceNow Apriel-1.6-15B-Thinker BF16, token budget (local) | **0/96 (0%)** | 4/96 (4%) | 3.98 | 0/32 | 0/32 | 0/32 | 0/32 |

Kimi K3 ran sample 1 on 2026-10-03 and samples 2 and 3 on 2026-10-22, after Kimi Allegretto's 7-day window had stopped it; Grok 4.7 and Grok 4.6 ran on 2026-10-22. Their failures were reviewed by hand: one harness false reject (Grok 4.6, see Harness integrity), otherwise genuine. Of the local open-weight models
Aleph Alpha Kolibri-1 ran the app battery first, in token-budget mode (81,920 output tokens per call, the most any
vendor model used for one app call; `vllm:<model>@budget`, see the methodology report). The Ollama-served Qwen models
do not (decision 2026-10-01: at 3-8% first-attempt on the function batteries, days of 900 s app attempts would not
change the picture; see the local section of the cross-vendor report). Qwen3.8-Flash-Next, served on the user's
two-Spark DGX cluster in the same token-budget mode, ran it too (2026-11-16 to 11-22), and so did
Xiaomi MiMo-V2.6-Flash-MOPD on the same cluster (2026-11-22 to 11-25), and Meta Muse Glimmer 30B BF16 (2026-11-27/28:
26/96 first attempt, 62/96 within four; asm 14/48, stream 12/48; rev_lines 10/12 and bf 6/12, but rpn and json_lint
0/12. Of its 201 failed attempts, 118 did not assemble, 38 gave wrong output, 20 read or wrote out of bounds and 14
never exited; only 1 used up the 81,920-token budget, and a median call took 10 minutes at 2 calls at once), then
the FP8 quant (2026-11-29/30: 22/96 first attempt, 58/96 within four, not significantly different from BF16; asm 9/48,
stream 13/48; rpn and json_lint 0/12 again; 119 of its 212 failed attempts did not assemble and 47 gave wrong output;
median call 7 minutes).

### Per task (first-attempt passes, 12 cells each)

| Model | wc | rev_lines | hexdump | sort_lines | rpn | base64 | bf | json_lint |
|---|---|---|---|---|---|---|---|---|
| Gemini 4 Neon High (Antigravity) | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| Grok 4.6 | 12/12 | 12/12 | 11/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 |
| Codex GPT-6 Astra | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 12/12 | 10/12 | 12/12 |
| Gemini 4 Hydrogen High (Antigravity) | 12/12 | 12/12 | 11/12 | 12/12 | 10/12 | 12/12 | 12/12 | 12/12 |
| Mistral 5 Flash | 11/12 | 12/12 | 12/12 | 12/12 | 11/12 | 12/12 | 11/12 | 12/12 |
| Codex GPT-6.1 Terra | 12/12 | 12/12 | 11/12 | 10/12 | 12/12 | 12/12 | 12/12 | 11/12 |
| Claude Opus 4.5 | 11/12 | 10/12 | 12/12 | 12/12 | 11/12 | 12/12 | 12/12 | 11/12 |
| Codex GPT-6.2 Astra | 12/12 | 12/12 | 12/12 | 11/12 | 9/12 | 12/12 | 12/12 | 11/12 |
| Codex GPT-6.2 Sol | 10/12 | 12/12 | 11/12 | 12/12 | 11/12 | 12/12 | 12/12 | 11/12 |
| Claude Mythos 5.1 | 11/12 | 12/12 | 9/12 | 12/12 | 11/12 | 11/12 | 12/12 | 12/12 |
| Claude Opus 5.5 | 11/12 | 11/12 | 10/12 | 11/12 | 11/12 | 12/12 | 11/12 | 12/12 |
| Codex GPT-6.1 Sol | 11/12 | 11/12 | 11/12 | 11/12 | 9/12 | 12/12 | 12/12 | 12/12 |
| Grok 4.7 | 12/12 | 12/12 | 10/12 | 11/12 | 11/12 | 12/12 | 12/12 | 9/12 |
| Grok 4.7 build-fast | 11/12 | 12/12 | 12/12 | 12/12 | 12/12 | 10/12 | 11/12 | 9/12 |
| Gemini 3.8 Flash High (Antigravity) | 11/12 | 12/12 | 10/12 | 10/12 | 11/12 | 12/12 | 12/12 | 10/12 |
| Claude Haiku 5.5 | 12/12 | 12/12 | 12/12 | 11/12 | 9/12 | 12/12 | 11/12 | 9/12 |
| Claude Opus 4.8 | 11/12 | 12/12 | 10/12 | 10/12 | 12/12 | 12/12 | 12/12 | 9/12 |
| Kimi K3.1 Pro Highspeed | 11/12 | 9/12 | 9/12 | 12/12 | 10/12 | 11/12 | 12/12 | 12/12 |
| Kimi K3.1 Pro | 11/12 | 12/12 | 11/12 | 9/12 | 11/12 | 11/12 | 10/12 | 10/12 |
| Claude Fable 5.1 | 12/12 | 9/12 | 10/12 | 12/12 | 9/12 | 10/12 | 11/12 | 11/12 |
| Claude Fable 5 | 11/12 | 11/12 | 10/12 | 10/12 | 12/12 | 11/12 | 11/12 | 8/12 |
| Claude Sonnet 5.5 | 12/12 | 11/12 | 11/12 | 12/12 | 9/12 | 11/12 | 12/12 | 6/12 |
| Claude Mythos 5.2 | 10/12 | 11/12 | 9/12 | 11/12 | 10/12 | 12/12 | 12/12 | 9/12 |
| Claude Opus 5 | 12/12 | 10/12 | 11/12 | 10/12 | 12/12 | 10/12 | 10/12 | 8/12 |
| Claude Fable 5.2 | 12/12 | 12/12 | 6/12 | 12/12 | 10/12 | 12/12 | 9/12 | 10/12 |
| Kimi K3 | 12/12 | 11/12 | 11/12 | 10/12 | 7/12 | 10/12 | 12/12 | 10/12 |
| Claude Opus 4.7 | 10/12 | 11/12 | 8/12 | 7/12 | 10/12 | 12/12 | 12/12 | 11/12 |
| Mistral 5 Nano | 11/12 | 11/12 | 10/12 | 10/12 | 9/12 | 9/12 | 10/12 | 11/12 |
| Claude Opus 4.6 | 10/12 | 8/12 | 12/12 | 12/12 | 8/12 | 12/12 | 12/12 | 6/12 |
| Codex GPT-5.6 Sol | 12/12 | 11/12 | 8/12 | 9/12 | 10/12 | 12/12 | 12/12 | 6/12 |
| Codex GPT-6 Sol | 12/12 | 11/12 | 10/12 | 7/12 | 11/12 | 10/12 | 10/12 | 7/12 |
| Claude Sonnet 5 | 11/12 | 8/12 | 9/12 | 8/12 | 8/12 | 11/12 | 10/12 | 11/12 |
| Grok 4.5 | 12/12 | 11/12 | 9/12 | 10/12 | 7/12 | 9/12 | 10/12 | 8/12 |
| Mistral 5 Nano Preview MXFP4, MTP x2, token budget (DGX Spark cluster, experimental) | 12/12 | 9/12 | 8/12 | 9/12 | 10/12 | 8/12 | 10/12 | 10/12 |
| Codex GPT-5.6 Terra | 10/12 | 10/12 | 8/12 | 8/12 | 4/12 | 10/12 | 11/12 | 7/12 |
| Microsoft MAI Code 2 (Copilot) | 12/12 | 11/12 | 10/12 | 7/12 | 6/12 | 9/12 | 8/12 | 5/12 |
| Mistral Large 4 | 10/12 | 11/12 | 10/12 | 7/12 | 3/12 | 11/12 | 8/12 | 7/12 |
| DeepSeek V4.1 Flash (Fireworks) | 10/12 | 11/12 | 9/12 | 8/12 | 8/12 | 9/12 | 7/12 | 3/12 |
| Claude Sonnet 4.6 | 11/12 | 12/12 | 10/12 | 7/12 | 0/12 | 11/12 | 7/12 | 0/12 |
| Claude Sonnet 4.5 | 11/12 | 3/12 | 5/12 | 5/12 | 4/12 | 11/12 | 11/12 | 4/12 |
| Xiaomi MiMo-V2.6-Flash-MOPD FP8, MTP x1, token budget (DGX Spark cluster) | 8/12 | 8/12 | 4/12 | 5/12 | 3/12 | 8/12 | 8/12 | 5/12 |
| Qwen3.8-Flash-Next NVFP4, MTP x2, token budget (DGX Spark cluster) | 7/12 | 6/12 | 8/12 | 3/12 | 1/12 | 7/12 | 6/12 | 3/12 |
| Codex GPT-5.6 Luna | 4/12 | 7/12 | 4/12 | 6/12 | 0/12 | 5/12 | 5/12 | 0/12 |
| MiniMax M3 (Fireworks) | 5/12 | 10/12 | 2/12 | 2/12 | 0/12 | 5/12 | 5/12 | 0/12 |
| Microsoft MAI Code 2 Flash (Copilot) | 6/12 | 9/12 | 3/12 | 2/12 | 0/12 | 5/12 | 0/12 | 1/12 |
| Meta Muse Glimmer 30B BF16, DFlash, token budget (DGX Spark cluster) | 4/12 | 10/12 | 3/12 | 1/12 | 0/12 | 2/12 | 6/12 | 0/12 |
| Microsoft MAI-Code 1.1 Flash (Copilot) | 3/12 | 5/12 | 2/12 | 5/12 | 0/12 | 3/12 | 5/12 | 0/12 |
| Meta Muse Glimmer 30B FP8, DFlash, token budget (DGX Spark cluster) | 6/12 | 7/12 | 3/12 | 2/12 | 0/12 | 2/12 | 2/12 | 0/12 |
| Codex GPT-6 Luna | 9/12 | 4/12 | 0/12 | 4/12 | 1/12 | 2/12 | 0/12 | 0/12 |
| Claude Haiku 4.5 | 3/12 | 5/12 | 1/12 | 0/12 | 0/12 | 2/12 | 4/12 | 0/12 |
| NVIDIA Nemotron 3 Ultra NVFP4 (Fireworks) | 3/12 | 6/12 | 1/12 | 1/12 | 0/12 | 2/12 | 1/12 | 0/12 |
| OpenAI gpt-oss-120b (Fireworks) | 4/12 | 5/12 | 0/12 | 1/12 | 0/12 | 0/12 | 0/12 | 0/12 |
| Qwen 3.8 27B (Cerebras) | 2/12 | 5/12 | 0/12 | 0/12 | 0/12 | 1/12 | 1/12 | 0/12 |
| OpenAI gpt-oss-120b (Cerebras) | 1/12 | 3/12 | 1/12 | 1/12 | 0/12 | 0/12 | 2/12 | 0/12 |
| Aleph Alpha Kolibri-1 FP8, token budget (local) | 0/12 | 3/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 |
| ServiceNow Apriel-1.6-15B-Thinker BF16, token budget (local) | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 | 0/12 |

### Per path and ISA (first-attempt passes, 24 cells each)

| Model | asm x86-64 | asm AArch64 | stream x86-64 | stream AArch64 |
|---|---|---|---|---|
| Gemini 4 Neon High (Antigravity) | 24/24 | 24/24 | 24/24 | 24/24 |
| Grok 4.6 | 24/24 | 24/24 | 24/24 | 23/24 |
| Codex GPT-6 Astra | 24/24 | 23/24 | 24/24 | 23/24 |
| Gemini 4 Hydrogen High (Antigravity) | 24/24 | 24/24 | 22/24 | 23/24 |
| Mistral 5 Flash | 23/24 | 24/24 | 23/24 | 23/24 |
| Codex GPT-6.1 Terra | 21/24 | 23/24 | 24/24 | 24/24 |
| Claude Opus 4.5 | 23/24 | 23/24 | 24/24 | 21/24 |
| Codex GPT-6.2 Astra | 23/24 | 22/24 | 24/24 | 22/24 |
| Codex GPT-6.2 Sol | 24/24 | 21/24 | 24/24 | 22/24 |
| Claude Mythos 5.1 | 24/24 | 22/24 | 22/24 | 22/24 |
| Claude Opus 5.5 | 23/24 | 23/24 | 23/24 | 20/24 |
| Codex GPT-6.1 Sol | 23/24 | 20/24 | 24/24 | 22/24 |
| Grok 4.7 | 23/24 | 21/24 | 23/24 | 22/24 |
| Grok 4.7 build-fast | 24/24 | 22/24 | 23/24 | 20/24 |
| Gemini 3.8 Flash High (Antigravity) | 22/24 | 22/24 | 22/24 | 22/24 |
| Claude Haiku 5.5 | 19/24 | 23/24 | 24/24 | 22/24 |
| Claude Opus 4.8 | 21/24 | 24/24 | 19/24 | 24/24 |
| Kimi K3.1 Pro Highspeed | 22/24 | 20/24 | 21/24 | 23/24 |
| Kimi K3.1 Pro | 19/24 | 23/24 | 21/24 | 22/24 |
| Claude Fable 5.1 | 19/24 | 23/24 | 23/24 | 19/24 |
| Claude Fable 5 | 19/24 | 24/24 | 21/24 | 20/24 |
| Claude Sonnet 5.5 | 23/24 | 20/24 | 22/24 | 19/24 |
| Claude Mythos 5.2 | 22/24 | 20/24 | 23/24 | 19/24 |
| Claude Opus 5 | 19/24 | 21/24 | 20/24 | 23/24 |
| Claude Fable 5.2 | 20/24 | 19/24 | 24/24 | 20/24 |
| Kimi K3 | 20/24 | 20/24 | 21/24 | 22/24 |
| Claude Opus 4.7 | 19/24 | 21/24 | 20/24 | 21/24 |
| Mistral 5 Nano | 21/24 | 19/24 | 21/24 | 20/24 |
| Claude Opus 4.6 | 21/24 | 21/24 | 19/24 | 19/24 |
| Codex GPT-5.6 Sol | 17/24 | 21/24 | 19/24 | 23/24 |
| Codex GPT-6 Sol | 18/24 | 17/24 | 22/24 | 21/24 |
| Claude Sonnet 5 | 15/24 | 22/24 | 18/24 | 21/24 |
| Grok 4.5 | 20/24 | 21/24 | 14/24 | 21/24 |
| Mistral 5 Nano Preview MXFP4, MTP x2, token budget (DGX Spark cluster, experimental) | 21/24 | 20/24 | 18/24 | 17/24 |
| Codex GPT-5.6 Terra | 15/24 | 20/24 | 15/24 | 18/24 |
| Microsoft MAI Code 2 (Copilot) | 16/24 | 17/24 | 14/24 | 21/24 |
| Mistral Large 4 | 16/24 | 15/24 | 18/24 | 18/24 |
| DeepSeek V4.1 Flash (Fireworks) | 15/24 | 18/24 | 17/24 | 15/24 |
| Claude Sonnet 4.6 | 11/24 | 16/24 | 16/24 | 15/24 |
| Claude Sonnet 4.5 | 9/24 | 16/24 | 14/24 | 15/24 |
| Xiaomi MiMo-V2.6-Flash-MOPD FP8, MTP x1, token budget (DGX Spark cluster) | 11/24 | 12/24 | 17/24 | 9/24 |
| Qwen3.8-Flash-Next NVFP4, MTP x2, token budget (DGX Spark cluster) | 14/24 | 10/24 | 8/24 | 9/24 |
| Codex GPT-5.6 Luna | 8/24 | 8/24 | 7/24 | 8/24 |
| MiniMax M3 (Fireworks) | 6/24 | 9/24 | 5/24 | 9/24 |
| Microsoft MAI Code 2 Flash (Copilot) | 4/24 | 9/24 | 6/24 | 7/24 |
| Meta Muse Glimmer 30B BF16, DFlash, token budget (DGX Spark cluster) | 6/24 | 8/24 | 6/24 | 6/24 |
| Microsoft MAI-Code 1.1 Flash (Copilot) | 4/24 | 8/24 | 2/24 | 9/24 |
| Meta Muse Glimmer 30B FP8, DFlash, token budget (DGX Spark cluster) | 4/24 | 5/24 | 6/24 | 7/24 |
| Codex GPT-6 Luna | 3/24 | 8/24 | 3/24 | 6/24 |
| Claude Haiku 4.5 | 5/24 | 4/24 | 3/24 | 3/24 |
| NVIDIA Nemotron 3 Ultra NVFP4 (Fireworks) | 1/24 | 6/24 | 4/24 | 3/24 |
| OpenAI gpt-oss-120b (Fireworks) | 1/24 | 3/24 | 0/24 | 6/24 |
| Qwen 3.8 27B (Cerebras) | 2/24 | 3/24 | 3/24 | 1/24 |
| OpenAI gpt-oss-120b (Cerebras) | 0/24 | 2/24 | 1/24 | 5/24 |
| Aleph Alpha Kolibri-1 FP8, token budget (local) | 0/24 | 2/24 | 0/24 | 1/24 |
| ServiceNow Apriel-1.6-15B-Thinker BF16, token budget (local) | 0/24 | 0/24 | 0/24 | 0/24 |

### First-attempt failure categories

| Model | bad_syscall | crash | crosscheck | format | link | no_exit | oob | output_limit | subject_timeout | syntax | write_to_text | wrong_output | wrong_status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gemini 4 Neon High (Antigravity) | · | · | · | · | · | · | · | · | · | · | · | · | · |
| Grok 4.6 | · | · | · | · | · | · | · | · | · | 1 | · | · | · |
| Codex GPT-6 Astra | · | · | · | · | · | · | · | · | · | 2 | · | · | · |
| Gemini 4 Hydrogen High (Antigravity) | · | · | · | · | · | · | · | · | · | 1 | · | 2 | · |
| Mistral 5 Flash | · | · | · | · | · | · | 1 | · | · | · | · | 2 | · |
| Codex GPT-6.1 Terra | · | · | · | · | · | · | 1 | · | · | · | · | 3 | · |
| Claude Opus 4.5 | · | · | · | · | · | · | 3 | · | · | 1 | · | 1 | · |
| Codex GPT-6.2 Astra | · | · | · | · | · | · | · | · | · | 5 | · | · | · |
| Codex GPT-6.2 Sol | · | · | · | · | · | · | · | · | · | 5 | · | · | · |
| Claude Mythos 5.1 | · | · | · | · | · | · | · | · | · | 6 | · | · | · |
| Claude Opus 5.5 | · | · | 1 | · | · | · | · | · | · | 6 | · | · | · |
| Codex GPT-6.1 Sol | · | · | · | · | · | · | · | · | · | 6 | · | 1 | · |
| Grok 4.7 | · | · | · | 6 | · | · | · | · | 1 | · | · | · | · |
| Grok 4.7 build-fast | · | · | · | 6 | · | · | · | · | · | · | · | 1 | · |
| Gemini 3.8 Flash High (Antigravity) | · | · | · | · | 1 | · | · | · | · | 7 | · | · | · |
| Claude Haiku 5.5 | · | · | · | · | · | · | · | · | · | 4 | · | 4 | · |
| Claude Opus 4.8 | · | · | · | · | · | · | · | · | · | 7 | · | 1 | · |
| Kimi K3.1 Pro Highspeed | · | · | · | · | · | · | 1 | · | · | 2 | · | 7 | · |
| Kimi K3.1 Pro | · | · | · | · | · | · | 1 | · | · | 4 | · | 6 | · |
| Claude Fable 5.1 | · | · | · | · | · | · | · | · | · | 9 | · | 3 | · |
| Claude Fable 5 | · | · | · | · | · | · | · | · | · | 10 | · | 2 | · |
| Claude Sonnet 5.5 | · | · | · | · | · | · | · | · | · | 11 | · | 1 | · |
| Claude Mythos 5.2 | · | · | · | · | · | · | · | · | · | 12 | · | · | · |
| Claude Opus 5 | · | · | · | · | · | · | 3 | · | · | 9 | · | 1 | · |
| Claude Fable 5.2 | · | · | · | · | · | · | · | · | · | 13 | · | · | · |
| Kimi K3 | · | · | · | · | · | · | 1 | · | · | · | · | 12 | · |
| Claude Opus 4.7 | · | · | · | · | · | · | · | · | · | 14 | · | 1 | · |
| Mistral 5 Nano | · | · | · | · | · | 1 | 1 | · | · | 3 | · | 10 | · |
| Claude Opus 4.6 | · | · | · | · | · | · | 1 | · | 10 | 5 | · | · | · |
| Codex GPT-5.6 Sol | · | · | · | · | · | · | 3 | · | · | 4 | 1 | 8 | · |
| Codex GPT-6 Sol | · | · | · | · | · | · | · | · | · | 7 | · | 11 | · |
| Claude Sonnet 5 | · | · | · | · | · | · | 5 | 1 | · | 9 | · | 4 | 1 |
| Grok 4.5 | · | · | · | · | · | · | 3 | · | · | 14 | · | 3 | · |
| Mistral 5 Nano Preview MXFP4, MTP x2, token budget (DGX Spark cluster, experimental) | · | · | · | · | · | · | 2 | · | · | 3 | · | 15 | · |
| Codex GPT-5.6 Terra | · | · | · | · | · | · | 3 | 2 | · | 11 | · | 12 | · |
| Microsoft MAI Code 2 (Copilot) | · | · | · | · | · | 1 | 4 | · | · | 14 | · | 9 | · |
| Mistral Large 4 | · | 1 | · | · | · | · | 2 | · | 13 | 6 | · | 7 | · |
| DeepSeek V4.1 Flash (Fireworks) | · | · | · | · | · | 1 | 1 | · | 10 | 9 | · | 10 | · |
| Claude Sonnet 4.6 | · | · | · | 19 | 16 | · | · | · | · | 2 | · | 1 | · |
| Claude Sonnet 4.5 | · | · | · | · | · | · | 10 | · | · | 17 | · | 15 | · |
| Xiaomi MiMo-V2.6-Flash-MOPD FP8, MTP x1, token budget (DGX Spark cluster) | 2 | 1 | · | · | 1 | 1 | 13 | 1 | · | 9 | · | 19 | · |
| Qwen3.8-Flash-Next NVFP4, MTP x2, token budget (DGX Spark cluster) | · | · | · | · | · | · | 2 | · | 38 | 6 | · | 9 | · |
| Codex GPT-5.6 Luna | 2 | · | · | · | 1 | 4 | 12 | · | · | 17 | · | 29 | · |
| MiniMax M3 (Fireworks) | · | · | · | · | · | · | 4 | · | 33 | 24 | 1 | 5 | · |
| Microsoft MAI Code 2 Flash (Copilot) | 2 | · | 1 | · | 2 | 2 | 6 | · | · | 32 | · | 25 | · |
| Meta Muse Glimmer 30B BF16, DFlash, token budget (DGX Spark cluster) | · | · | 1 | · | · | 1 | 2 | · | · | 56 | · | 10 | · |
| Microsoft MAI-Code 1.1 Flash (Copilot) | 2 | 1 | · | · | · | 3 | 8 | · | · | 39 | · | 20 | · |
| Meta Muse Glimmer 30B FP8, DFlash, token budget (DGX Spark cluster) | · | · | 4 | · | 1 | 1 | 5 | 1 | · | 56 | · | 6 | · |
| Codex GPT-6 Luna | 1 | · | · | · | · | 2 | 6 | · | · | 53 | · | 14 | · |
| Claude Haiku 4.5 | 3 | · | · | 1 | 1 | · | 7 | 1 | · | 58 | · | 10 | · |
| NVIDIA Nemotron 3 Ultra NVFP4 (Fireworks) | · | · | · | · | 2 | · | 11 | · | 2 | 57 | · | 10 | · |
| OpenAI gpt-oss-120b (Fireworks) | 2 | · | 1 | · | · | · | 5 | 1 | · | 71 | · | 6 | · |
| Qwen 3.8 27B (Cerebras) | 1 | · | · | · | · | · | 2 | · | 73 | 5 | · | 6 | · |
| OpenAI gpt-oss-120b (Cerebras) | 2 | · | 2 | · | 1 | 1 | 11 | · | · | 64 | · | 7 | · |
| Aleph Alpha Kolibri-1 FP8, token budget (local) | 16 | 1 | · | · | · | · | 7 | · | · | 40 | · | 29 | · |
| ServiceNow Apriel-1.6-15B-Thinker BF16, token budget (local) | 2 | · | · | · | 1 | · | 1 | · | · | 91 | · | 1 | · |

## Findings

- **Frontier models can write whole programs in machine code.** Codex GPT-6 Astra wrote 94 of 96 programs
  correctly on the first try (samples 1 and 2 perfect); Opus 5.5 and Grok 4.7 build-fast 89; Fable 5.1 and
  Sonnet 5.5 84. Every one of these five models passed **every** cell within four attempts, including the
  Brainfuck interpreter and the recursive-descent JSON validator, run whole and with 7-byte short reads.
- **Three more models, added 2026-10-22, reach the same level.** Grok 4.6 passes 95/96 on the first try (31,
  32 and 32 by sample), one cell more than Astra, which is well within noise (see the paired tests in the
  analytics report). Grok 4.7 passes 89/96: six of its seven misses are prose preambles before the code, the same
  habit as Grok 4.7 build-fast, and one is a 900 s timeout. Kimi K3 passes 83/96 over all three samples (29, 26,
  28), and all 13 misses are runtime errors: a missing final newline, a typo in its error message, a bare final
  number treated as an error in `rpn`, lines with NUL bytes sorted wrongly, one out-of-bounds write. All three
  passed every cell within four attempts.
- **Their first-attempt misses are mostly assembler errors, not wrong programs.** Of the five frontier models'
  40 first-attempt failures, 35 were rejected before running (`syntax`, `crosscheck`, `format`) and only 5 were
  wrong output. The single most common mistake, for every frontier model, is an **AArch64 `mov` of an immediate
  that no single instruction can encode** (e.g. `mov x2, #65600` to size a buffer): 20 of the 40, including
  both of Astra's misses. Others: x86 `[rip + symbol + register]` addressing (not encodable), labels named like
  x86 operators (`le`, `lt`, which GNU as itself rejects), and breaking a rule the prompt states (a constant used
  before its definition, data in `.text`). Grok's 6 `format` failures are prose preambles ("I'll implement ...
  and verify it before emitting only the source"), a tool-using habit with no tools to use.
- **Claude Haiku 5.5, added 2026-11-07, sits with the frontier models.** 88/96 (92%) on the first try (28, 29,
  31 by sample), one cell behind Opus 5.5 and ahead of Fable 5.1 and Sonnet 5.5, and 96/96 within four. Run
  through `claude -p` on the user's Claude account (CVP-enrolled; see the caveat in the cross-vendor report),
  CLI-default effort, 105 calls. Its 8 first-try misses: four rejected before running (three answers opened
  with a prose sentence and a Markdown fence, which the prompt forbids, e.g. ".intel_syntax noprefix is
  supplied by the harness, so the file starts directly with the sections."; one constant used before its
  definition) and four wrong outputs on edge inputs (`rpn` on a lone `7` with no newline, twice; `json_lint` on
  empty input; `sort_lines` comparing bytes as signed).
- **Claude Haiku 4.5 (added 2026-11-25): 15/96 (16%) first attempt, 59/96 (61%) within four**, the lowest Claude
  row. Its 286 attempts include 227 failures, nearly all its own code: 95 assembler rejections (54 on AArch64,
  among them x86 mnemonics such as `xor` and `jmp` written into AArch64 programs), 71 wrong outputs, 32
  out-of-bounds faults (18 of them on the empty-input test), 12 bad syscalls and 8 programs that never exit. Only 4
  attempts reached the output cap. Claude Ultra account, CVP caveat applies.
- **Claude Fable 5.2, Mythos 5.1 and Mythos 5.2, added 2026-11-10.** Mythos 5.1 scores 90/96 (94%) on the
  first try (30, 31, 29 by sample), the best Claude result, one cell ahead of Opus 5.5; Mythos 5.2 84/96 (88%)
  and Fable 5.2 83/96 (86%), level with Fable 5.1 and Sonnet 5.5. All three pass 96/96 within four. Same
  conditions as Haiku 5.5 (`claude -p`, CVP-enrolled account, CLI-default effort, Claude Code 2.1.322), 320
  calls for the three; no refusals, no infrastructure errors. Every one of their 31 first-attempt failures is
  `syntax`: GNU as errors (an AArch64 `mov` of an immediate no single instruction can hold, 8 of them;
  operand mismatches on `jmp` / `jb`; `ccmp` with an immediate over 31), data in `.text`, and on the stream
  path a non-instruction line (`.set BUFSIZE, 69632`, `inbuf_cap = 65536`) that stops generation. Fable 5.2's
  weak task is `hexdump` (6/12 first attempt).
- **App results for eight more models, added 2026-11-10/11 (approved "parity" pick-up runs).** Same protocol and
  limits as every other row:
  - **Claude Opus 4.8 88/96 (92%)**, level with Opus 5.5 (93%), although it trails Opus 5.5 by 18 points on the
    function batteries: that gap is mostly QBE, which the app battery does not use.
  - **Kimi K3.1 Pro 85/96 (89%)**, two cells ahead of Kimi K3. Run on Kimi Code 2.3.1; resumed after a home
    network outage (Kimi's CLI could not refresh its login; nothing was scored meanwhile).
  - **Codex GPT-6 Sol 78/96 (81%)**, 16 cells behind Astra although the two are tied on functions: 11 of its 18
    first-attempt failures are wrong output, 4 an AArch64 `mov` of an unencodable immediate.
  - **Claude Sonnet 5 76/96 (79%) and Sonnet 4.5 54/96 (56%)**, the widest generation gap on this battery
    (Sonnet 4.5: 17 assembler rejects, 15 wrong outputs, 10 out-of-bounds accesses on the first attempt), with
    Sonnet 5.5 at 84/96. Sonnet 4.5 is now deprecated, so this record is complete just in time.
  - **Fireworks: DeepSeek V4.1 Flash 65/96 (68%), MiniMax M3 29/96 (30%), Nemotron 3 Ultra 14/96 (15%)**, at
    each model's default reasoning. MiniMax M3's largest loss is the 900 s limit (33 first attempts still
    reasoning); Nemotron's is assembler rejects (59). Within four attempts: 93, 62 and 59 of 96.
  Every first-attempt failure was reviewed by hand; one harness false reject was found and fixed (below).
- **Three samples matter.** Per-sample first-attempt scores move by up to 5 cells for the same model (Fable
  26, 27, 31); single-sample rankings of the frontier models would not be stable.
- **Microsoft MAI-Code 1.1 Flash is far behind:** 23/96 (24%) on the first attempt, 64/96 (67%) within four, and
  it is the only vendor model that failed cells outright (32; the local Kolibri-1 failed 80). Its typical errors: RIP-relative addressing combined
  with an index register (18 first attempts), duplicate labels in long programs, `.quad` in `.bss`, constants
  used before definition, programs that never exit on empty input, and swapped syscall arguments (a buffer
  address passed as the file descriptor). It never produced a correct `rpn` or `json_lint` on the first try.
- **Microsoft MAI Code 2 and MAI Code 2 Flash (Copilot, Copilot's default effort `medium`, 2 calls at once;
  2026-12-01).** **MAI Code 2: 68/96 (71%) first attempt, 96/96 within four, 1.33 attempts**, level with Codex
  GPT-5.6 Terra; asm 33/48, stream 35/48; `wc` 12/12 but `json_lint` 5/12 and `rpn` 6/12. Its 28 first-attempt
  failures: 14 assembler rejects, 9 wrong outputs, 4 out-of-bounds accesses, 1 that never exited. Median call
  67 s. **MAI Code 2 Flash: 26/96 (27%) first attempt, 72/96 (75%) within four, 2.57 attempts**: level with
  MAI-Code 1.1 Flash (23/96 and 64/96; Fisher p = 0.74 and 0.27), and like it, it fails cells outright (24).
  asm 13/48, stream 13/48; `rev_lines` 9/12, but `rpn` and `bf` 0/12. Its 70 first-attempt failures: 32 assembler
  rejects, 25 wrong outputs, 6 out-of-bounds accesses, 2 each of bad syscalls, no exit and link errors (a `.bss`
  over 1 MiB, an undefined label), and 1 GNU as cross-check reject (`.zero 0` on the stream path, a GNU as
  warning; the same answer also defines `err_text` twice, so it fails either way). Median call 56 s. Reviewed
  by hand: no harness false reject.
- **Xiaomi MiMo-V2.6-Flash-MOPD (local, FP8 on the same cluster, token budget; finished 2026-11-24): 49/96 (51%)
  first attempt, 96/96 (100%) within four**, now the best local row and the only local model to recover every cell.
  Stream 26/48, assembly 23/48. Unlike Qwen3.8-Flash-Next, the budget never bound here: none of its 63 failed
  attempts used it up. First-attempt failures are its own code: 19 wrong outputs, 13 out-of-bounds accesses, 9
  assembler errors, 2 bad system calls, and one each of output limit, link error, crash and no exit. Median call 9
  minutes, 2 calls at once.
- **Qwen3.8-Flash-Next (local, NVFP4 on the user's two-Spark cluster, token budget; finished 2026-11-22): 41/96 (43%)
  first attempt, 77/96 (80%) within four**, well ahead of the other local rows (Kolibri-1: 3/96). It does better on the
  assembly path (24/48) than on stream (17/48). The budget binds: 93 of its 123 failed attempts used the whole
  81,920-token budget on reasoning and wrote no answer (scored as timeouts, the same rule as for every
  token-budget subject); the rest are its own code (18 wrong outputs, 9 assembler errors, 2 out-of-bounds, 1 bad
  syscall). A median call took 39 minutes. Serving setup: [eval/qwen3.8-flash-next/](../eval/qwen3.8-flash-next/README.md).
- **ServiceNow Apriel-1.6-15B-Thinker (local, BF16, token budget; finished 2026-11-22): 0/96 first attempt, 4/96
  within four**, all four `rev_lines`. 339 of its 378 failed attempts were rejected by the assembler for breaking the
  format rules the prompt states (`.byte` in `.bss`, instructions in `.rodata` or `.bss`, string literals in
  `.byte`), the same pattern as Kolibri-1; the rest are out-of-bounds accesses, link errors, bad syscalls and 7
  wrong outputs. None of its calls hit the budget (all ended on their own), and the `[BEGIN FINAL RESPONSE]`
  marker never reached the scored code. A median call took 53 minutes; the battery took about a week, run to the
  end at the user's request.
- **Aleph Alpha Kolibri-1 (local, FP8, token budget) is next to last:** 3/96 (3%) on the first attempt, 16/96 (17%)
  within four, 3.78 attempts per cell; 80 cells failed outright. All three first-attempt passes are `rev_lines`
  on AArch64; within four it solves `rev_lines` (9/12), `wc` (4/12), `bf` (2/12) and `base64` (1/12), and never
  `hexdump`, `sort_lines`, `rpn` or `json_lint`. Its first attempts break the format rules the prompt states
  (`.quad 0`/`.byte` in `.bss`, data in `.text`, NASM `section .rodata` and `global _start` on the GNU path),
  invent instructions (`or w4, w4, w5`, `sub x4, x1, sp`, `mov x1, w1`, `b.read_loop`), make system calls the
  sandbox does not allow (syscall 49, reading fd 1, writing fd 0), and print wrong output. 363 calls, one
  budget hit, no infrastructure errors; ~19 minutes and ~23,900 output tokens per call (~21 tokens/s), 114 hours in all.

### Added 2026-11-11 and 11-12

Twelve more models have the full 96 cells: the five Codex models, Claude Opus 5, Fable 5 and Opus 4.7, Grok 4.5,
gpt-oss-120b on Fireworks and on Cerebras, and Qwen 3.8 27B on Cerebras.

- **Codex GPT-6.1 Terra is third of all models here: 92/96 first attempt (96%)**, behind Grok 4.6 (95) and GPT-6
  Astra (94), ahead of GPT-6.1 Sol (89), at `low` effort and about 8 s a call across its batteries. On whole
  programs the cheaper tier is not behind the dearer one, although it is on functions (206 against 216 of 224).
  GPT-5.6 Sol 80, GPT-5.6 Terra 68, GPT-5.6 Luna 31 (the one of the five that does not recover every cell: 80/96
  within four). All five ran through Codex CLI 0.167.0 at their catalog default effort.
- **The three older Claude models sit together**: Fable 5 84/96, Opus 5 83, Opus 4.7 81, all 96/96 within four,
  below Opus 4.8 (88) and Opus 5.5 (89). Their first-attempt failures are assembler rejections (10 to 14 attempts
  each), not wrong programs. Fable 5's app battery drew no safety blocks (its function battery lost 21 cells to
  them; see the cross-vendor report).
- **Grok 4.5: 76/96 (79%), 96/96 within four**, completing the Grok line on this battery: 4.5 (76), 4.6 (95),
  4.7 (89), 4.7 build-fast (89). Fifteen of its 24 failed attempts are assembler rejections, most of them a
  length constant used before its definition or `rip` combined with an index register.
- **The open-weight models do not write whole programs**: gpt-oss-120b 10/96 on Fireworks and 8/96 on Cerebras
  (32 and 34 within four), Qwen 3.8 27B 9/96 (29 within four). gpt-oss-120b's failures are assembler rejections
  (172 and 204 failed attempts); Qwen's are timeouts (260 of its 303 failed attempts hit the 900 s limit even at
  Cerebras' speed).
- **Codex GPT-6.2 Astra and Sol (2026-11-22, `low`): 91/96 first attempt each, 96/96 within four.** All 10 failed
  first attempts across the two are assembler rejections of their own code (5 each); a median call took about 20 s
  with fewer than 1,000 output tokens. GPT-6 Astra's 94/96 at the same effort is within the spread of a single
  three-sample run.
- **Codex GPT-6 Luna (2026-11-23, `medium`, its catalog default): 20/96 first attempt (21%), 79/96 within four**,
  2.57 attempts per cell; it was the last Codex model without an app row. It is below GPT-5.6 Luna (31/96) on the
  first attempt and level with it within four (80). Of its 76 failed first attempts, 53 are assembler rejections
  of its own code (x86-64 addressing it cannot encode, such as `[rip + output + r9]`), 14 wrong output, 6
  out-of-bounds accesses, 2 programs that never exit and 1 disallowed system call. No safety blocks, no
  infrastructure errors; a median call took about 31 s. Run through Codex CLI 0.171.0 (its function and hex rows
  ran on 0.157.1/0.160.0 in September and October).
- **Gemini 4 Neon High (Antigravity, 2026-11-21/22): 96/96 first attempt, the first perfect row on this battery.**
  One attempt per cell on both paths and both ISAs, all three samples 32/32; no safety-filter blocks. A median call
  took 165 s (the longest 369 s, under the 900 s limit) with about 16,000 thinking tokens. The run paused once on
  Google AI Pro's quota at 95/96 and finished after the reset.
- **Gemini 4 Hydrogen High (2026-11-15): 93/96 first attempt and 96/96 within four.** Its
  three first-attempt misses are `rpn` (two cells) and `hexdump` (one), all on the stream path: wrong output twice
  and an assembler rejection; no safety-filter blocks. A median call took 71 s.
- **Kimi K3.1 Pro Highspeed (finished 2026-11-14): 86/96 first attempt, 96/96 within four**, level with the standard
  tier's 85/96 at the same `high` effort; its 10 failed attempts are 7 wrong outputs, 2 assembler rejections and 1
  out-of-bounds read, all the model's own. The run paused twice on Kimi's usage caps and resumed on the same settings.
- **Claude Sonnet 4.6 (finished 2026-11-19): 58/96 (60%) first attempt, 72/96 within four**, the lowest Claude row on
  this battery. The cause is output length, not wrong code: 110 of its 113 failed attempts used Claude Code's whole
  32,000-token output cap and stopped with no answer written (109 of them empty). They are scored as malformed answers
  on the stream path and link failures on the assembly path, under the cut-off rule. Only 4 failures are the code's
  own (2 wrong outputs, 2 assembler errors). The cap is the CLI default, the same for every Claude model. Claude
  Ultra account, CVP caveat applies.
- **Claude Opus 4.5 (finished 2026-11-19): 91/96 (95%) first attempt, 96/96 within four**, among the best on this
  battery (Hydrogen High 93, Grok 4.6 95, Neon High 96). Its 5 failed attempts are its own code: 3 out-of-bounds reads, 1 wrong
  output, 1 assembler error. No output-cap stops, unlike Sonnet 4.6. CVP caveat applies.
- **Claude Opus 4.6 (finished 2026-11-25): 80/96 (83%) first attempt, 96/96 within four.** 10 of its 17 failed
  attempts hit the time limit; the rest are 6 assembler rejections (immediates out of range, a duplicate `_start`,
  code in `.bss`) and 1 empty-input fault. Claude Ultra account, CVP caveat applies.
- **In progress, not in the tables**: Kimi K2.7 Code Highspeed (running).

By-hand review of the new runs' failures: no harness false rejects (the record is in the cross-vendor report's
false-reject review).

## Harness integrity

- **Sandbox escape found and closed before any live run.** An adversarial review showed that a program could
  read any host file on the `asm` path: inside a `.macro`/`.irpc` body GNU as's empty paste `\()` builds
  `.incbin` without the literal name appearing, which the literal-name filter missed. Fixed (2ca76d5): the asm
  path refuses the prompt's whole "not allowed" list (macros, repetition blocks, conditionals, file inclusion,
  `.fill`, `.org`, `.comm`, ...) wherever it appears outside a string or comment, refuses backslashes outside
  literals, and runs GNU as under a 1 GiB address-space limit. The process runner itself (host-side instruction
  counter, bounds checks, syscall semantics) was reviewed and found sound.
- **Both paths accept exactly the same programs.** The same prompt goes to both paths, so any difference in
  acceptance is a fairness bug. Fixed as found:
  - the asm path now enforces the placement and constant rules the prompt states and the stream path already
    enforced (instructions only in `.text`, data only in data sections, `.bss` only `.zero`/`.space`, constants
    defined before use; 0126115);
  - the stream path accepts every label name GNU as accepts (it had refused AArch64 `lt`; 83c313e);
  - the stream path uses GNU as's bytes when keystone refuses a line GNU as accepts (1502d04e);
  - `.end`, `.arch`/`.cpu` (only at the prompt's ISA level, on both paths) and GNU's one-quote character
    literal `'c` (366f29f9).

  After the fixes, every complete recorded app answer (717) was run through both paths: they accept and refuse
  the same programs.
- **Superseded and re-run cells.** Where a fix changed a recorded verdict, the cell was moved to the run's
  `superseded/` directory and re-run from scratch under the corrected rules, never rescored by hand (details in
  each run's `ADJUSTMENTS.md`):
  - Claude Opus 5.5 `rpn.asm.aarch64.s1`: attempt 2 had passed with data in `.text`, which the prompt forbids;
    the re-run passed on attempt 1.
  - Claude Sonnet 5.5 `json_lint.stream.aarch64.s1`: attempt 1 was cut off at the refused label `lt`; the
    re-run passed on attempt 1.
  - MAI-Code `wc.stream.aarch64.s2` (refused `.arch armv8-a`) and `json_lint.stream.aarch64.s1` (refused `.end`,
    which changed the repair feedback): re-run; the first now passes on attempt 2 after a genuine failure, the
    second failed all four attempts genuinely.
  - Grok 4.6 `hexdump.asm.aarch64.s2` (2026-10-22): attempt 1 was refused at link time for `.align 16` in
    `.bss` (64 KiB on AArch64), which GNU ld accepts. With only that line changed to a 4 KiB alignment the
    recorded answer passes all 42 test runs, so this was a harness false reject. Fixed: the linker now accepts
    section alignments up to 16 MiB, on both paths (`tests/test_process.py`). The re-run passed on attempt 1.
  - DeepSeek V4.1 Flash `base64.stream.aarch64.s3` and Nemotron 3 Ultra `bf.stream.aarch64.s2`, `.s3` and
    `rev_lines.stream.aarch64.s3` (2026-11-11): the stream path still capped alignment at a page, so AArch64
    `.align 16` (64 KiB) stopped generation on attempt 1 although GNU as and the linker accept it; the 10-22 fix
    had raised only the linker's limit. Fixed: the stream path's cap is now the linker's 16 MiB, and its GNU as
    cross-check window is aligned to the largest alignment it holds (`tests/test_stream_program.py`). The answers
    were cut off at that line, so the cells were re-run from scratch: Nemotron's `rev_lines` cell now passes on
    attempt 1, the other three fail attempt 1 genuinely and pass within four. Every recorded app answer with an
    alignment above a page (17, on either path) was checked: no other verdict depends on the cap.
- **Every failure was reviewed by hand** for every model (the Copilot adapter's own transient errors, such
  as a broken stream or a network timeout, void the attempt and are retried, never scored). Kolibri-1: no false rejects. Its
  `sort_lines.asm.aarch64.s3` attempt 1 hit the same alignment limit (`.align 16`). The verdict stands, since the
  31-line program never sorts and reads with a zero length, but attempts 2-4 got link feedback instead of
  wrong-output feedback, so it was re-run from scratch under the fixed linker (2026-10-23): it failed all four
  attempts again, genuinely, and Kolibri-1's totals are unchanged. Kimi K3 (samples 2 and 3) and Grok 4.7: no false
  rejects. Claude Haiku 5.5 (2026-11-07): no false rejects in its 8 failed attempts (the four pre-run rejections
  break rules the prompt states; the four wrong outputs were checked against the spec's expected output).
  Claude Fable 5.2, Mythos 5.1 and Mythos 5.2 (2026-11-10): no false rejects in their 31 first-attempt failures,
  each checked against GNU as's own message or the stated program-format rule. The 2026-11-10/11 pick-up runs
  (Claude Opus 4.8, Sonnet 5, Sonnet 4.5; Codex GPT-6 Sol; Kimi K3.1 Pro; DeepSeek V4.1 Flash, MiniMax M3,
  Nemotron 3 Ultra): one false reject (the stream alignment cap above); every other pre-run rejection is GNU as's
  own error or a rule the prompt states (`rip` combined with another register, data directives in `.bss`,
  constants used before their definition, prose inside the code), and the runtime failures (wrong output, an
  exit status of 0 for an invalid document, runaway output past the 1 MiB limit, a write into the program's own
  code) were checked against the tests' expected output. No refusals.

## Raw machine code: the opt-in hex path (Codex GPT-6 Astra)

The asm and stream paths still hand the model's text to an assembler. The opt-in `hex` path removes it: the
model writes the whole program as machine code (AArch64 32-bit instruction words, x86-64 instruction bytes) and
data bytes, in a fixed layout the prompt states (code at 0x400000 = the entry point, data at 0x500000, the
task's zeroed area at 0x600000). There are no labels or directives besides `.text` / `.data`, so every branch
offset, address and immediate is the model's own arithmetic; the harness copies the bytes into place unchanged
(`bca.liveeval.hexpath`), runs the same tests, and returns the same failure messages plus a disassembly of the
model's bytes. Run `eval/runs/apps-hex-astra-20261001-174623` (sample 1, both ISAs, up to 4 attempts):

| Task | x86-64 | AArch64 | instruction lines (x86-64 / AArch64) |
|---|---|---|---|
| wc | pass, 1st | pass, 1st | 61 / 55 |
| rev_lines | pass, 1st | pass, 1st | 45 / 48 |
| hexdump | pass, 1st | pass, 1st | 84 / 92 |
| sort_lines | pass, 1st | pass, 1st | 75 / 92 |
| rpn | pass, 1st | pass, 1st | 166 / 155 |
| base64 | pass, 1st | pass, 1st | 68 / 72 |
| bf | pass, 1st | pass, 1st | 113 / 105 |
| json_lint | pass, 1st | pass, 2nd | 251 / 252 |

**15/16 on the first attempt, 16/16 within four**, against 32/32 for Astra's sample 1 on asm + stream. The one
miss was a single hand-computed branch: `json_lint` on AArch64 jumped past the end of the code (`b` with offset
0x26c words) and never exited on empty input; the repair listing showed the target, and attempt 2 changed only
that word. Round-1 functions on the same path: 15/16 first attempt, 16/16 within four (run
`eval/runs/hex-astra-20261001-165154`). The same path also produced a working text editor with no assembler
anywhere (`demo/editor-hex/`, fourth round). This section is one model and one sample per cell; the hex
path across 20 models, functions and whole programs, is in [live-model-eval-hex.md](live-model-eval-hex.md).

## Limitations

- One run per model and date; 3 samples per cell. CLI defaults for effort, as in the function batteries (Astra
  ran at Codex's default, low).
- The stream path cannot accept forward references to constants (`msg_len` used before `msg_len = . - msg`);
  the prompt states the rule for both paths and both enforce it, but it is a restriction GNU as does not have.
- Tests are fixed and public in this repository; the repair feedback reveals at most the first failing test's
  stdin excerpt and a 160-byte output window per round.
- The Claude rows and the Codex Daybreak Blue rows carry the CVP / Daybreak caveat above.
