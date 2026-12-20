# Cross-vendor live eval: how the subjects are made comparable

> **Account caveat (Claude results).** Every Claude run in this repository used a Claude Ultra subscription (formerly Max 20x) enrolled in Anthropic's **Cyber Verification Program** (relaxed cyber safeguards for verified security researchers; confirmed active 2026-09-28). Claude's safety classifiers are less restrictive on this account than on one without CVP, so refusal rates here are likely lower, and pass rates likely higher, than a non-CVP org or subscription would see on this machine-code work. Treat Claude numbers as an upper bound for non-CVP accounts. The ChatGPT account used for Codex is enrolled in OpenAI's equivalent **Daybreak** program at the **Blue** tier only (no Daybreak Red / `*-cyber` models); only the Codex Daybreak Blue rows (the `gpt-daybreak-blue-latest` alias, retired 2026-12-18) are known to have had Daybreak treatment: the harness never switched Daybreak on for any other Codex model, so those rows most likely reflect an ordinary account. The Kimi, Google and xAI accounts have no known equivalent enrolment.

Adapters: `bca/liveeval/vendor_base.py` (shared), `vendor_codex.py`, `vendor_kimi.py`, `vendor_agy.py`,
`vendor_grok.py`, `vendor_copilot.py` (+ `copilot_driver.mjs`), the direct-API adapters `vendor_foundry.py` and
`vendor_fireworks.py`, the local ones `vendor_local.py` and `vendor_vllm.py`, registry `vendors.py`. A subject is
`<vendor>:<model>` (`codex:gpt-6-luna`, `kimi:kimi-code/k3`, `agy:gemini-3.8-flash-high`, `grok:grok-4.7`,
`copilot:mai-code-1.1-flash`) or a Claude model (`opus`, `claude-sonnet-5-5`, `claude-fable-5-1`, ...). Built and
verified 2026-09-28 against claude 2.1.284, codex 0.157.1, kimi 2.1.1, agy 1.2.12 and grok 1.0.41 (Grok Build;
pinned binary, see below); GitHub Copilot added 2026-09-30 (CLI 1.0.89 driven through the Copilot SDK 1.0.15); kimi 2.3.1 re-audited 2026-10-23 for Kimi K3.1 Pro (one new bookkeeping record in its request log, now checked; otherwise identical).
Codex was updated to 0.160.0 on 2026-10-01 and re-audited before use (same request recorder, gpt-6-luna and
gpt-6-astra: still zero tools, SYSTEM_PROMPT and the prompt only, 48 input tokens for a one-line prompt); the
committed Codex runs used 0.157.1, and each result records its CLI version. Later audits, each before first use:
Codex 0.167.0, Antigravity 1.5.3 and Copilot CLI 1.0.107 with SDK 1.0.29 (all 2026-11-07; the older Copilot pair
is still accepted). The audited versions live in each adapter's `audited_versions`.

## Accounts and plans

Every CLI subject ran on one consumer subscription per vendor, logged in through that vendor's own CLI, with no
API keys and no second account for any vendor. The exceptions are the direct-API routes: Azure AI Foundry
(`foundry:`) runs on the user's pay-as-you-go Azure subscription, signed in with `az`, Fireworks.ai
(`fireworks:`) uses an API key on the user's prepaid account ($51 of credit), and Apple Foundation Models (`apple:`) run on
the user's Mac; see [Direct API routes](#direct-api-routes-foundry-fireworks) and [Apple Foundation Models](#apple-foundation-models-apple).

| Vendor / CLI | Plan | Safety program | Limits seen in these runs |
|---|---|---|---|
| Anthropic / Claude Code | **Claude Ultra** (formerly Max 20x) | Cyber Verification Program (relaxed cyber safeguards) | none hit |
| OpenAI / Codex CLI | **ChatGPT Pro 100** since 2026-10-04 (**Plus** before; every committed Codex run used Plus) | Daybreak, Blue tier (no Red / `*-cyber` models) | the 5-hour window, once (Astra's app battery); weekly not reached |
| Moonshot / Kimi Code | **Kimi Allegretto** | none known | a 5-hour window (~125-160 calls), a 7-day window on Code usage (reached 100% on 2026-09-29, 10-04 and 10-11) and monthly credits; the 7-day window is the binding one (see below) |
| Google / Antigravity | **Google AI Pro** since 2026-11-06 (**AI Plus 2 TB** before; every reported Antigravity run used Plus) | none known | on Plus, ~75 calls per week, per account (not per model); on Pro, a Gemini 4 Argon High run stopped on quota at 181 calls |
| Microsoft / Azure AI Foundry API | **pay-as-you-go** (Global Standard, serverless) | Azure's default content filter (`Microsoft.MAIDefault`, `Microsoft.DefaultV2`) | a per-model spend cap in the harness ($25; raised to $28 for MAI-Thinking-1); token-rate 429s at 2 parallel jobs for DeepSeek |
| xAI / Grok Build | **SuperGrok** (Grok Ultimate from 2026-11-14; every Grok row so far ran on SuperGrok) | none known | weekly included usage ~70% at most (app calls cost ~0.4% each); not exceeded, no paid credits used |
| GitHub / Copilot CLI | **GitHub Copilot Pro** (1,500 AI credits a month, billed per token) | none known | the September credits, spent 2026-09-30 (overage off; resumed after the monthly reset) |
| Fireworks.ai API | **pay-per-token**, prepaid ($51, plus $50 on 2026-11-10) | none known | a per-model spend cap in the harness; a whole-account stop on the ledger |
| Cerebras Inference API | **pay-per-token**, prepaid ($60 in all, 2026-11-11) | none known | a per-model spend cap; per-minute token limits (HTTP 429) on Qwen 3.8 27B, which was re-run two calls at a time |
| Mistral / Vibe CLI (agent-harness study only) | **Mistral Pro**: a $300 monthly Vibe Code allowance (the plan's separate $30 API allowance was not used by Vibe) | none known | none hit ($141 of the Vibe allowance used by 2026-11-12) |
| Mistral API (`mistral:`, tool-free) | **Mistral Pro**'s separate $30 monthly API allowance, pay-per-token | none known | a per-model spend cap in the harness, booked at the higher published prices: Large 4 $42.70 booked (~$27 real, November); Medium 3.5 $7.95 booked over 785 calls (~$5.5 real: $2.84 in November by the account's usage page, ~$2.7 in December at the measured real/booked ratio of 0.67), its long and adversarial batteries finished on December's allowance |
| Meta / Muse Code CLI (agent-harness study only) | Meta AI account, **no subscription allowance**; the `-contributor` model in Meta's contributor tier (sessions shared with Meta) | none known | none hit |

Plan tier matters: it decides which models are available (e.g. Kimi's high-speed model needs a higher tier)
and how quickly a full battery can run, and the safety programs change refusal behaviour. Results describe
these accounts, not every account on each service.

## The contract every subject meets

| | how | verified by |
|---|---|---|
| Same prompts | the harness system prompt and task prompt, byte for byte | each CLI's own record of the request (below) |
| No tools | every tool the CLI can offer is switched off | the request's tool list, checked on **every call**; a call that shows a tool, a tool call, an unknown/malformed event or an unverifiable request is an `isolation:` error that aborts the run (never scored) |
| No state | a private temporary home per call holding only copied credentials; empty temp workdir; allowlisted environment | nothing written to the real config homes except a refreshed token (validated, one refresh at a time) |
| Same scoring | identical pipelines, repair rounds, attempt limits and per-battery timeouts | replay of all 1852 recorded answers streamed vs whole: 0 verdict differences |
| Refusals | a safety block by any vendor is a scored `refusal` attempt; no vendor-internal retry or fallback is credited | per-vendor refusal signals (below) |
| Model identity | the model that served the call when the CLI reports it; otherwise shown as "(requested; not reported)" | summaries label it |
| Version pin | a CLI adapter runs only on the CLI version it was audited against (Claude Code excepted, below); an API adapter checks the deployment's model, version and SKU | an upgraded CLI aborts the run until re-audited |

## Per vendor

| | Claude Code (`claude -p`) | Codex (`codex exec`) | Kimi Code (`kimi -p`) | Antigravity (`agy -p`) | Grok Build (`grok --single`) | GitHub Copilot (SDK → `copilot --headless`) |
|---|---|---|---|---|---|---|
| tools off by | `--tools ""`, no MCP/settings/plugins | a stripped copy of the model's catalog entry (`model_catalog_json`) + config switches; feature flags alone left 9 tools in | agent file `tools: []`, `subagents: []` | custom agent excluding default components; `manage_task` cannot be removed (agy bug #1015), calling it aborts the run | custom agent (`promptMode: full`, no default tools), hosted web/X search disabled; a private `HOME` too, since grok otherwise reads `~/.claude` and `~/.cursor` config | a Copilot SDK session: system message replaced, `availableTools: []`, every tool source excluded, built-in GitHub MCP server disabled, every permission rejected. `copilot -p` could not do it: it always sends Copilot's own 17-28k-char system prompt, `--available-tools=` restricted nothing (18 tools sent), a custom agent's `tools: []` left `skill` and `sql` |
| request evidence | CLI debug log: `tools: []`; system/message contents not visible | request captured at a local recorder: `tools: []`, only SYSTEM_PROMPT + prompt, 48-58 input tokens for a one-line prompt (was ~4000); every call also guarded by an input-token bound | kimi's session record (`wire.jsonl`): tools hash of `[]`, system prompt hash = SYSTEM_PROMPT, message count checked | agy's conversation record (protobuf `gen_metadata`) | request captured at a local recorder (no `tools` key; server echoes `tools: []`), then grok's per-call session record: empty tool definitions, system prompt = SYSTEM_PROMPT, one model call, input tokens bounded | the runtime's own debug log of the wire request, per call: system prompt = SYSTEM_PROMPT, the prompt verbatim, no `tools` key, empty tool fingerprint, `tool_count` 0; plus the stream's request capture (0 tools, one system segment `agent_replacement`); one model call; input tokens bounded |
| extra context the model sees | ~350 tokens added by Claude Code (content not visible to us) | none found | a date reminder (227 chars) and an "auto permission mode" note (508 chars) | `<System Prompt>` / `<USER_REQUEST>` wrappers, a local-time line, a "model setting changed" note | an empty first user message; ~1152 tokens of server-side context xAI adds itself (not visible); the prompt's final newline is trimmed | none in the request (the runtime's `<current_datetime>` prompt prefix is removed by a hook); the Anthropic path trims the prompt's final newline; Grok models add ~1500 tokens of server-side context (not visible) |
| served model reported | yes (per message; fallbacks flagged) | no, except a cyber reroute (scored as refusal) | no (the id sent is recorded) | no (the request echoes the id) | yes, from the response (`grok-4.7` is served as `grok-4.7-build`); any other model is a fatal reroute | yes, per call (model.call_start / usage / message); a model switch (rate-limit auto switch, "refusal fallback") is a fatal reroute |
| default effort (runs use CLI defaults, as the Claude runs did) | CLI default | pinned per model since 2026-10-04: astra and daybreak-blue low; luna, sol and gpt-5.5 medium (the defaults recorded for their committed runs; see below) | per model, from the CLI's catalog (`high` for K3 and K2.8; `max` for K3.1 Pro when it ran, since changed to `high`) | encoded in the model id (`-high`, `-low`) | high (served effort recorded; a mismatch is fatal) | per model (medium seen for GPT, MAI and Claude; high for Kimi K3 and Grok 4.7); served effort recorded, a requested effort must be served (fatal otherwise) |
| refusal signal | `stop_reason: refusal`; fallback turned off (`switchModelsOnFlag: false`) | cyber/bio policy errors, content_filter, cyber reroute | `provider.filtered` ("Provider safety policy blocked the response.") | content-filter / safety finish reasons | HTTP 403 content-safety blocks (account 403s stay errors), `stopReason: refusal` | `finishReason: content_filter` (Anthropic `refusal` is normalised to it), `contentFilterTriggered`, an OpenAI-style `refusal` field |
| text delivery | streamed, killed on an early abort | one message | one message | streamed, but not killed on an early abort (its request record is written at the end of the turn) | streamed, not killed early (session record written at the end of the turn) | one message, handed over after the call is verified |

**Codex effort is pinned (2026-10-04).** Without `--effort`, the Codex CLI uses the effort in its *live*
model catalog, and that default follows the ChatGPT plan: for `gpt-6-astra` it is medium on Pro 100. The
adapter recorded the default from the CLI's offline *bundled* catalog, because each run describes its subject
before the first call fetches the live one. So the committed records ("cli-default (low)" for Astra and
Daybreak Blue, "cli-default (medium)" for Luna, Sol and GPT-5.5) show the bundled default, not a
server-confirmed setting. Those runs were all made on ChatGPT Plus. A calibration on 2026-10-04 re-sent four
historical first-attempt Astra prompts at a pinned low and a pinned medium. The original runs' reasoning tokens
were nearer low in three cells and tied in the fourth:

| Cell | Original | Pinned low | Pinned medium |
|---|---|---|---|
| base64.hex.aarch64 | 1,006 | 1,034 | 1,226 |
| wc.hex.x86_64 | 655 | 744 | 859 |
| rpn.stream.x86_64 | 136 | 117 | 116 |
| sort_lines.asm.aarch64 | 153 | 186 | 257 |

That is consistent with low, but medium costs Astra only 15-40% more reasoning here, so it is evidence, not
proof. From 2026-10-04 every Codex call passes its effort explicitly. Known models default to the pins above
(`CODEX_PINNED_EFFORT`), any other model must be given `--effort`, and each call records the effort it ran at
("low (pinned)" or "... (requested)").

**More Codex pins (2026-11-11).** Five more models run at their catalog default, pinned the same way: `low` for
`gpt-6.1-sol`, `gpt-6.1-terra` and `gpt-5.6-sol`, `medium` for `gpt-5.6-terra` and `gpt-5.6-luna` (Codex CLI
0.167.0, ChatGPT Pro).

**Kimi Code 2.5.3 (re-audited 2026-11-11).** The CLI updated itself at a new `kimi login`. The audit found one new
wire event (`environment.set_binding`) and a tool-selection catalogue event (`tool_select.initialized`), both
bookkeeping; the adapter accepts them only while the request's `toolSelect` is off. The catalog default effort for
`k3.1-pro` moved from `max` to `high`, which is why that model's function batteries were re-run
([effort report](live-model-eval-effort.md)). Each Kimi attempt now records the effort it ran at.

**Antigravity 1.5.7 (re-audited 2026-11-12, `eval/audits/agy-1.5.7-20261112`).** The CLI updated itself at a new
sign-in. One real call through the adapter, with the version pin lifted for that process, showed the same events,
step types and request record as 1.5.3: the request declares only `manage_task`, the system instruction is exactly
ours, and the user turn matches the wrapper. 1.5.7 made Auto the default agent mode for headless runs; the adapter
pins Default (the recorded request is identical in both). After a reboot agy kept its sign-in in a token file
because the keyring was unusable; the adapter now copies that file into each call's private home when it exists and
copies a refreshed token back, as for every other CLI's credential file.

**Claude Code 2.1.323.** The CLI updated itself during the reboots of 2026-11-12. The Claude adapter has no version
pin (each call is checked from the CLI's own log: `tools: []`, the served model); every attempt records its
version, and rows that span 2.1.322 and 2.1.323 say so.

**One call is one model call, on every route (audited 2026-11-12).** Claude Code continued calls that stopped on
`max_tokens`: it injected a user turn ("Output token limit hit. Resume directly ... Break remaining work into
smaller pieces.") and called the model again, until the model finished or the time limit hit, on every version seen
(2.1.285 to 2.1.323). 117 attempts in 46 cells were affected, mostly Claude Sonnet 4.6 and whole programs in hex; 5
of them had passed. The Claude adapter now stops at the first `max_tokens` stop and scores what was written within
the cap, the rule the Copilot adapter already followed for its runtime's continuation, and fails closed on any other
user turn; all 46 cells were superseded and re-run. Every other route was checked from its recorded calls:
Codex shows one turn and one answer item in all 4,217 recorded attempts; Antigravity reports one turn in all 359
that reached a result; Grok Build and Copilot already fail closed unless there is exactly one model call (Copilot
stops its own continuation as above); Muse Code runs one model step (its guard resamples are disclosed in the
agent-harness report); Vibe's four turns are part of that study by design; the direct APIs send one request each.
Kimi Code made a second or third request in 12 of 1,768 attempts, every one a retry after `APIConnectionError`
before any answer arrived (a transport retry inside the CLI; the model answered the prompt once). They stand.

**Large prompts.** A repair prompt can exceed Linux's 128 KiB limit on one argument. Since 2026-11-11 a prompt over
100 KB goes on stdin for Claude Code and Codex (byte for byte the same text) and through a prompt file for Copilot,
Vibe and Muse; Kimi, Grok and Antigravity take the prompt only as an argument, so a larger prompt is refused as an
isolation error before any call is made. None has occurred outside Claude Code.

## Agent-harness studies (`vibe:`, `muse:`)

Mistral Vibe and Meta Muse Code cannot meet the contract above: Vibe always sends tool definitions and its own
agent prompt, and Muse Code always sends its own 60,000-character agent prompt. Their models are therefore measured
inside the vendor's harness and reported apart, never in the tables this document covers. What each adapter does
and checks (private home, every tool denied or none sent, our system prompt embedded or appended, the request
verified from the CLI's own export or event log, fail-closed on any tool that runs) is in
`bca/liveeval/vendor_vibe.py` and `vendor_muse.py`, and the results in the
[agent-harness report](live-model-eval-agent-harness.md). Run directories and subjects named `vibe_`, `muse_` or
`effort-study` are skipped by every table generator.

## Direct API routes (`foundry:`, `fireworks:`, `cerebras:`)

`foundry:<deployment>` (`vendor_foundry.py`) calls an Azure AI Foundry deployment's chat-completions API over
HTTPS, streaming; `fireworks:<model id>` (`vendor_fireworks.py`) is the same adapter pointed at Fireworks.ai's
serverless API, and `cerebras:<model id>` (`vendor_cerebras.py`, added 2026-11-11) at Cerebras
Inference's (`api.cerebras.ai`; gpt-oss-120b and qwen-3.8-27b; checked live with one call per model: OpenAI-style
stream, exact model ids, `reasoning` deltas, usage in the last chunk). There is no CLI and no local home, so the
contract is met differently:

- **Same prompts, no tools:** the request body is built by the harness itself: `messages` = the harness system
  prompt and the task prompt, byte for byte; `stream: true` with usage; no `tools` key, no sampling fields and
  no `max_tokens`. `--effort` adds `reasoning_effort`; without it nothing is sent (recorded "model-default").
  DeepSeek-V4-Pro ran at `high`, because the API default returned no reasoning (a 12-cell smoke test: 4/12 at the
  default, 10/12 at high).
- **Model identity:** every streamed chunk that names a model must name the deployed model; anything else is a
  fatal reroute. One exception, listed per model: Qwen 3.8 Max on Fireworks streams its display name, and exactly
  the display name Fireworks' model API gives it ("Qwen 3.8 Max") is accepted. A tool call in the stream fails
  closed (`isolation:`).
- **Output cap:** we never send `max_tokens`. On Foundry, `finish_reason: length` fails closed. On Fireworks it means
  the model spent the service's own default output cap (undocumented: 65,536 tokens for MiniMax M3 and
  DeepSeek V4.1 Flash, 32,768 for Nemotron 3 Ultra) without finishing, almost always all of it on reasoning, and it
  is scored as a timeout, as a vLLM model's token budget is. The cap is never raised for one model.
- **Refusals:** a content-filter block (an HTTP 400 `content_filter`, a `SafetyBlockedError` event or
  `finish_reason: content_filter`) is a scored refusal.
- **Deployment checks (Foundry):** the deployment's model, version, SKU (Global Standard only) and content-filter
  policy are read with `az` and recorded with each result; there is no Azure resource name in the run data.
- **Cost:** each call is priced from the public Azure (or Fireworks) price list and charged to a per-model ledger
  (`~/.local/state/bca/foundry-spend.json`). A call is refused before it is sent if its worst case would cross
  the cap ($25 a model by default, `BCA_FOUNDRY_CAP_USD`), and that stop is fatal. Rejected requests (HTTP 429)
  cost nothing. A call that ends without a usage report (a timeout) is booked at the worst case on Foundry; on
  Fireworks it is booked from what it streamed (about one token per delta, measured: 624 deltas for 621 tokens),
  times 1.25 plus 2,048 tokens. The Fireworks runs also had a whole-account stop at $50 on the ledger.
- **State:** one independent HTTPS request per call; nothing is carried between calls.
- **Mistral's API (`mistral:`, `vendor_mistral.py`)** is the same adapter pointed at `api.mistral.ai`, with the same
  contract (no tools, sampling fields, `max_tokens` or effort) and the same ledger and cap, booked at the higher of
  the published prices. Large 4 streams its reasoning inside `content` as thinking chunks (recorded, never scored);
  Medium 3.5 at the API's default returned no reasoning tokens in any of its 783 attempts, whereas Mistral Vibe runs
  it at thinking level `high`, so its tool-free and Vibe rows differ in reasoning as well as harness. Mistral 5 Flash
  and Nano (2026-12-18) run the same way, at the API default, booked at the listed price +10% (the pricing page does not
  name its tier and adds 10% for regional endpoints); both stream reasoning as separate thinking content, and Vibe again
  runs them at `high`. A transient "Model is not available" (engine error 3800) is fatal and the run resumes.

## Apple Foundation Models (`apple:`)

In the result tables, `apple:pcc` (Private Cloud Compute, Apple's servers) is a vendor row and `apple:system` (the
on-device model, on the user's Mac) is a local row (`eval/model_names.py`, `ON_DEVICE`).

`apple:system` (the on-device model, AFM 3 Core Advanced, 8,192-token context; macOS 27.2, FoundationModels
2.1.14) and `apple:pcc` (Private Cloud Compute) are called through Apple's `fm serve`, an OpenAI-style
chat-completions server on a Unix socket on the user's Mac, reached from this machine through an SSH local forward.
The adapter (`vendor_apple.py`) reuses the `foundry:` request and stream handling:

- **The request is ours:** `[system: SYSTEM_PROMPT, user: prompt]`, streaming, no tools, no sampling fields, no
  `max_tokens`, and no `reasoning_effort` unless `--effort low|medium|high` is given (PCC only; round 1 ran
  without it, with 0 reasoning tokens on every attempt). PCC reports 0 reasoning tokens even when it reasons; the
  hidden reasoning is counted in `completion_tokens`. The Mac session checked that `fm serve` builds a session with exactly these two entries; Apple's chat
  template adds about 56 tokens. Sampling is the framework's random default.
- **On-device governor** (the Mac session's `fm_serve`, not ours to change): 30 calls a minute, one call at a
  time, a 120 s limit per call (scored as a timeout; stricter than the 180 s round-1 limit) and a 3,072 MB cap on
  the inference service's memory. Its memory pause ("Do not retry automatically") stops the run (fatal).
- **PCC** is Apple's raw `fm serve`, with no governor: the adapter paces itself to one call start every 2 s, and the
  harness's own time limits apply. `fm serve` answers with `Connection: close`, so `http.client` hands the
  socket to the response; the time limit shuts down that socket directly (fixed 2026-11-09, after one PCC answer
  streamed for 11 minutes past the 180 s limit). Closing the socket does not cancel the request at PCC. PCC has a daily per-person quota (no published size or reset time); its
  `insufficient_quota` error stops the run (fatal), because `/health`'s quota flags stayed false after it ran out.
- **Context and refusals:** an HTTP 500 "exceeded the model's context size" is a scored `context_limit` attempt;
  an HTTP 500 naming a guardrail is a scored refusal, whether it arrives as the HTTP status or, once streaming
  has begun, as a final SSE error event (PCC round 1: two refusals of the second kind, on one cell; before
  2026-11-09 they were retried as infrastructure errors).
- **Cost:** none; the endpoint must be a loopback address.

## Local models (`local:<model>`)

Open-weight models run on this machine, an NVIDIA DGX Spark (GB10, 128 GB unified memory), through Ollama
0.30.10 in its own container (`bca-ollama`, bound to 127.0.0.1:11435; `OLLAMA_NO_CLOUD=1`, so no request
can be forwarded to ollama.com; `OLLAMA_NUM_PARALLEL=1`). The weights come from an existing Ollama model
volume mounted read-only. No plan quota applies.

| | Local (`vendor_local`, Ollama `/api/chat`) |
|---|---|
| tools off by | construction: the harness sends the request itself; no `tools`, no `format` |
| request | `[system: SYSTEM_PROMPT, user: prompt]`, `stream: true`, options = `{num_ctx}` only |
| context | set explicitly to min(native, 65536): Ollama's default would truncate silently. A call whose prompt plus answer reached the window fails closed |
| sampling | each model's own Modelfile defaults, recorded per run (the analogue of a CLI's default settings); no effort knob |
| served model | the stream's model name, and after each call `/api/ps` must show the requested model under the digest recorded at setup with our context length; anything else is fatal |
| reasoning | a `thinking` field or a leading `<think>` block is recorded in notes, never scored |
| thinking on/off | per subject, by spec suffix: `local:<model>@think` / `@nothink` sends Ollama's `think: true / false` (only for a model whose `/api/show` capabilities list `thinking`, else fatal); no suffix sends nothing and the model's template default applies (recorded as `model-default`). The two variants are separate subjects with their own directories and table rows. With `@nothink`, any reasoning returned fails the call closed (the server did not honour the request); with `@think`, a call without reasoning is noted. Reasoning tokens count against the context window (Ollama's `eval_count` includes them) |
| server | `BCA_OLLAMA_URL` picks the server for a run: `bca-ollama` at 127.0.0.1:11435 (the read-only ZebethRadio volume) or `bca-ollama2` at 127.0.0.1:11436 (a writable volume for models downloaded for this eval, same image and settings) |
| timing | calls are serialised per server (file lock); the per-call clock starts once the lock is held and the model is resident (weights are warmed up outside the timed call). Run with `--jobs 1`: a cell's recorded wall time otherwise includes waiting for the lock (timeouts are unaffected) |
| version | the server version must be an audited one (0.30.10) |

Models: `qwen3:30b-a3b-instruct-2507-q8_0` (Qwen3 30B-A3B Instruct 2507, mixture of experts, 3B active,
Q8_0, context 65536 of a native 262144; Modelfile sampling temperature 0.7, top_p 0.8, top_k 20) and
`qwen2.5:14b` (Q4_K_M, native context 32768; Ollama's default sampling). Added on `bca-ollama2`:
`qwen3-coder-next:q4_K_M` (80B total / 3B active; it never thinks, so no suffix) and `qwen3.6:35b-a3b-q8_0`
(35B / 3B active; thinks by default, run both `@nothink` and `@think`). These are quantised open-weight
models on a single desktop-class machine: their results say what such a setup can do, not what the same
models do at full precision on a provider's servers. `qwen3-coder-next:q4_K_M` was removed from the volume
on 2026-10-04 to make room for Kolibri-1; its results stay committed, and a re-run would download it again.
`qwen3.6:35b-a3b-q8_0` (Ollama ID `0218f872e86b`) was archived to network storage on 2026-10-10 (its runs
are complete); restoring its `manifests/` and `blobs/` into the volume brings back the exact weights tested.

**vLLM-served models (`vllm:<model>`, `vendor_vllm`).** For models Ollama cannot run, the same contract holds
through vLLM's OpenAI-compatible server. The request is `POST /v1/chat/completions`, streamed, with
`[system: SYSTEM_PROMPT, user: prompt]` and no `tools`, `tool_choice`, `response_format` or sampling fields,
so sampling is the checkpoint's `generation_config.json`. `--effort` maps to
`chat_template_kwargs.reasoning_effort`. The served model must be listed by `/v1/models` and named by every
stream chunk, the server version must be an audited one (0.29.0), and a call ending with
`finish_reason: length` reached the context window and fails closed. Reasoning arrives in separate deltas (or a
`<think>` block) and is recorded, never scored. A tool call fails closed. Calls are serialised per server as
for Ollama. First model: Aleph Alpha's Kolibri-1 (78.1B total / 3.46B active, FP8, Apache 2.0). It runs in
`bca-vllm-kolibri`: the official vLLM 0.29.0 arm64 image plus Aleph Alpha's `aleph-alpha-inference` 1.0.0
plugin (their own image is x86-only). The server binds 127.0.0.1:8000, the weights come from the
`bca-hf-models` volume, `HF_HUB_OFFLINE=1` is set, and a reasoning parser is on with no tool parser.

**The user's DGX Spark cluster (from 2026-11-16).** Qwen3.8-Flash-Next, MiMo-V2.6-Flash-MOPD, Muse Glimmer 30B and
Mistral 5 Nano Preview are served by the Aurora SRE session behind a LiteLLM gateway, with the same contract and a
bearer key read from a 0600 file (endpoint and key kept out of the repo). The gateway hides `/version` and
`max_model_len`, so the operator's stated values are recorded as declared, not observed, and must still be an audited
version: NVIDIA's `0.31.0+88641915.nv26.10` (2026-11-16), and for Mistral 5 Nano Preview Mistral's preview fork
`0.1.dev1+g16916ca8d.d20261218` with a one-line local GB10 (SM 12.1) patch (2026-12-19; experimental serving, audit in
`eval/audits/nemochonk-nano-20261219`). Each runs in token-budget mode with the operator's agreed number of calls at once
(`BCA_VLLM_SLOTS`). A server-side tool parser may be on; no tools are ever sent, and a tool call fails closed.

**Token-budget mode (`vllm:<model>@budget`, `bca.liveeval.token_budget`), decided 2026-10-05.** Kolibri-1
generates about 30 tokens/s on the GB10. At its default (high) reasoning effort it spent about 3,000 tokens
on a trivial function. Under the wall-clock limits, 13 of the first 15 round-1 attempts timed out at 180 s
(run kept as `kolibri-untuned-trial-r1-*`, not reported). The vendor models are served at 100-300
tokens/s, so those limits never constrained how long they reasoned: in round 1 one used 27,661 output
tokens in a single call. A local subject in budget mode is therefore limited by output tokens, reasoning
included, not by time. Each battery's budget is the largest output any vendor model produced for one call
in it (measured over all committed vendor attempts), rounded up:

| Battery | Most any vendor model used | Budget |
|---|---|---|
| round1 | 27,661 | 32,768 |
| round2 | 39,297 | 49,152 |
| long | 44,729 | 49,152 |
| adversarial | 22,159 | 24,576 |
| apps | 76,794 | 81,920 |

The budget is sent as `max_tokens`. Reaching it is a timeout, recorded and scored as one, with the same
error text, so repair prompts are unchanged; the call's notes record the budget. A wall-clock ceiling
(budget / 8 tokens/s + 300 s) still guards against a hung server. The server runs with
`--max-model-len 131072`, so prompt plus budget always fits (Kolibri supports 1M); a call that stops at
the context window short of its budget still fails closed. The model keeps its default sampling and
effort. Budget-mode results are a separate subject and table row: they measure what the model does given
the vendor models' thinking room, not at their speed.

**Kolibri-1's serving setup.** Tried on 2026-10-04/05 to fix the speed:
- **Expert-layer backends** via `--moe-backend`: `triton` 31.9 / 27.8 tok/s, `marlin` 29.9 / 27.3; `b12x`,
  `flashinfer_cutlass` and `cutlass` fail to start on this model and GPU.
- **Tuned Triton config** for its expert-layer shape (`E=384,N=512`, FP8 128x128 blocks, which ships for no
  GPU): batch size 1 tuned on the GB10 by vLLM's `benchmark_moe.py` (tuning batch size 2048 here was
  stopped, its slowest configurations ran ~49 s each); the 2048 entry borrowed from vLLM's shipped
  `E=256,N=512` B200 config, with `num_stages` 4 -> 3 for the GB10's smaller shared memory. Result:
  35.3 / 28.2 tok/s.

- **A GB10-native vLLM build** (2026-10-06): `eugr/spark-vllm:nightly-20261002`
  (`sha256:d8686cc0da9de31df2df477cebbb3f7f473ac771c8be1c0774f94e477d35220b`, vLLM
  `0.30.1rc1.dev565+g8e58ac22a`, sm_121), reported on NVIDIA's forum at ~48 tok/s for other MoE models,
  plus the same plugin (`--no-deps`, as it pins vLLM < 0.30), same flags and the same tuned config (the image
  ships GB10 configs for E=256 and E=512, not 384). Same API (version, `max_model_len`, `reasoning`
  deltas, `finish_reason`), but 35.2 / 28.2 / 28.2 tok/s over 1,024 tokens and 28.1 / 28.1 over 4,096,
  against 30.4 / 28.3 on the current stack measured just before. No gain, so it was not adopted and is not
  in `AUDITED_VERSIONS`.

The kernels are not the bottleneck; the tuned config is kept, and it changes kernel speed only, never
outputs. **Stack per battery:** every Kolibri battery runs on the official vLLM 0.29.0 image + plugin
1.0.0 + tuned config.

**The tuned config was lost, restored and re-measured (2026-11-13).** It lived in a `/tmp` scratchpad and went with
the power loss of 2026-11-12, so Kolibri's hex functions (2026-11-13) ran on vLLM's default config for that shape
(same image, weights and flags; speed only, and budget mode has no wall-clock limit). The original file was then
rebuilt verbatim from the session transcript that made it and is kept in the repo, `eval/kolibri-tune/` (with
PROVENANCE.json, tune.sh, serve.sh, run_tuner.py and a re-tune for comparison). Measured with October's exact method
(`bench.sh`: two non-streamed 1,500-token calls, prefill included, first call right after startup) on 2026-11-13:
vLLM default 48.5 / 48.7 tok/s, the original config 47.8 / 47.4, the re-tune 45.2 / 45.9. The same image and
default config gave 31.9 / 27.8 in October, so the platform itself got faster (the machine moved from kernel 6.17 to
7.0 and a newer driver on 2026-11-12) and the tuned config no longer adds speed. It is still the one served, for
parity with every earlier Kolibri battery; nothing scored depends on it.

## Operations notes, 2026-11-13/14

- **Pinned CLI binaries.** Three vendor CLIs updated themselves during the November runs (Muse Code 1.4.15 ->
  1.4.18 -> 1.4.20, agy 1.5.3 -> 1.5.7, Claude Code 2.1.322 -> 2.1.323 -> 2.1.325). The adapters refuse a version
  they were not audited against, so each update stopped runs until a re-audit, and Claude Code's went unnoticed
  until one. The eval now runs a frozen copy of each (`eval/pins.json`: Muse 1.4.20, agy 1.5.7, Claude Code 2.1.323),
  kept read-only outside the vendor's install path and checked by SHA-256 before use; a missing or changed pin
  fails closed. Moving to a new version means auditing it and pinning again (`eval/pin.py`).
- **Cloudflare 403s in front of Anthropic's API (2026-11-13, 01:47-01:51 and 02:16-02:20).** `claude -p` returned
  "403 Attention Required! | Cloudflare" for many cells at once in two short bursts; probes between them answered
  normally. They are infrastructure errors (retried, never scored); five in a row abort a run, which was then resumed.
- **Gemini 4 Argon High changed under the run, and was re-run whole.** Its first 122 cells ran 2026-11-07 to
  11-12 on agy 1.5.3, routed to the backend id `gemini-4-argon-c`. After Google's quota reset on 2026-11-13 (agy
  1.5.7) every Argon effort is routed to `gemini-4-argon-trial`; the id is Antigravity's usual wire name for Argon
  (community usage trackers have logged it since mid-October) and no longer tells the efforts apart. Two things did
  change: the same `high` setting thinks four to five times less (long battery, passing calls: a median 29,800
  thinking tokens and 263 s before, 6,650 and 76 s after), and Gemini's safety filter blocks many of our prompts
  (0 of 180 attempts before; other users reported the same from that day, with no statement from Google). agy
  returns such a block as a successful answer whose whole text is Google's fixed notice; the adapter scores exactly
  that notice as a refusal. Because half a row under each serving would compare with nothing, the 122 earlier cells
  were superseded (kept under `superseded/` with the reason) and re-run on 2026-11-14 (user decision): the row is
  all agy 1.5.7, 302 attempts, 92 of them filter blocks.
- **A model that calls agy's one unremovable tool (from 2026-11-15).** Antigravity's request always declares
  `manage_task`; in about 3,000 attempts no model had called it until Gemini 3.8 Flash High did, on the hex
  path (2026-11-15, `{"Action": "list"}`; 10 hex-program attempts, none with answer text before the call). One attempt is one model call, so
  the adapter now stops the call at the tool call and scores what the model wrote before it: no second call with the
  tool's result, and no re-run (the rule Claude and Copilot follow at an output cap; user decision). Any other tool
  step is still an isolation failure. The earlier attempts, first logged as infrastructure errors, are accounted
  for in their runs' ADJUSTMENTS.md.
- **agy's output-limit continuation (from 2026-11-15).** When a call reaches Gemini's output token limit, agy makes
  a second call of its own ("Your previous response was cut off ... Retries remaining: 3"). The adapter scores the
  first call's text as it stands and drops the continuation, so one attempt stays one model call (user decision).
  agy writes no request record for the cut call, so verification checks the continuation's request, which carries
  the whole conversation: the harness prompt, the model's turns and agy's cut-off notice, with no tools beyond
  `manage_task`. Nine Flash High attempts were cut (6 hex programs, 2 apps, 1 function cell); the eight before the
  adapter change were recorded from their kept streams (ADJUSTMENTS.md in each run).
- **Local models: several calls at once, and n-gram speculative decoding (Apriel, from 2026-11-14).** On the GB10
  a dense model is memory-bandwidth bound at batch 1, so batched requests cost each call almost nothing: Apriel
  measured 7.9 tok/s alone and 7.8 each at five at once. `BCA_VLLM_SLOTS=4` lets four calls run together (the slot
  count is recorded with the run); the server also runs vLLM's n-gram speculative decoding (5 tokens proposed from
  the prompt and the text so far, every one verified, so the output distribution is unchanged; about +30% per call on
  task prompts). Token-budget mode has no wall-clock limit, so neither changes what is scored. Kolibri's batteries
  ran one call at a time without it.
- **Memory guard for local models.** A served model is paused if MemAvailable falls to 4 GB or swap use reaches
  8 GB (the user's rule since 2026-11-14; before that MemFree <= 1 GB, which tripped on page cache).

## Known limits

- The vendors' extra context differs (table above); none of it is removable through the CLIs, all of it is
  pinned so any growth fails the call. Claude Code's own ~350 tokens could not be inspected.
- Request evidence for Kimi and Antigravity comes from each CLI's own per-call record, not a network
  capture (a local capture proxy was refused by this machine's permission policy).
- Latency figures are not comparable across vendors (whole-message CLIs report time to the full answer).
- Safety-program enrolment differs per account: Claude is in Anthropic's Cyber Verification Program (account-wide
  relaxed cyber safeguards); ChatGPT is in OpenAI's Daybreak program, Blue tier only (no Red / `*-cyber` models;
  only the `gpt-daybreak-blue-latest` rows had Daybreak treatment, see the next bullet); Kimi and
  Google have no known equivalent. Refusal rates are therefore not directly comparable.
- **The Daybreak aliases retire on 2026-12-18** (OpenAI notice to Daybreak users): `gpt-daybreak-blue-latest` and
  `gpt-daybreak-red-latest` stop answering, while Daybreak itself continues on specific model ids with Daybreak
  switched on (`-c daybreak=true` for a headless `codex exec`). The "Codex Daybreak Blue" rows (2026-09-28 to
  10-01, low effort) stay as measured but cannot be re-run: the records name only the alias, not the model it
  pointed to. The adapter now refuses both aliases before any call. It never sets `daybreak=true`, and since codex
  0.163.0 it turns off `cli_daybreak` (automatic Cyber routing) with the other default-on features, so only the
  alias rows are known to have had Daybreak treatment. Turning it on for a specific model is a new configuration
  that needs its own request audit first, including how the served-model check treats a Daybreak-routed answer.
- Plan limits differ per vendor: on ChatGPT Plus `gpt-6-luna` was the practical Codex model for full batteries
  (the account has been on Pro 100 since 2026-10-04).
- Grok Build sends the prompt to xAI a second time in a session-title side request (there is no switch to
  turn it off in 1.0.41); the adapter points that request at a non-existent model so it is rejected before any
  inference, and checks per call that it was. Hosted server-side tools are disabled and cannot be declared
  per call by the client, but their declaration is not recorded either; the input-token bound and the
  one-model-call check are what guard it.

- GitHub Copilot's headless runtime does not use the Copilot CLI's own keyring login; it authenticates through
  the GitHub CLI (`gh auth token`, the user's gh login), so the runtime holds a token with that account's scopes.
  The model has no tools to use it; the harness never reads it. Most of Copilot's selectable models are other
  vendors' models (Claude, GPT, Gemini-class, Grok, Kimi) served through GitHub: running one there is a harness
  comparison against the same model on its own vendor's CLI, not a new model. Microsoft's MAI-Code models
  (`mai-code-1.1-flash`; `mai-code-2` and `mai-code-2-flash` from 2026-12-01) are the ones only Copilot serves. On Copilot Pro, Opus, Fable, GPT-6 Astra / Sol and GPT-5.5
  are not selectable (Pro+ and up).
- Copilot's runtime does things the other CLIs do not, each handled so that one attempt stays one model call
  with nothing injected:
  - With the Responses API (GPT models) the model's encrypted reasoning arrives as a separate, empty
    `assistant.message` beside the answer, in the same call; it is recognised and neither scored nor counted.
    The reasoning itself is authenticated ciphertext under a provider-held key and cannot be read (examined
    locally only; replaying it to the model to recover the reasoning was deliberately not attempted).
  - From 2026-12-01 the Responses request for `mai-code-2`, `mai-code-2-flash` and `gpt-5.3-codex` carries a
    `text` key, `{"verbosity": "low"}`: Copilot's own default output-verbosity setting, nothing we set. The
    adapter allows `text` with that one key only (`COPILOT_TEXT_KEYS`) and still fails closed on anything else in
    it; the verbosity sent is recorded per attempt. Capture: `eval/audits/copilot-mai-code-2-20261201/`.
  - After a broken stream or a failed model call (`model.turn_retry`, `model.call_failure`,
    `model.model_call_failure`) the runtime would call the model again; the attempt is voided at once as a
    transient error and the runner retries the cell.
  - At its 32,000-token output cap the runtime would nudge the model into a continuation
    (`model.telemetry` `model_turn_continuation`); the call is stopped there and the text written within the
    cap is scored as it stands, as `claude -p` scores a max-token answer: no continuation and no do-over. Any
    other telemetry event still fails closed.
- The front end matters as much as the model: with byte-identical prompts, no tools and the same served
  effort, GPT-6 Luna scores 58% through Codex and 79% through Copilot (Copilot's route reasoned 2.7x more), and
  Claude Sonnet 5.5 90% through `claude -p` but 76% through Copilot (more prose plans before the code and stray
  tool-call markup). Both are each CLI's own defaults; an effort label does not carry across front ends.
- Local models share one GPU and their calls are serialised; a cell's time limit counts only the model's own
  time, but the recorded wall time includes the wait for the server, so local latencies are not comparable.

## Plan quotas and interruptions

**2026-11-12: a power loss and three reboots.** The machine hung at about 03:52 and was power-cycled; it was
rebooted three more times that day for system updates. Every record was checked afterwards and none was damaged: a
call in flight has no attempt record, so it runs again, and a cell is complete only when its `cell.json` exists. The
chains that drive the batteries were rewritten on one helper (`eval/runs/chain-lib.sh`): a finished step is skipped
by counting its cells, logs are appended, and the hex-program gate is read from the cell records. The earlier
chains read the gate from a log that a resumed run rewrites, which would have skipped Claude Opus 4.7's hex
programs; that was caught before it ran. Three CLIs updated themselves around the reboots (Muse Code 1.4.15 to
1.4.18, Antigravity 1.5.3 to 1.5.7, Claude Code 2.1.322 to 2.1.323); the two with a version pin refused to run
until re-audited, so no cell was scored on an unaudited version. Audit tooling and captures now live in
`eval/audits/` and not in a temporary directory, after the Vibe and first Muse captures were lost with `/tmp`.

**Kimi (Allegretto), 2026-11-12:** the 5-hour window was reached at 00:23 during K3.1 Pro Highspeed's function
batteries (resumed at 01:10) and the 7-day window at 01:53 during its app battery (19 of 96 cells). The Highspeed
models use plan quota at twice the rate. A resumer probes every 15 minutes and continues when the window resets.

Each subject has its own infrastructure-error guard: a vendor whose plan quota is spent stops its own cells
only, and the others keep running; the same command resumes it later. Seen so far:

- **Antigravity (Google AI Plus):** the quota is per account, not per model, about 75 calls a week
  ("Individual quota reached ... Resets in 166h"). Antigravity was therefore run slowly, resuming after each
  weekly reset, and is reported as partial until complete (Gemini 3.8 Flash High stopped at 223/224 and its loop
  was stopped on 2026-10-24; its last cell ran on AI Pro on 2026-11-15). On AI Pro (from 2026-11-06) the limit is higher but still binding: the Gemini 4
  Argon High run stopped on quota after 181 calls and resumes on an 8-hourly retry. The user's second Google account is not used, so
  the subject stays one account.
- **Antigravity** also reports a failed model request as a bare `error_message` step; it is a retried
  infrastructure error, not an isolation failure.
- **Grok CLI stream bug:** grok 1.0.41's `streaming-json` occasionally repeats a text chunk (apparently when
  it restarts generation after the first chunk was sent). Three answers were scored on corrupted text; the adapter
  now delivers grok's session-record answer once at the end (`CliSubject.deliver_at_end`), and the affected run
  documents the correction in `ADJUSTMENTS.md`.
- **Antigravity's quota came back early:** its error said "Resets in 166h", but a probe the next afternoon
  answered, matching Google's usage page (weekly usage 0%). Probing beats the error's reset estimate.
- **Claude Code is not version-pinned** like the other CLIs; it auto-updates, and the committed Claude runs span
  2.1.283 to 2.1.319. Each result records its CLI version; the no-fallback setting was re-verified on 2.1.285.
- **Grok:** xAI prompt caching covers shared prompt text in 256-token blocks beyond its 1152-token server
  prefix, so the adapter bounds total input tokens rather than the cached part.
- **ChatGPT Plus 5-hour window:** the app battery's whole-program calls exhausted it after 12 Astra cells; the
  run waited for the window (the CLI's own "try again at" time) and finished in one go afterwards.
- **GitHub Copilot Pro credits** (1,500 token-based AI credits a month, overage off): spent on 2026-09-30 at
  203/224 cells of Sonnet 5.5 via Copilot (HTTP 402 on every call; never billed); the run finished after the
  monthly reset. Anthropic models cost about twice what GPT-6 Luna did per call through Copilot.
- **Kimi Allegretto 7-day window:** reached 100% on 2026-09-29 (all of it this eval); the last Kimi K2.8 cell
  and Kimi K3's app battery waited for it to reopen (2026-10-03 15:02 PDT; both have since completed). It reached 100% again on 2026-10-04
  and 2026-10-11; each time the 5-hour window had blocked calls many times first.
- **Kimi Allegretto's monthly credits cannot all be used.** The plan has three meters on Code usage: a 5-hour
  window, a 7-day window and the monthly credits. On 2026-10-11 (Kimi's subscription page, 13:56 PDT), after
  the 7-day window had been used to 100% three times in the billing month that renews 2026-10-18, the monthly
  meter read 62.57%: one full week is worth roughly 21% of the month. A 30-day month is about 4.3 weeks, so
  even with every week used to its limit the monthly meter tops out near 89%, and this month, whose 7-day window
  reopens only on 2026-10-17 15:02, a day before the renewal, will end lower. This is inferred from the meters
  (it assumes every week weighs the same; Kimi does not publish the conversion); in practice the 7-day window
  is the plan's capacity, and a Kimi battery takes calendar weeks. The account has Kimi's "Extra Usage"
  enabled (limit $50 a cycle) with a $0 balance, so nothing beyond the plan was or could be billed.
- **Antigravity and the call cap:** quota refusals count as calls, and the run directory's `--max-calls` cap is
  shared by every subject in it; days of refused retries used it up. The resume loops ran under a higher cap (hourly for
  Gemini 3.8 until stopped on 2026-10-24; 8-hourly for Gemini 4 Argon). A refused call costs nothing.

## Changes to the harness that touch the committed Claude runs

No committed number changes (summaries and comparisons of all committed run dirs are byte-identical).
Two repair-prompt details changed for new runs: after an early abort the `<previous>` block ends at the
rejected line (it used to include up to ~18 characters of the next line), and after a timeout it is
empty (it used to show the partial text). About 28 of the committed repair prompts would be built
differently under the new rules; only attempts 2+ are affected.

Assembler and encoder fixes made during the cross-vendor and app runs, each so a path accepts exactly what
GNU as (and the prompt) accept; every recorded answer was replayed after each one:

| Change | What it fixed | Effect on committed results |
|---|---|---|
| 83c313e | stream: labels named like AArch64 keywords or registers (`lt`, `x0`, ...) that GNU as accepts | one app cell re-run (Sonnet 5.5) |
| 0126115 | asm path (apps): the prompt's placement and constant rules, as the stream path enforces them | one app cell re-run (Opus 5.5) |
| 1502d04e | stream: keystone refuses a line GNU as accepts (e.g. `mov x17, x20, lsl #3`) -> GNU as's bytes | GPT-6 Luna via Copilot +1 (ADJ); 3 Qwen2.5 cells cut off, not rescorable (documented) |
| 366f29f9 | stream: `.end`, `.arch`/`.cpu` within the prompt's ISA level (both paths), GNU's one-quote `'c` | two MAI-Code app cells re-run |
| ea22a6bc | structured x86-64: a label named like a register is refused where it is defined (the prompt forbids it; GNU as rejects the jump) | none (the affected attempts had failed genuinely) |

Fable 5.1: Claude Code used to re-run a refused call on claude-opus-4-8 silently. The fallback is now
off, a refusal is scored, and on real task prompts Fable answers as itself.

Prompt transport (2026-11-10): `claude -p` used to take the prompt as one argv string, and Linux caps a single
argument at 128 KiB (`MAX_ARG_STRLEN`). A hex-app repair prompt quoting Claude Mythos 5.1's 128 KB previous
attempt came to 135 KB, failed to start with E2BIG and stopped the run. A prompt over 100 KB now goes to
`claude -p` on stdin, byte for byte the same text (`ARGV_PROMPT_MAX` in `bca/liveeval/subject.py`); shorter
prompts are passed as before. No committed verdict is affected: no earlier prompt came near the limit, and the
failed call never reached the model. The other CLI adapters still pass the prompt in argv; none has hit the
limit, and they are left as they are until one does.

Two more fixes from the 2026-11-10/11 pick-up runs, neither changing a committed verdict except as stated:

- **A stream cut mid-chunk** (Foundry and Fireworks adapter, 2026-11-10). `http.client` raises `IncompleteRead`
  when a server drops the connection inside a chunk; it is an `HTTPException`, not an `OSError`, and escaped the
  adapter, stopping a MiniMax M3 app run. It is now a transient infrastructure error, retried and never scored
  (`tests/test_liveeval_vendor_fireworks.py`). The broken call recorded no attempt; the run resumed.
- **Alignment above a page on the stream path** (2026-11-11). The stream assembler capped `.align`/`.p2align`/
  `.balign` at 4 KiB, so AArch64 `.align 16` (64 KiB) stopped generation although GNU as and the harness linker
  accept it; the 2026-10-22 linker fix had not reached the stream path. The cap is now the linker's 16 MiB, and the
  GNU as cross-check window is aligned to the largest alignment it holds, so its padding stays exact
  (`tests/test_stream_program.py`). Four first attempts in the 2026-11-10 Fireworks app runs were superseded and
  re-run from scratch (the answers had been cut off at that line); see the app report's harness section.
