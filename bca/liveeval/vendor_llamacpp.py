"""GGUF models served by llama.cpp's llama-server: `llamacpp:<model alias>` (`@budget` for token-budget mode).

Built for the 32 GB Mac study (eval/mac-32gb-test-plan.md): the same GGUF file a 32 GB Mac would run, served on
the Aurora cluster with the context a 32 GB Mac can hold. The request, the per-call checks, the reasoning
handling and the token-budget rule are vendor_vllm's (this is a subclass); what differs:

- Server version: llama-server's /props `build_info` (e.g. "b12774-17152752"). Its build number must be an
  audited one (AUDITED_BUILDS). Behind a gateway that hides /props, BCA_LLAMACPP_DECLARED_VERSION and
  BCA_LLAMACPP_DECLARED_MAX_MODEL_LEN carry the operator's stated values (recorded as declared).
- Context: /props `default_generation_settings.n_ctx`, which is PER SLOT (llama-server splits -c across
  --parallel slots). That is the Mac context the call gets.
- A call that fills the context before its token budget (server run with --no-context-shift) is the study's
  "budget cut to what fits": scored as reaching the budget (a timeout), with the cut recorded in the notes.
  Without a budget, filling the context still fails closed as in vendor_vllm.
- Sampling: nothing is sent. The operator sets the server's defaults at launch to what vLLM would apply: the
  publisher's generation_config.json values, neutral otherwise (temp 1, top_p 1, top_k 0, min_p 0), not llama.cpp's own.
- The stream's `model` field: llama-server names its alias there (or echoes the request), so it is a weaker check
  than vLLM's. The served file is instead pinned by the operator's record (repo, revision, sha256) and, when
  /props is reachable, its model file name is recorded.
- Settings use the BCA_LLAMACPP_ prefix (URL, KEY_FILE, SLOTS, DECLARED_*), with the same rules as BCA_VLLM_*.
"""

from __future__ import annotations

import os

from bca.liveeval.vendor_vllm import VllmError, VllmSubject

LLAMACPP_URL = "http://127.0.0.1:8080"
AUDITED_BUILDS = ("b12774",)  # llama.cpp v1.1.0 = commit 171527522610996f5f0acf12334e185156ca8f44 (Aurora, 2026-11-30)


class LlamaCppSubject(VllmSubject):
    vendor = "llamacpp"
    example = "gpt-oss-20b"
    env = "BCA_LLAMACPP"
    default_url = LLAMACPP_URL
    audited = AUDITED_BUILDS
    context_cut_is_budget = True
    sampling_note = "server defaults, set at launch to the publisher's generation_config.json (neutral where unset)"

    def _audited(self, version: str) -> bool:
        return version.split("-", 1)[0] in self.audited

    def _props(self) -> dict:
        if not hasattr(self, "_props_cache"):
            self._props_cache = self._http("GET", "/props")
        return self._props_cache

    def _server_version(self) -> str:
        return str(self._props().get("build_info", ""))

    def _server_context(self, m: dict):
        try:
            return (self._props().get("default_generation_settings") or {}).get("n_ctx")
        except VllmError:  # a gateway that hides /props: the declared value applies
            return None

    def _server_extra(self, declared: str) -> dict:
        try:
            p = self._props()
        except VllmError:
            return {}
        path = p.get("model_path")  # the file name only: the operator's directories stay private
        return {"model_path": os.path.basename(path) if path else None, "total_slots": p.get("total_slots")}

    def _server_extra_describe(self, s: dict) -> dict:
        return {k: s[k] for k in ("model_path", "total_slots") if s.get(k) is not None}
