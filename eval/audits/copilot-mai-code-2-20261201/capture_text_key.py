"""One tool-less call per model through the Copilot adapter, recording what the wire request's `text` key holds.

The adapter failed closed on 2026-12-01 ("unexpected request keys ['text']") for mai-code-2 and mai-code-2-flash, as
it did for gpt-5.3-codex on 2026-11-16. This wraps CopilotSubject.audit_wire to note each wire request's key list and
its `text` and `reasoning` values (nothing else: header-like keys are never written). One call per model, Copilot
credits (a few). Usage: .venv/bin/python eval/audits/copilot-mai-code-2-20261201/capture_text_key.py <out.json> <model>...
"""
import json
import sys

from bca.liveeval import vendor_copilot
from bca.liveeval.vendor_copilot import CopilotSubject, wire_requests

out, models = sys.argv[1], sys.argv[2:]
seen = {}
orig = CopilotSubject.audit_wire


def audit(self, home, prompt, p, *, required):
    text = "".join(f.read_text(errors="replace") + "\n" for f in sorted((home / "copilot/logs").glob("*.log")))
    seen[self.model] = [{"keys": sorted(b), "text": b.get("text"), "reasoning": b.get("reasoning")}
                        for b in wire_requests(text) if isinstance(b, dict)]
    return orig(self, home, prompt, p, required=required)


CopilotSubject.audit_wire = audit
for m in models:
    r = CopilotSubject(m, timeout=180).complete("Reply with the single word: ok")
    seen.setdefault(m, [])
    print(m, "ok" if r.ok else r.error[:120], json.dumps(seen[m]))
json.dump(seen, open(out, "w"), indent=1)
