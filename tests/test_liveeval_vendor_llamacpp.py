"""llamacpp:<model> (bca.liveeval.vendor_llamacpp) against a fake llama-server: the build audit, the per-slot
context from /props, the context-cut budget rule, the gateway fallback, and error classification."""

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from bca.liveeval.runner import infra_kind
from bca.liveeval.token_budget import CURRENT_BATTERY
from bca.liveeval.vendor_llamacpp import LlamaCppSubject
from bca.liveeval.vendors import VENDORS, make_subject, split_spec

MODEL = "gpt-oss-20b"


class Fake:
    def __init__(self):
        self.build = "b12774-17152752"
        self.n_ctx = 40000
        self.props = True  # False: /props hidden (a gateway)
        self.finish = "stop"
        self.prompt_tokens = 300
        self.completion_tokens = 10
        self.requests = []


def serve(fake: Fake):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _json(self, obj, code=200):
            data = json.dumps(obj).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path == "/props" and fake.props:
                return self._json({"build_info": fake.build, "total_slots": 4,
                                   "model_path": "/srv/private/models/gpt-oss-20b-MXFP4.gguf",
                                   "default_generation_settings": {"n_ctx": fake.n_ctx}})
            if self.path == "/v1/models":
                return self._json({"object": "list", "data": [{"id": MODEL, "owned_by": "llamacpp"}]})
            self._json({"error": "nope"}, 404)

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])) or b"{}")
            fake.requests.append(body)
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            for ev in ({"model": MODEL, "choices": [{"index": 0, "delta": {"content": "ret\n"}, "finish_reason": None}]},
                       {"model": MODEL, "choices": [{"index": 0, "delta": {}, "finish_reason": fake.finish}]},
                       {"model": MODEL, "choices": [], "usage": {"prompt_tokens": fake.prompt_tokens,
                                                                  "completion_tokens": fake.completion_tokens}}):
                self.wfile.write(b"data: " + json.dumps(ev).encode() + b"\n\n")
            self.wfile.write(b"data: [DONE]\n\n")

    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


@pytest.fixture
def env(monkeypatch):
    for k in ("URL", "KEY_FILE", "SLOTS", "DECLARED_VERSION", "DECLARED_MAX_MODEL_LEN"):
        monkeypatch.delenv(f"BCA_LLAMACPP_{k}", raising=False)
    fake = Fake()
    srv = serve(fake)
    yield fake, f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()


def subj(url, model=MODEL):
    s = LlamaCppSubject(model, url=url, timeout=30)
    s._lockfile = s._lockfile + f".{id(s)}"
    return s


def test_registry_and_spec():
    assert split_spec("llamacpp:gpt-oss-20b@budget") == ("llamacpp", "gpt-oss-20b@budget")
    assert VENDORS["llamacpp"] is LlamaCppSubject
    s = make_subject("llamacpp:gpt-oss-20b@budget", timeout=60)
    assert s.name == "llamacpp:gpt-oss-20b@budget" and s.budget_mode and s.port == 8080


def test_audited_build_per_slot_context_and_private_path(env):
    fake, url = env
    s = subj(url)
    d = s.describe()
    assert d["vendor"] == "llamacpp" and d["cli_version"] == "llamacpp b12774-17152752"
    info = d["llamacpp"]
    assert info["max_model_len"] == 40000 and info["total_slots"] == 4
    assert info["model_path"] == "gpt-oss-20b-MXFP4.gguf"  # the operator's directories are not recorded
    r = s.complete("p")
    assert r.ok and r.text == "ret\n" and "max_tokens" not in fake.requests[-1]


def test_unaudited_build_is_fatal(env):
    fake, url = env
    fake.build = "b12775-abcdef0"
    r = subj(url).complete("p")
    assert not r.ok and "not an audited version" in r.error and infra_kind(r.error) == "fatal"


def test_unknown_model_and_dead_server_are_fatal(env):
    _, url = env
    r = subj(url, "nope").complete("p")
    assert "llamacpp model" in r.error and "not served" in r.error and infra_kind(r.error) == "fatal"
    r = subj("http://127.0.0.1:9").complete("p")
    assert "llamacpp server unreachable" in r.error and infra_kind(r.error) == "fatal"


def test_context_cut_in_budget_mode_scores_as_the_budget(env):
    fake, url = env
    fake.finish, fake.prompt_tokens, fake.completion_tokens = "length", 2000, 37995  # 39995 of 40000
    s = LlamaCppSubject(MODEL + "@budget", url=url, timeout=30)
    tok = CURRENT_BATTERY.set("round2")
    try:
        r = s.complete("p")
    finally:
        CURRENT_BATTERY.reset(tok)
    assert fake.requests[-1]["max_tokens"] == 49152
    assert not r.ok and r.timed_out and r.error == "timeout"
    assert any("cut by the context" in n and "context 40000" in n for n in r.notes)


def test_filling_the_context_without_a_budget_fails_closed(env):
    fake, url = env
    fake.finish, fake.prompt_tokens, fake.completion_tokens = "length", 2000, 38000
    r = subj(url).complete("p")
    assert not r.ok and r.error.startswith("isolation:") and "context window" in r.error


def test_length_short_of_the_context_is_not_a_cut(env):
    fake, url = env  # finish "length" with room left in the context and the budget: not ours to excuse
    fake.finish, fake.prompt_tokens, fake.completion_tokens = "length", 2000, 1000
    s = LlamaCppSubject(MODEL + "@budget", url=url, timeout=30)
    tok = CURRENT_BATTERY.set("round1")
    try:
        r = s.complete("p")
    finally:
        CURRENT_BATTERY.reset(tok)
    assert not r.ok and r.error.startswith("isolation:")


def test_gateway_hiding_props_uses_declared_values(env, monkeypatch):
    fake, url = env
    fake.props = False
    r = subj(url).complete("p")
    assert not r.ok and "HTTP 404" in r.error  # nothing declared: fails closed
    monkeypatch.setenv("BCA_LLAMACPP_DECLARED_VERSION", "b12774-17152752")
    monkeypatch.setenv("BCA_LLAMACPP_DECLARED_MAX_MODEL_LEN", "40000")
    s = subj(url)
    d = s.describe()
    assert d["llamacpp"]["max_model_len"] == 40000 and s.setup()["declared_by_operator"]
    assert s.complete("p").ok
