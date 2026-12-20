"""Display names added on 2026-11-12 and the runs still in progress, shared by xv_tables, app_tables, hex_tables and
analytics (each keeps its own older names). A run directory listed in IN_PROGRESS is skipped by every table until
its battery is complete; drop it from the list then and regenerate."""

NEW_NAMES = {
    "bob:premium": "IBM Bob Shell 2.1.0 (premium tier)",
    "codex:gpt-6.1-sol": "Codex GPT-6.1 Sol", "codex:gpt-6.1-terra": "Codex GPT-6.1 Terra",
    "codex:gpt-5.6-sol": "Codex GPT-5.6 Sol", "codex:gpt-5.6-terra": "Codex GPT-5.6 Terra",
    "codex:gpt-5.6-luna": "Codex GPT-5.6 Luna",
    "codex:gpt-6.2-sol": "Codex GPT-6.2 Sol", "codex:gpt-6.2-astra": "Codex GPT-6.2 Astra",
    "cerebras:gpt-oss-120b": "OpenAI gpt-oss-120b (Cerebras)", "fireworks:gpt-oss-120b": "OpenAI gpt-oss-120b (Fireworks)",
    "cerebras:qwen-3.8-27b": "Qwen 3.8 27B (Cerebras)",
    "kimi:kimi-code/k3.1-pro-highspeed": "Kimi K3.1 Pro Highspeed",
    "kimi:kimi-code/kimi-for-coding-highspeed": "Kimi K2.7 Code Highspeed",
    "claude-opus-5": "Claude Opus 5", "claude-fable-5": "Claude Fable 5", "claude-opus-4-7": "Claude Opus 4.7",
    "claude-opus-4-6": "Claude Opus 4.6", "claude-opus-4-5-20251101": "Claude Opus 4.5",
    "claude-sonnet-4-6": "Claude Sonnet 4.6",
    "agy:gemini-4-argon-high": "Gemini 4 Argon High (Antigravity)",
    "agy:gemini-4-hydrogen-high": "Gemini 4 Hydrogen High (Antigravity)",
    "agy:gemini-4-neon-high": "Gemini 4 Neon High (Antigravity)",
    "agy:gemini-4-carbon-high": "Gemini 4 Carbon High (Antigravity)",
    "copilot:kimi-k3": "Kimi K3 via Copilot",
    "copilot:mai-code-2": "Microsoft MAI Code 2 (Copilot)", "copilot:mai-code-2-flash": "Microsoft MAI Code 2 Flash (Copilot)",
    "vibe:mistral-large-4-0-3": "Mistral Large 4 (Vibe harness)", "vibe:mistral-medium-3.5": "Mistral Medium 3.5 (Vibe harness)",
    "vibe:zai-glm-5-3-flash": "GLM-5.3 Flash (Vibe harness)",
    "vibe:glm-5-3": "GLM-5.3 (Vibe harness)",
    "vibe:deepseek-v4-1-flash-1017": "DeepSeek V4.1 Flash (Vibe harness)",
    "vibe:mistral-5-flash": "Mistral 5 Flash (Vibe harness)", "vibe:mistral-5-nano": "Mistral 5 Nano (Vibe harness)",
    "mistral:mistral-large-4": "Mistral Large 4",
    "mistral:mistral-medium-3-5": "Mistral Medium 3.5",
    "mistral:mistral-5-flash": "Mistral 5 Flash", "mistral:mistral-5-nano": "Mistral 5 Nano",
    "local:vllm:nemochonk-nano": "Mistral 5 Nano Preview MXFP4, MTP x2, token budget (DGX Spark cluster, experimental)",
    "nemochonk-nano": "Mistral 5 Nano Preview MXFP4, MTP x2, token budget (DGX Spark cluster, experimental)",  # hex tables' key
    "muse:muse-spark-1.3-contributor": "Meta Muse Spark 1.3 (Muse Code harness)",
    "muse:muse-wonder-full-1.0-contributor": "Meta Muse Wonder Full 1.0 (Muse Code harness)",
    "muse:muse-wonder-1.0-contributor": "Meta Muse Wonder 1.0 (Muse Code harness)",
    "muse:muse-ember-1.0-contributor": "Meta Muse Ember 1.0 (Muse Code harness)",
    "local:vllm:Qwen3.8-Flash-Next": "Qwen3.8-Flash-Next NVFP4, MTP x2, token budget (DGX Spark cluster)",
    "Aleph-Alpha/Kolibri-1": "Aleph Alpha Kolibri-1 FP8, token budget (local)",  # hex tables' key
    "Qwen3.8-Flash-Next": "Qwen3.8-Flash-Next NVFP4, MTP x2, token budget (DGX Spark cluster)",  # hex tables' key
    "local:vllm:MiMo-V2.6-Flash-MOPD": "Xiaomi MiMo-V2.6-Flash-MOPD FP8, MTP x1, token budget (DGX Spark cluster)",
    "MiMo-V2.6-Flash-MOPD": "Xiaomi MiMo-V2.6-Flash-MOPD FP8, MTP x1, token budget (DGX Spark cluster)",
    "local:vllm:Muse-Glimmer-30B-BF16": "Meta Muse Glimmer 30B BF16, DFlash, token budget (DGX Spark cluster)",
    "Muse-Glimmer-30B-BF16": "Meta Muse Glimmer 30B BF16, DFlash, token budget (DGX Spark cluster)",  # hex tables' key
    "local:vllm:Muse-Glimmer-30B-FP8": "Meta Muse Glimmer 30B FP8, DFlash, token budget (DGX Spark cluster)",
    "Muse-Glimmer-30B-FP8": "Meta Muse Glimmer 30B FP8, DFlash, token budget (DGX Spark cluster)",  # hex tables' key
    "local:vllm:ServiceNow-AI/Apriel-1.6-15b-Thinker": "ServiceNow Apriel-1.6-15B-Thinker BF16, token budget (local)",
    "ServiceNow-AI/Apriel-1.6-15b-Thinker": "ServiceNow Apriel-1.6-15B-Thinker BF16, token budget (local)",
}

# Models that run on the user's own hardware through a vendor's route: local models in every table and in the
# dashboard. Apple's on-device model runs on the user's Mac (`apple:system`); Private Cloud Compute (`apple:pcc`)
# is Apple's cloud and stays a vendor model.
ON_DEVICE = {"apple:system"}


def is_local(label: str) -> bool:
    return label.startswith("local:") or label in ON_DEVICE


# Run directories (prefixes under eval/runs/) whose battery is not complete yet: unreported until it is.
IN_PROGRESS = (
    "smoke-nemochonk-nano-budget-20261219",  # its smoke check (the full run is reported)
    "smoke-mistral-5-flash-20261218", "smoke-mistral-5-nano-20261218",  # their smoke checks (the full API runs are reported)
    "smoke-vibe-mistral-5-flash-20261217", "smoke-vibe-mistral-5-nano-20261217",  # their smoke checks (the full Mistral 5 studies are reported)
    "smoke-agy-neon-high-20261121",  # Gemini 4 Neon High smoke check (the full benchmark is reported)
    "smoke-agy-carbon-high-20261125", "agy-carbon-high-20261125", "hex-agy-carbon-high-20261125",  # user 11-25
    "apps-agy-carbon-high-20261125", "apps-hex-agy-carbon-high-20261125",
    # Vibe harness study rows (user 11-25): reported apart, never main-table rows (all three complete 11-26)
    "smoke-vibe-glm-5-3-flash-20261125",  # its smoke check (the full GLM-5.3 Flash study is reported)
    "smoke-vibe-glm-5-3-20261125",  # smoke (the full GLM-5.3 study is reported)
    "smoke-vibe-deepseek-v4-1-flash-20261125",  # smoke (the full DeepSeek V4.1 Flash study is reported)
    # Codex GPT-6.2 Sol and Astra (user 2026-11-22), Codex 0.171.0
    "smoke-codex-gpt-6.2-sol-20261122", "smoke-codex-gpt-6.2-astra-20261122",  # smoke checks (full runs reported)
    "smoke-mimo-flash-mopd-20261122",  # MiMo-V2.6-Flash-MOPD smoke check (the full benchmark is reported)
    "smoke-glimmer-30b-bf16-budget-20261126",  # Glimmer BF16 smoke check (the full benchmark is reported; FP8 follows)
    "smoke-glimmer-30b-fp8-budget-20261128",  # Glimmer FP8 smoke check (the full benchmark is reported)
    "smoke-mac32-gpt-oss-20b-20261130",  # 32 GB Mac study: smoke check (never tabled)
    "mac32-gpt-oss-20b-20261130",  # 32 GB Mac study screen: its own table, never the main local table
    "smoke-copilot-mai-code-2-flash-20261201",  # MAI Code 2 Flash smoke check (the full benchmark is reported)
    "smoke-copilot-mai-code-2-20261201",  # MAI Code 2 smoke check (the full benchmark is reported)
    "copilot-gpt-5.3-codex-20261201",  # gpt-5.3-codex via Copilot, running
    "hex-copilot-gpt-5.3-codex-20261201",  # gpt-5.3-codex via Copilot, running
    "apps-copilot-gpt-5.3-codex-20261201",  # gpt-5.3-codex via Copilot, running
    "apps-hex-copilot-gpt-5.3-codex-20261201",  # gpt-5.3-codex via Copilot, running
    "smoke-copilot-gpt-5.3-codex-20261201",  # smoke
    # Second hex-program samples for five Claude models (user 2026-12-03, complete; "show both samples"): kept here
    # for good so they never merge into the first-sample rows; eval/hex_tables.py reads them for its own columns
    "apps-hex-claude-s2-20261203",  # Opus 5.5, Fable 5.2, Mythos 5.2
    "apps-hex-claude-s2b-20261203",  # Opus 4.8, Sonnet 5.5
    # The declared study rerun (user go-ahead 2026-11-25; complete, reported in live-model-eval-declared.md by
    # eval/declared_tables.py): kept here for good so neither arm becomes a hex-table row
    "apps-hex-declared-opus-20261125",
    "apps-hex-declared-baseline-opus-20261125",  # its baseline arm (3 samples): a study, never a hex-table row
    "kimi-kimi-for-coding-highspeed-20261111", "hex-kimi-kimi-for-coding-highspeed-20261111",
    "apps-kimi-kimi-for-coding-highspeed-20261111", "apps-hex-kimi-kimi-for-coding-highspeed-20261111",
    "copilot-kimi-k3-20261112", "hex-copilot-kimi-k3-20261112", "apps-copilot-kimi-k3-20261112",  # started 11-12
    "apps-hex-copilot-kimi-k3-20261112",
    # the paid-tier half of the Muse tier comparison (complete 11-16): a study pair in effort_tables.py, never a row
    "muse-tier-paid-spark-1.3-20261113", "apps-muse-tier-paid-spark-1.3-20261113",
    # Grok 4.7 misleading_hint / terse on the adversarial battery (user 11-16): a variant study, never a row
    "grok-4.7-adv-variants-20261116",
    "mai-code-foundry-adv-variants-20261116",  # MAI-Code via Foundry, baseline + both variants: a study, not a row
    # second long-battery samples (run-to-run variation; reported apart once written up, never a model's row)
    "long-s2-grok-4.7-build-fast-20261113", "long-s2-grok-4.7-20261113", "long-s2-grok-4.6-20261113",
    "long-s2-gpt-6-astra-20261121", "long-s2-gpt-6-sol-20261121",  # Codex second samples (user 11-21)
)


def in_progress(path: str) -> bool:
    """True for a file under an in-progress run directory (path as globbed: eval/runs/<dir>/...)."""
    parts = path.split("/")
    return len(parts) > 2 and parts[2] in IN_PROGRESS

# Run directories that are incomplete on purpose and reported as they stand (eval/regenerate.py's guard skips them).
KNOWN_PARTIAL = {
    "apple-pcc-medium-20261110": "Apple PCC, shelved by the user 2026-11-10; excluded from every table",
    "apple-system-20261108-021847": "Apple on-device, round 1 reported at 32/48; shelved 2026-11-10",
    "kolibri-untuned-trial-r1-20261004-221032": "the untuned Kolibri wall-clock trial; not reported",
    "local-20260929-235149": "local Ollama models: several subjects were stopped as too slow; reported per subject",
    "local-r3-20260930-105307": "as above",
}
