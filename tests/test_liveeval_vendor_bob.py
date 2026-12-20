"""BobSubject (bca.liveeval.vendor_bob) against a fake `bob`: the tool-less mode, the switches, the key, and every
fail-closed check on the stream and on the task record Bob keeps in its home (backlog U08)."""

import hashlib
import json
import stat
import sys
import textwrap

import pytest

from bca.liveeval import runner, vendor_bob
from bca.liveeval.subject import SYSTEM_PROMPT
from bca.liveeval.vendor_bob import BOB_MODE, BOB_TOOL_GROUPS, BobSubject, bob_template, read_bob_key
from bca.liveeval.vendor_base import IsolationError

# A stand-in for Bob's own system prompt around the role definition (the real one is 6,758 characters).
FAKE_SYSTEM = ("<role_definition>\n{SYSTEM}\n</role_definition>\n\n<tool_use>\n- tools\n</tool_use>\n"
               "<environment_info>\nThe currently active workspace folder is {WORKSPACE}\nPlatform: linux\n"
               "Release: {RELEASE}\nArchitecture: arm64\n</environment_info>")

FAKE_BOB = textwrap.dedent('''\
    #!{python}
    import json, os, sqlite3, sys
    if sys.argv[1:] == ["--version"]:
        print("2.1.0\\ncommit: fake"); sys.exit(0)
    args = sys.argv[1:]
    scen = json.load(open("{scen}"))
    json.dump({{"argv": args, "env": {{k: os.environ.get(k) for k in
               ("HOME", "TMPDIR", "BOB_API_KEY", "BOB_SHELL_MODEL_TIER", "XDG_CONFIG_HOME")}},
               "mode_file": open(os.path.join(os.environ["HOME"], ".bob/settings/custom_modes.yaml")).read(),
               "settings": open(os.path.join(os.environ["HOME"], ".bob/settings/settings.json")).read()}},
              open("{log}", "w"))
    if scen.get("stderr"):
        sys.stderr.write(scen["stderr"]); sys.exit(1)
    prompt = args[args.index("--") + 1] if "--" in args else sys.stdin.read()
    if scen.get("stdin_strip"):
        prompt = prompt.strip()
    if scen.get("stdin_chomp"):
        prompt = prompt[:-1]
    roles = json.loads(open(os.path.join(os.environ["HOME"], ".bob/settings/custom_modes.yaml")).read())
    role = roles["customModes"][0]["roleDefinition"]
    system = scen["system"].replace("{{SYSTEM}}", role).replace("{{WORKSPACE}}", os.getcwd()).replace(
        "{{RELEASE}}", "9.9.9-test")
    user = {{"role": "user", "content": scen.get("user", prompt), "availableTools": scen.get("tools", []),
            "_meta": {{"mode": {{"id": scen.get("mode", "{mode}"), "groups": scen.get("groups", [])}}}}}}
    asst = {{"role": "assistant", "content": scen["answer"], "id": "a1", "_meta": {{}}, "stop": True}}
    asst.update(scen.get("asst_extra", {{}}))
    db = os.path.join(os.environ["HOME"], ".bob/db"); os.makedirs(db, exist_ok=True)
    con = sqlite3.connect(os.path.join(db, "bob.db"))
    con.execute("create table tasks (id text)"); con.execute("create table messages (role text, data text, created_at int)")
    for _ in range(scen.get("tasks", 1)):
        con.execute("insert into tasks values ('t1')")
    msgs = [("system", {{"role": "system", "content": system}}), ("user", user), ("assistant", asst)]
    msgs += [(r, d) for r, d in scen.get("more", [])]
    for i, (r, d) in enumerate(msgs):
        con.execute("insert into messages values (?, ?, ?)", (r, json.dumps(d), i))
    con.commit(); con.close()
    events = scen.get("events") or [
        {{"type": "message", "role": "user", "content": prompt}},
        {{"type": "message", "role": "assistant", "content": scen["answer"]}},
        {{"type": "result", "status": "success", "stats": {{"task_id": "t1", "duration_ms": 5,
          "session_costs": 0.006, "tool_calls": 0}}}}]
    for e in events:
        print(json.dumps(e), flush=True)
''')

ANSWER = "```cobol\n       IDENTIFICATION DIVISION.\n```"


@pytest.fixture
def bob(tmp_path, monkeypatch):
    exe = tmp_path / "bob"  # the adapter passes the child an allowlisted environment: paths are baked in
    exe.write_text(FAKE_BOB.format(python=sys.executable, mode=BOB_MODE, scen=tmp_path / "scen.json",
                                   log=tmp_path / "log.json"))
    exe.chmod(exe.stat().st_mode | stat.S_IEXEC)
    key = tmp_path / "bob.env"
    key.write_text("BOB_API_KEY=k" + "x" * 40 + "\n")
    monkeypatch.setenv("BCA_BOB_ENV", str(key))
    monkeypatch.setattr(vendor_bob, "BOB_LEDGER", tmp_path / "bob-spend.json")
    monkeypatch.setattr(vendor_bob, "BOB_CAP", 1.0)
    monkeypatch.setitem(vendor_bob.BOB_TEMPLATES, "2.1.0",
                        frozenset({hashlib.sha256(FAKE_SYSTEM.encode()).hexdigest()}))

    def run(prompt="Write a program.\n", **scenario):
        scen = {"system": FAKE_SYSTEM, "answer": ANSWER, **scenario}
        f = tmp_path / "scen.json"
        f.write_text(json.dumps(scen))
        s = BobSubject("premium", binary=str(exe), timeout=30)
        r = s.complete(prompt)
        log = json.loads((tmp_path / "log.json").read_text())
        return r, log

    return run


def test_a_clean_call_is_scored_from_the_task_record(bob):
    r, log = bob()
    assert r.ok and r.text == ANSWER and not r.error
    assert r.usage["bobcoins"] == 0.006
    assert r.model_source == "requested"  # Bob never says which model answered


def test_every_tool_group_is_off_and_the_mode_carries_the_system_prompt(bob):
    _, log = bob()
    a = log["argv"]
    assert a[a.index("--disable-tool-groups") + 1].split(",") == list(BOB_TOOL_GROUPS)
    for flag in ("--disable-mcp", "--disable-subagents", "--accept-license"):
        assert flag in a
    assert a[a.index("--mode") + 1] == BOB_MODE and a[a.index("--max-turns") + 1] == "1"
    assert a[a.index("--format") + 1] == "stream-json" and a[-2] == "--"
    mode = json.loads(log["mode_file"])["customModes"][0]
    assert mode["roleDefinition"] == SYSTEM_PROMPT and mode["groups"] == [] and mode["customInstructions"] == ""
    assert json.loads(log["settings"]) == {"telemetry": {"enabled": False}}


def test_the_key_and_home_are_private(bob, tmp_path):
    _, log = bob()
    env = log["env"]
    assert env["BOB_API_KEY"] == "k" + "x" * 40 and env["BOB_SHELL_MODEL_TIER"] == "premium"
    assert env["HOME"].startswith("/tmp/subj-home-") and env["TMPDIR"].startswith(env["HOME"])


@pytest.mark.parametrize("scenario,why", [
    ({"tools": [{"name": "read_file"}]}, "tools offered"),
    ({"mode": "agent"}, "mode 'agent'"),
    ({"groups": ["read"]}, "groups ['read']"),
    ({"user": "something else"}, "not the prompt"),
    ({"tasks": 2}, "2 tasks"),
    ({"more": [["assistant", {"role": "assistant", "content": "again"}]]}, "recorded turns"),
    ({"asst_extra": {"tool_calls": [{"name": "x"}]}}, "assistant record keys"),
    ({"system": FAKE_SYSTEM + "\n<available_skills>new</available_skills>"}, "template changed"),
    ({"events": [{"type": "tool_use", "name": "read_file"}]}, "unexpected stream-json event"),
    ({"events": [{"type": "result", "status": "success", "stats": {"tool_calls": 1}}]}, "tool calls reported"),
])
def test_anything_tool_like_or_unexpected_fails_closed(bob, scenario, why):
    r, _ = bob(**scenario)
    assert not r.ok and r.error.startswith("isolation:") and why in r.error
    assert runner.infra_kind(r.error) == "fatal"


def test_a_rejected_key_is_a_fatal_infrastructure_error(bob):
    r, _ = bob(stderr="Error: Request Failed. Invalid or expired API key.\n")
    assert not r.ok and "Invalid or expired API key" in r.error
    assert runner.infra_kind(r.error) == "fatal"


def test_an_unaudited_tier_is_refused_before_any_call():
    with pytest.raises(ValueError, match="not audited"):
        BobSubject("ultra", binary="/bin/false")


def test_the_template_takes_out_only_the_call_s_own_parts():
    msg = FAKE_SYSTEM.replace("{SYSTEM}", SYSTEM_PROMPT).replace("{WORKSPACE}", "/tmp/subj-abc").replace(
        "{RELEASE}", "7.0.0-1025-nvidia")
    assert bob_template(msg, SYSTEM_PROMPT) == FAKE_SYSTEM
    with pytest.raises(ValueError):
        bob_template(msg.replace(SYSTEM_PROMPT, "other"), SYSTEM_PROMPT)


def test_a_missing_key_file_is_an_isolation_error(tmp_path):
    with pytest.raises(IsolationError, match="cannot read"):
        read_bob_key(tmp_path / "absent.env")
    (tmp_path / "empty.env").write_text("# nothing\n")
    with pytest.raises(IsolationError, match="no BOB_API_KEY"):
        read_bob_key(tmp_path / "empty.env")


def test_spend_is_booked_at_the_reported_cost(bob, tmp_path):
    r, _ = bob()
    assert r.ok and any("0.0060 Bobcoins this call" in n for n in r.notes)
    d = json.loads((tmp_path / "bob-spend.json").read_text())["bob:premium"]
    assert d["spent"] == 0.006 and d["calls"] == 1 and d["reserved"] == {}


def test_a_call_with_no_reported_cost_stays_charged_at_the_reservation(bob, tmp_path):
    r, _ = bob(stderr="Error: Request Failed. Invalid or expired API key.")
    assert not r.ok and runner.infra_kind(r.error) == "fatal"
    d = json.loads((tmp_path / "bob-spend.json").read_text())["bob:premium"]
    assert d["spent"] == vendor_bob.BOB_RESERVE


def test_the_cap_stops_the_run_before_any_call(bob, tmp_path, monkeypatch):
    monkeypatch.setattr(vendor_bob, "BOB_CAP", 0.05)  # below one reservation
    (tmp_path / "log.json").write_text("{}")
    r, log = bob()
    assert not r.ok and "bob spend cap reached" in r.error and runner.infra_kind(r.error) == "fatal"
    assert log == {}  # the fake bob never ran


def test_the_default_cap_is_zero(monkeypatch):
    # nothing is spent unless a run script sets BCA_BOB_CAP_COINS
    import importlib
    monkeypatch.delenv("BCA_BOB_CAP_COINS", raising=False)
    try:
        assert importlib.reload(vendor_bob).BOB_CAP == 0.0
    finally:
        importlib.reload(vendor_bob)


def test_an_oversized_prompt_goes_on_stdin_and_is_verified(bob):
    from bca.liveeval.subject import ARGV_PROMPT_MAX
    big = "x" * (ARGV_PROMPT_MAX + 10) + "\n"
    r, log = bob(prompt=big)
    assert r.ok and r.text == ANSWER and "--" not in log["argv"] and big not in log["argv"]


def test_a_stdin_channel_that_alters_the_prompt_fails_closed(bob):
    from bca.liveeval.subject import ARGV_PROMPT_MAX
    r, _ = bob(prompt="x" * (ARGV_PROMPT_MAX + 10) + "  \n", stdin_strip=True)  # more than the final newline
    assert not r.ok and r.error.startswith("isolation:") and "not the prompt" in r.error


def test_stdin_may_drop_only_the_final_newline(bob):
    # seen live 2026-12-16: on stdin Bob drops the prompt's final newline (argv keeps it); that alone is allowed
    from bca.liveeval.subject import ARGV_PROMPT_MAX
    r, _ = bob(prompt="x" * (ARGV_PROMPT_MAX + 10) + "\n", stdin_chomp=True)
    assert r.ok and any("dropped its final newline" in n for n in r.notes)


def test_argv_prompts_must_keep_their_final_newline(bob):
    r, _ = bob(prompt="Write a program.\n", user="Write a program.")
    assert not r.ok and "not the prompt" in r.error


def test_a_spent_bobcoin_allowance_stops_the_run(bob):
    # seen live by COBOL Agent on 2026-12-16, once the trial's 50 Bobcoins were gone
    r, _ = bob(stderr="Error: Budget Exceeded. Oh no! It looks like you've gone over your budget allowance of 50 "
                      "Bobcoins. You can manage your subscription to update your plan and continue.")
    assert not r.ok and runner.infra_kind(r.error) == "fatal"
