"""Audit a Codex CLI version the adapter has not seen: one real tool-less call through the adapter's own code path
(version pin lifted for this process only), with the Responses request routed through eval/audits/recorder.py by
`-c openai_base_url=...` so the request body (never headers) and the streamed response are saved under <audit>/raw/.
The recorder must already be listening: `python3 eval/audits/recorder.py <audit>/raw <port> chatgpt.com`.
The catalog fetch (`codex debug models`) is not routed (the adapter runs it separately). Credentials are handled by
the adapter as on every call (a private home, deleted afterwards). Then summarize: .venv/bin/python -m
eval.audits.summarize <audit>.
usage: BCA_CODEX_BIN=<codex> .venv/bin/python -m eval.audits.codex_audit eval/audits/<audit> <model> <port>"""

import json
import sys
from pathlib import Path

from bca.liveeval import vendor_codex as V

PROMPT = "Write an x86-64 GNU assembly function `add3` that returns rdi+rsi+rdx. Answer with the code only."


def main(audit: Path, model: str, port: int) -> None:
    raw = audit / "raw"
    raw.mkdir(parents=True, exist_ok=True)

    class Audit(V.CodexSubject):
        audited_versions = ()  # this process only: the point is to look at an unaudited version

        def argv(self, prompt, home):
            a = super().argv(prompt, home)
            i = a.index("exec") + 1
            return a[:i] + ["-c", f'openai_base_url="http://127.0.0.1:{port}/backend-api/codex"'] + a[i:]

    s = Audit(model, timeout=300)
    r = s.complete(PROMPT, raw_path=str(raw / "out.jsonl"))
    res = {"model": model, "cli_version": s.cli_version, "ok": r.ok if hasattr(r, "ok") else None,
           "text": getattr(r, "text", None), "notes": getattr(r, "notes", None), "usage": getattr(r, "usage", None),
           "error": getattr(r, "error", None)}
    (raw / "result.json").write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps({k: v for k, v in res.items() if k != "text"}, indent=1, default=str)[:2000])


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]))
