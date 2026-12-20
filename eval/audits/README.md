# CLI audits

Evidence behind each CLI adapter's audit claims (what the vendor CLI actually sends to the model), kept in the repo
rather than a temporary directory: the 1.4.15 Muse and 3.1.2 Vibe captures lived in `/tmp` and were lost in the
2026-11-12 power-loss reboot. Their findings survive in the adapter docstrings
(`bca/liveeval/vendor_muse.py`, `vendor_vibe.py`); from here on every audit is captured under this directory.

- `recorder.py` — a local forwarder put in front of the vendor's API with the CLI's base-URL override
  (`muse --base-url`, Vibe's provider URL). It saves each request's method, path and JSON body, **never headers**, so
  no credentials are recorded.
- `codex_audit.py` — one Codex call through the adapter with the version pin lifted and `openai_base_url` pointed at
  the recorder.
- `agy_audit.py` — the same for Antigravity, which has no base-URL override: one call through the adapter with the
  version pin lifted, keeping agy's own stream and the model request it recorded in its conversation database.
- `<vendor>-<version>-<date>/raw/` — the full captures (request bodies, the CLI's own event log, stderr, the prompt).
  **Gitignored**: request bodies contain the vendor's own system prompt.
- `<vendor>-<version>-<date>/summary.json` — committed: request shape (fields, tool count, effort, output cap,
  instruction size, SHA-256 and section headings, whether our SYSTEM_PROMPT is the tail), message sizes and the event
  types seen. Written by `.venv/bin/python -m eval.audits.summarize eval/audits/<audit>`.

A probe's private config home (a copy of the CLI's sign-in) is never kept here: delete it after the probe.

| Audit | Adapter | Result |
|---|---|---|
| `muse-1.4.18-20261112` | `vendor_muse.py` | No `tools` field; effort `max`; 128,000 output cap; Muse's instructions 63,961 chars (12 sections), our SYSTEM_PROMPT their tail; developer message 28,088 chars. Same request shape and event types as 1.4.15. |
| `agy-1.5.7-20261112` | `vendor_agy.py` | Same as 1.5.3: events init / step_update / result, steps user_input / agent_response, same init and result fields (`permission_mode` request-review), 60 build tools advertised but the recorded request declares only `manage_task`; system instruction exactly ours; user turn matches the wrapper; field 19 `gemini-3.8-flash-n`. Identical with Agent Mode Auto (1.5.7's new default) and Default (pinned by the adapter). Written by `.venv/bin/python -m eval.audits.agy_audit`. |
| `muse-1.4.18-catalog-20261113` | `vendor_muse.py` | Model list from Muse's `/muse-code/models` through the recorder: 10 models (Ember 1.0, Wonder / Wonder Full 1.0, Spark 1.3 and 1.2, each but Ember with a `-contributor` twin; Muse Image hidden); text models all 1,007,997 context, 128,000 output cap, catalog effort `high` with forced reasoning, temperature and top_p 0.9. No model call. |
| `muse-1.4.18-search-20261113` | `vendor_muse.py` | One `tool.muse.search` proposal (paid `muse-spark-1.3`, isqrt.ir.aarch64, 1 of 108 paid and 0 of 366 contributor attempts) with no `tools` field and web tools disabled: the adapter failed closed, nothing ran or scored. Three recorded replays: one model task each, no tool-call item. Not reproduced. Notes in `README.md`. |
| `muse-1.4.18-tiers-20261113` | `vendor_muse.py` | Request capture from the paid vs contributor `muse-spark-1.3` tier comparison: Muse's own system text 63,961 chars, search mentioned twice, both as prohibitions, no search tool described (cited by `muse-1.4.18-search-20261113`). Only `raw/` here, no `summary.json`. |
| `muse-1.4.20-20261113` | `vendor_muse.py` | Re-audit after the launcher self-updated 1.4.18 -> 1.4.20 (version probe lacked `MUSE_NO_AUTO_UPDATE=1`; fixed with `version_env`; nothing scored on 1.4.20 before the audit). Same keys, effort `max`, 128,000 output cap, no `tools`, our system prompt the instructions' tail; instructions 63,961 -> 64,015 chars, only the identity line changed (now names the requested model). Notes in `README.md`. |
| `copilot-gpt-5.3-codex-20261116` | `vendor_copilot.py` | Empty: the 11-16 test call of `gpt-5.3-codex` was refused 402 (monthly quota spent, nothing charged), and the adapter failed closed on an unaudited `text` request key. Audited on 12-01 (`copilot-gpt-5.3-codex-20261201`). |
| `codex-0.171.0-20261122` | `vendor_codex.py` | gpt-6.2-sol: no `tools` field; no top-level `instructions` (GPT-6.2 would append it after the input): our SYSTEM_PROMPT is the first `developer` input item, byte-identical, then the prompt as the only `user` item (66 input tokens); effort `low` (pinned = catalog default), `reasoning.context` all_turns, verbosity low; served model `gpt-6.2-sol`; `input_transformations` empty. Request bodies are zstd-compressed (the recorder now decodes them); WebSocket transport preferred (HTTPS fallback recorded). Driver: `eval/audits/codex_audit.py`. |
| `mimo-v2.6-flash-mopd-20261122` | `vendor_vllm.py` | Route acceptance (`mimo_acceptance.py`, one streamed and one non-streamed call) for MiMo-V2.6-Flash-MOPD on the user's DGX Spark cluster: both HTTP 200, finish `stop`, every response and chunk names the route's model, reasoning populated, stream ended with [DONE], no unparsable chunks; 1.4-2.5 s. In `acceptance.json`. |
| `muse-1.4.20-catalog-20261125` | `vendor_muse.py` | Muse 1.4.20's local catalog cache, refreshed by a rejected unknown-model `muse exec` (no model call): no new text models; two new hidden 3D models (AssetGen Nano and Pro); default `muse-wonder-1.0`; effort tiers minimal..xhigh plus `max` (none `max` for Spark 1.2); 1,007,997 context, 128,000 output cap. |
| `vibe-3.1.2-catalog-20261125` | `vendor_vibe.py` | Vibe 3.1.2's model catalog cache, refreshed by an interactive start (no prompt, no model call): 6 models: Mistral Large 4 (recommended; reasoning low/medium/high), Mistral Medium 3.5 (none/high), GLM 5.3 and 5.3 Flash (plus a vibe-free Flash), DeepSeek V4.1 Flash, all Mistral-hosted with function calling. |
| `muse-glimmer-30b-bf16-20261126` | `vendor_vllm.py` | Route acceptance for Muse Glimmer 30B BF16 on the user's DGX Spark cluster, first on an interim route, then on the named route `Muse-Glimmer-30B-BF16`: all four calls HTTP 200, finish `stop`, model named in every chunk, reasoning in `reasoning_content` (usage reports 0 reasoning tokens), clean [DONE]; 19-28 s. |
| `muse-glimmer-30b-fp8-20261128` | `vendor_vllm.py` | Route acceptance for Muse Glimmer 30B FP8 (named route `Muse-Glimmer-30B-FP8`): both calls HTTP 200, finish `stop`, model named in every chunk, reasoning populated (usage reports 0 reasoning tokens), clean [DONE]; 12 s each, about half BF16's time. |
| `gpt-oss-20b-llamacpp-20261130` | `vendor_llamacpp.py` | Route acceptance for gpt-oss-20b MXFP4 on llama-server (32 GB Mac study, route `gpt-oss-20b-mxfp4`): both calls HTTP 200, finish `stop`, model named in every chunk, reasoning populated, clean [DONE]; 4.2 s non-streamed, 11.3 s streamed. |
| `copilot-gpt-5.3-codex-20261201` | `vendor_copilot.py` | gpt-5.3-codex's Responses request keys recorded: `text` is `{"verbosity": "low"}` only; reasoning effort `medium` (summary auto), Copilot's default; no `tools` key (tools fingerprint only). Smoke 5/5, ~0.46 credits a call. |
| `copilot-mai-code-2-20261201` | `vendor_copilot.py` | mai-code-2 and mai-code-2-flash, one tool-less call each (`capture_text_key.py`, a few Copilot credits) after the adapter failed closed on `text`: same keys as gpt-5.3-codex, `text` `{"verbosity": "low"}` only, effort `medium` (summary auto). Basis of `COPILOT_TEXT_KEYS = {"verbosity"}`. |
| `vibe-3.1.2-catalog-20261217` | `vendor_vibe.py` | Mistral 5 Flash and Nano: listed by Mistral's API, absent from Vibe's 30-day catalog cache (fetched 11-25); one test call each through Vibe answered "OK" at $0.00. |
| `nemochonk-nano-20261219` | `vendor_vllm.py` | Mistral 5 Nano Preview on the Aurora cluster gateway: two probe calls (before and after the operator's speed sweep) answered correctly, reasoning only in `reasoning_content`, every chunk names `nemochonk-nano`, no tools; operator-declared vLLM fork version, image, weights and launch flags recorded. Raw streams in `raw/` (gitignored). |
