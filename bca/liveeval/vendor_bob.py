"""IBM Bob Shell (`bob run`) as a tool-less subject (`bob:<tier>`): an AGENT-HARNESS study, reported apart (like
vendor_vibe / vendor_muse), because Bob always wraps our system prompt in its own (see "Extras" below). The user
allowed that exception on 2026-12-16 ("Separate harness row"). Ported from COBOLAgent's cba/liveeval/vendor_bob.py
(COBOL Agent (ZGX), backlog U08, commit c0977c7 of 2026-12-16; its stdin change, made from ours, is 11420e4), whose audit this relies on; differences here: the
system prompt is bca's SYSTEM_PROMPT, the binary is COBOLAgent's install (BCA_BOB), and a run-wide Bobcoin cap.

Run: `bob run --accept-license --format stream-json --mode cba-subject --max-turns 1 --disable-mcp
--disable-subagents --disable-tool-groups <every group> -- PROMPT` in the empty per-call workdir, with HOME,
TMPDIR and XDG_* inside the private home. Bob Shell 2.1.0 keeps all of its state under $HOME/.bob (settings,
custom modes, the task database, logs, global rules, AGENTS.md) and reads /etc/bob/policy.json (absent here), so a
fresh HOME holds none of the user's. The owner accepted IBM's licence (L-EBQG-R9G8MA) on 2026-12-15; that is what
`--accept-license` records. Telemetry is switched off in settings.json; Bob still registers a telemetry client
for IBM's own gateway (api.us-east.bob.ibm.com, the same host the prompt goes to), seen in its log.

Credentials: an Inference-type API key, read from `~/.config/cba/bob.env` (BOB_API_KEY=..., mode 600; written by
the owner with ~/COBOL/tools/bob/set-bob-key.sh; reused in place, user 2026-12-16) and handed to the child in BOB_API_KEY only. Nothing is copied into
or back from the home. An invalid key ends with "Invalid or expired API key" (fatal in the runner).

Model (A5): not pinnable. Bob's tiers fast / premium / ultra (BOB_SHELL_MODEL_TIER) all map to the gateway model
`premium-ide` in production (bob.js: Ivo), behind a server-side router, and neither the stream nor the task record
names the model that answered. So the subject is the product -- "Bob Shell <version>, tier <tier>, on <date>" --
and the model is always "requested". Only `bob:premium` is accepted until another tier is audited.

Tools. Every tool group is disabled (read, edit, execute, browser, mcp, skill, todo, artifact, subtask, subagent,
mode, plan) and the custom mode `cba-subject` (custom_modes.yaml in the private home) has `groups: []`; its
roleDefinition is the call's system prompt. Bob records each task in $HOME/.bob/db/bob.db (SQLite: tasks,
messages). `finish` reads that record before the home is deleted and fails CLOSED unless: one task; messages are
exactly [system, user, assistant]; the user turn is the prompt verbatim (given in argv after `--`) with
`availableTools == []` and the mode `cba-subject` with no groups; the system message, with the call's system prompt,
the workspace path and the kernel release taken out, hashes to an audited template (BOB_TEMPLATES); the assistant
message has no tool call. The stream is allowlisted too: `message` (user echo, assistant text) and one `result`
with status success and `tool_calls == 0`; `tool_use`, `tool_result` or anything else fails closed.

Extras the model sees (A2). Bob's own system prompt wraps the role definition (6,758 characters of template, the
system prompt substituted): grounding rules, "minimal change" discipline, tool-use guidance (the tool list sent is
empty), markdown link rules, a note on <environment_details>, base rules ("run the relevant validation"...), a list
of five bundled skills (use_skill is not offered, so none can be loaded), a language preference, and the
environment (the workspace path, linux, the kernel release, arm64, /bin/bash). The user turn carries an
`envContext` block with the date-time and the mode name. These are the product's scaffolding: part of the subject,
recorded, not removable. A model answering with a fake `<tool_call>` in its TEXT (seen once in the audit with no
tools offered) is just text: scored as written.

Cost: `result.stats.session_costs` in Bobcoins (usage["bobcoins"]); the audit's pilot task cost 0.006.
`--max-cost` is checked between turns only, so it never cuts a one-turn answer; it is passed as a guard anyway.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import threading
from pathlib import Path

from bca.liveeval.subject import SYSTEM_PROMPT, Response
from bca.liveeval.vendor_base import CliSubject, IsolationError, Parsed
from bca.liveeval.vendor_foundry import Ledger

BOB_MODE = "cba-subject"
BOB_TOOL_GROUPS = ("read", "edit", "execute", "browser", "mcp", "skill", "todo", "artifact", "subtask", "subagent",
                   "mode", "plan")
BOB_TIERS = ("premium",)  # audited; fast/ultra map to the same gateway model in production but are not audited
BOB_MAX_COST = 1.0  # Bobcoins per call (a guard: a pilot task costs ~0.006)
BOB_SETTINGS = {"telemetry": {"enabled": False}}
BOB = Path(os.environ.get("BCA_BOB", "~/COBOL/tools/bob/node_modules/.bin/bob")).expanduser()
# The run-wide Bobcoin cap (user 2026-12-16: full set, capped at 40 of the trial's 50; overage is off on the account).
# Default 0: nothing runs unless a run script sets it. Each call reserves BOB_RESERVE and settles at the cost Bob
# reports (result.stats.session_costs); a call that reports none stays charged at the reservation.
BOB_LEDGER = Path(os.environ.get("BCA_BOB_LEDGER", "~/.local/state/bca/bob-spend.json")).expanduser()
BOB_CAP = float(os.environ.get("BCA_BOB_CAP_COINS", "0"))
BOB_RESERVE = 0.1  # Bobcoins: 2.0 per M context tokens (COBOL Agent, measured), so 50,000 tokens
BOB_EVENTS = frozenset({"message", "result", "error"})
# sha256 of Bob's system prompt with the role definition -> {SYSTEM}, the workspace path -> {WORKSPACE} and the
# kernel release -> {RELEASE} (bob_template), per audited Bob Shell version.
BOB_TEMPLATES = {"2.1.0": frozenset({"a3566dae78bc5ae4e12093d16e352e7d5f4d44b79c81438aa51f18c0885c57a8"})}


def bob_mode_yaml(system: str) -> str:
    """custom_modes.yaml for the private home: one mode, no tool groups, the system prompt as its role."""
    return json.dumps({"customModes": [{"slug": BOB_MODE, "name": "CBA subject", "roleDefinition": system,
                                        "groups": [], "customInstructions": "", "whenToUse": "",
                                        "description": "tool-less answerer"}]}, indent=1) + "\n"  # JSON is YAML


def bob_template(system_message: str, system: str) -> str:
    """Bob's system message with the call's own parts taken out (see BOB_TEMPLATES)."""
    if system_message.count(system) != 1:
        raise ValueError("the system prompt is not in Bob's system message exactly once")
    t = system_message.replace(system, "{SYSTEM}")
    t = re.sub(r"(The currently active workspace folder is )\S+", r"\1{WORKSPACE}", t)
    return re.sub(r"(?m)^(Release: ).*$", r"\1{RELEASE}", t)


def bob_key_file() -> Path:
    return Path(os.environ.get("BCA_BOB_ENV", Path.home() / ".config" / "cba" / "bob.env"))


def read_bob_key(path: Path | None = None) -> str:
    path = path or bob_key_file()
    try:
        for line in path.read_text().splitlines():
            k, sep, v = line.partition("=")
            if sep and k.strip() == "BOB_API_KEY" and v.strip():
                return v.strip()
    except OSError as e:
        raise IsolationError(f"isolation: cannot read the Bob API key file {path}: {e}") from e
    raise IsolationError(f"isolation: no BOB_API_KEY in {path} (run ~/COBOL/tools/bob/set-bob-key.sh)")


class BobSubject(CliSubject):
    vendor = "bob"
    binary_name = "bob"
    efforts = ()
    audited_versions = ("2.1.0",)
    deliver_at_end = True  # the task record, not the stream, is the answer (see finish)
    streams_text = False

    def __init__(self, model: str, **kw):
        if model not in BOB_TIERS:
            raise ValueError(f"bob: tier {model!r} is not audited; have {', '.join(BOB_TIERS)} (bob:<tier>)")
        kw.setdefault("binary", str(BOB))
        super().__init__(model, **kw)
        self._call = threading.local()
        self.system_prompt = SYSTEM_PROMPT
        self.ledger = Ledger(path=BOB_LEDGER, cap=BOB_CAP)

    def complete(self, prompt: str, on_text=None, *, raw_path: str = "", timeout: float | None = None) -> Response:
        key = f"bob:{self.model}"
        token = self.ledger.reserve(key, BOB_RESERVE)
        if token is None:
            return Response("", ok=False, error=f"bob spend cap reached: {self.ledger.spent(key):.3f} Bobcoins spent "
                            f"of {self.ledger.cap:.2f} (BCA_BOB_CAP_COINS)")
        r = None
        try:
            r = super().complete(prompt, on_text, raw_path=raw_path, timeout=timeout)
            return r
        finally:
            cost = (r.usage or {}).get("bobcoins") if r is not None else None
            cost = float(cost) if isinstance(cost, (int, float)) else BOB_RESERVE
            total = self.ledger.settle(key, token, cost)
            if r is not None:
                r.notes.append(f"bob spend: {cost:.4f} Bobcoins this call, {total:.3f} of {self.ledger.cap:.2f}")

    def default_home(self) -> Path:
        return bob_key_file().parent  # nothing is copied from it (home_files is empty)

    def prepare_home(self, home: Path) -> None:
        try:
            settings = home / ".bob" / "settings"
            settings.mkdir(parents=True, mode=0o700)
            (settings / "settings.json").write_text(json.dumps(BOB_SETTINGS) + "\n")
            (settings / "custom_modes.yaml").write_text(bob_mode_yaml(self.system_prompt))
            for d in ("tmp", ".config", ".cache", ".local/share", ".local/state"):
                (home / d).mkdir(parents=True, exist_ok=True, mode=0o700)
        except OSError as e:
            raise IsolationError(f"isolation: cannot set up the bob home {home}: {e}") from e
        self._call.home = home
        self._call.key = read_bob_key()
        self._call.result = None
        self._call.system = self.system_prompt

    # A prompt over ARGV_PROMPT_MAX (a repair that quotes a runaway answer: Bob stops one at ~150 KB with "Maximum
    # response length reached") goes on stdin with no prompt argument (COBOL Agent: stdin works in 2.1.0). Not in
    # Bob's --help, so it is checked on every such call: finish() requires the recorded user turn to equal the prompt
    # exactly, so a stdin channel that drops or alters anything fails closed (an isolation error, never scored). The
    # one difference measured live (2026-12-16, a 152 KB repair prompt): on stdin Bob drops the prompt's final
    # newline, which it keeps from argv; that single trailing "\n" is allowed on stdin calls and noted, nothing else.
    stdin_prompt = True

    def argv(self, prompt: str, home: Path) -> list[str]:
        self._call.prompt = prompt
        argv = [self.binary, "run", "--accept-license", "--format", "stream-json", "--mode", BOB_MODE,
                "--max-turns", "1", "--max-cost", str(BOB_MAX_COST), "--disable-mcp", "--disable-subagents",
                "--disable-tool-groups", ",".join(BOB_TOOL_GROUPS)]
        self._call.stdin = self.prompt_on_stdin(prompt)
        return argv if self._call.stdin else argv + ["--", prompt]

    def extra_env(self, home: Path) -> dict[str, str]:
        return {"HOME": str(home), "TMPDIR": str(home / "tmp"), "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_CACHE_HOME": str(home / ".cache"), "XDG_DATA_HOME": str(home / ".local/share"),
                "XDG_STATE_HOME": str(home / ".local/state"), "BOB_API_KEY": self._call.key,
                "BOB_SHELL_MODEL_TIER": self.model, "BOB_LOG_LEVEL": "info"}

    def describe(self) -> dict:
        d = super().describe()
        d["model_note"] = ("Bob routes server-side (every tier is gateway model premium-ide in 2.1.0); the "
                           "subject is the product, not a model")
        return d

    # -- the stream -------------------------------------------------------------------------------

    def on_event(self, ev: dict, p: Parsed) -> str | None:
        typ = ev.get("type")
        if typ not in BOB_EVENTS:
            p.violations.append(f"unexpected stream-json event {json.dumps(ev)[:160]}")
            return None
        if typ == "error":
            p.error = f"bob: {ev.get('message') or ev.get('error') or json.dumps(ev)[:300]}"
        elif typ == "message":
            if ev.get("role") not in ("user", "assistant") or not isinstance(ev.get("content"), str):
                p.violations.append(f"unexpected message event {json.dumps(ev)[:160]}")
        elif typ == "result":
            if self._call.result is not None:
                p.violations.append("two result events")
            self._call.result = ev
            stats = ev.get("stats") or {}
            if stats.get("tool_calls") != 0:
                p.violations.append(f"tool calls reported: {stats.get('tool_calls')!r}")
            if ev.get("status") != "success" and not p.error:
                p.error = f"bob: result status {ev.get('status')!r}"
            cost = stats.get("session_costs")
            p.usage = {"bobcoins": cost, "duration_ms": stats.get("duration_ms"), "task_id": stats.get("task_id")}
        return None

    def finish(self, p: Parsed, returncode: int | None, stderr: str) -> None:
        if returncode not in (0, None):
            if not p.error:
                p.error = f"bob: {stderr.strip()[-400:] or f'exit status {returncode}'}"
            return
        if p.error:
            return
        if self._call.result is None:
            p.violations.append("no result event")
            return
        db = self._call.home / ".bob" / "db" / "bob.db"
        if not db.is_file():
            raise IsolationError(f"no task record at {db}")
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        try:
            tasks = con.execute("select id from tasks").fetchall()
            rows = con.execute("select role, data from messages order by created_at, rowid").fetchall()
        finally:
            con.close()
        if len(tasks) != 1:
            p.violations.append(f"{len(tasks)} tasks recorded, expected 1")
            return
        if [r for r, _ in rows] != ["system", "user", "assistant"]:
            p.violations.append(f"recorded turns {[r for r, _ in rows]}, expected system, user, assistant")
            return
        sysm, user, asst = (json.loads(d) for _, d in rows)
        tmpl = bob_template(sysm.get("content", ""), self._call.system)
        digest = hashlib.sha256(tmpl.encode()).hexdigest()
        if digest not in BOB_TEMPLATES.get(self.cli_version, ()):
            p.violations.append(f"Bob's system prompt template changed (sha256 {digest}); re-audit")
        expected = self._call.prompt
        if getattr(self._call, "stdin", False) and expected.endswith("\n") and user.get("content") == expected[:-1]:
            expected = expected[:-1]
            p.notes.append("prompt on stdin: Bob dropped its final newline")
        if user.get("content") != expected:
            p.violations.append("the recorded user turn is not the prompt")
        if user.get("availableTools") != []:
            p.violations.append(f"tools offered: {json.dumps(user.get('availableTools'))[:160]}")
        mode = (user.get("_meta") or {}).get("mode") or {}
        if mode.get("id") != BOB_MODE or mode.get("groups") != []:
            p.violations.append(f"mode {mode.get('id')!r} with groups {mode.get('groups')!r}")
        if set(asst) - {"role", "content", "id", "_meta", "stop"} or not isinstance(asst.get("content"), str):
            p.violations.append(f"unexpected assistant record keys {sorted(asst)}")
        p.text = asst.get("content", "")
        p.notes.append(f"bob task {self._call.result.get('stats', {}).get('task_id')}, "
                       f"{p.usage.get('bobcoins')} Bobcoins")
