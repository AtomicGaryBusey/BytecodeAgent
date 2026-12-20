"""Subject registry: `<vendor>:<model>` picks a vendor CLI adapter, anything else is a Claude model.

    codex:<model>  OpenAI Codex CLI           (vendor_codex.CodexSubject)
    kimi:<model>   Moonshot Kimi Code CLI     (vendor_kimi.KimiSubject)
    agy:<model>    Google Antigravity CLI     (vendor_agy.AgySubject)
    grok:<model>   xAI Grok Build CLI         (vendor_grok.GrokSubject)
    copilot:<model> GitHub Copilot CLI         (vendor_copilot.CopilotSubject, driven through the Copilot SDK)
    local:<model>  a local Ollama model        (vendor_local.LocalSubject, direct API, no CLI)
    vllm:<model>   a local vLLM-served model   (vendor_vllm.VllmSubject, OpenAI-compatible API, no CLI)
    llamacpp:<model> a llama-server GGUF model (vendor_llamacpp.LlamaCppSubject, a VllmSubject variant)
    foundry:<dep>  a Microsoft Foundry deployment (vendor_foundry.FoundrySubject, Azure pay-per-token API, no CLI)
    fireworks:<id> a Fireworks.ai serverless model (vendor_fireworks.FireworksSubject, pay-per-token API, no CLI)
    cerebras:<id>  a Cerebras Inference model (vendor_cerebras.CerebrasSubject, pay-per-token API, no CLI)
    mistral:<id>   a Mistral model through Mistral's own API (vendor_mistral.MistralSubject, pay-per-token, no CLI)
    vibe:<alias>   a Mistral model through Mistral Vibe (vendor_vibe.VibeSubject; agent-harness study, reported apart)
    apple:<model>  Apple Foundation Models on the user's Mac (vendor_apple.AppleSubject: `system` on-device or
                   `pcc`, via an SSH forward to `fm serve`; no CLI, no key, no cost)
    <other>        `claude -p --model <other>` (subject.ClaudeSubject)

The isolation contract every vendor adapter meets is described in vendor_base; the method and its
known limits in reports/cross-vendor-methodology.md.
"""

from __future__ import annotations

from bca.liveeval.subject import EFFORTS, ClaudeSubject, Subject
from bca.liveeval.vendor_base import CliSubject, CredHome, IsolationError, Parsed
from bca.liveeval.vendor_agy import AgySubject
from bca.liveeval.vendor_codex import CodexSubject
from bca.liveeval.vendor_copilot import CopilotSubject
from bca.liveeval.vendor_apple import AppleSubject
from bca.liveeval.vendor_cerebras import CerebrasSubject
from bca.liveeval.vendor_mistral import MistralSubject
from bca.liveeval.vendor_muse import MuseSubject
from bca.liveeval.vendor_bob import BobSubject
from bca.liveeval.vendor_vibe import VibeSubject
from bca.liveeval.vendor_fireworks import FireworksSubject
from bca.liveeval.vendor_foundry import FoundrySubject
from bca.liveeval.vendor_grok import GrokSubject
from bca.liveeval.vendor_kimi import KimiSubject
from bca.liveeval.vendor_local import LocalSubject
from bca.liveeval.vendor_llamacpp import LlamaCppSubject
from bca.liveeval.vendor_vllm import VllmSubject

VENDORS: dict[str, type[CliSubject]] = {"codex": CodexSubject, "kimi": KimiSubject, "agy": AgySubject, "grok": GrokSubject,
                                        "copilot": CopilotSubject}


VENDORS["local"] = LocalSubject  # not a CLI: same constructor and describe()/complete() contract
VENDORS["vllm"] = VllmSubject  # likewise, for models Ollama cannot run
VENDORS["llamacpp"] = LlamaCppSubject  # likewise: llama-server GGUF models (the 32 GB Mac study)
VENDORS["foundry"] = FoundrySubject  # likewise: Azure-hosted, pay-per-token, spend-capped
VENDORS["fireworks"] = FireworksSubject  # likewise: Fireworks.ai serverless, spend-capped
VENDORS["cerebras"] = CerebrasSubject  # likewise: Cerebras Inference, spend-capped
VENDORS["mistral"] = MistralSubject  # likewise: Mistral's own API (tool-free), spend-capped; default cap $0
VENDORS["muse"] = MuseSubject  # Meta Muse Code CLI: an agent-harness study, reported apart (vendor_muse docstring)
VENDORS["bob"] = BobSubject  # IBM Bob Shell: an agent-harness study, reported apart (vendor_bob docstring)
VENDORS["vibe"] = VibeSubject  # Mistral Vibe CLI: an agent-harness study, reported apart (vendor_vibe docstring)
VENDORS["apple"] = AppleSubject  # Apple Foundation Models on the user's Mac, over an SSH forward


def split_spec(spec: str) -> tuple[str | None, str]:
    """`codex:gpt-6-luna` -> ("codex", "gpt-6-luna"); a Claude alias or id -> (None, spec)."""
    vendor, sep, model = spec.partition(":")
    if sep and vendor in VENDORS:
        return vendor, model
    return None, spec


def all_efforts() -> tuple[str, ...]:
    return tuple(dict.fromkeys([*EFFORTS, *(e for v in VENDORS.values() for e in v.efforts)]))


def make_subject(spec: str | None, *, timeout: float, effort: str | None = None) -> Subject:
    vendor, model = split_spec(spec or "")
    if vendor is None:
        if effort is not None and effort not in EFFORTS:
            raise ValueError(f"claude: unknown effort {effort!r}; have {', '.join(EFFORTS)}")
        return ClaudeSubject(timeout=timeout, model=spec or None, effort=effort)
    return VENDORS[vendor](model, timeout=timeout, effort=effort)


__all__ = ["AgySubject", "CliSubject", "CodexSubject", "CopilotSubject", "FireworksSubject", "FoundrySubject", "GrokSubject", "CredHome", "IsolationError", "KimiSubject", "LlamaCppSubject", "Parsed", "VENDORS", "VllmSubject",
           "all_efforts", "make_subject", "split_spec"]
