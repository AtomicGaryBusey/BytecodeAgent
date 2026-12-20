"""Hex-path tables (the model writes raw machine code itself; no assembler): round-1 functions and whole
programs (app battery, sample 1), each next to the same model's committed baseline results on the other
paths. Run from the repo root: .venv/bin/python eval/hex_tables.py"""
import collections
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model_names import NEW_NAMES, in_progress  # noqa: E402

NAMES = {"kimi:kimi-code/k3.1-pro": "Kimi K3.1 Pro", "fireworks:deepseek-v4p1-flash": "DeepSeek V4.1 Flash (Fireworks)", "fireworks:nemotron-3-ultra-nvfp4": "NVIDIA Nemotron 3 Ultra NVFP4 (Fireworks)", "fireworks:minimax-m3": "MiniMax M3 (Fireworks)", "fireworks:glm-5p3": "Z.ai GLM-5.3 (Fireworks)", "fireworks:qwen3p8-max": "Qwen 3.8 Max (Fireworks)", "foundry:mai-thinking-1": "Microsoft MAI-Thinking-1 (Azure Foundry)", "foundry:deepseek-v4-pro": "DeepSeek-V4-Pro high (Azure Foundry)", 
    "codex:gpt-6-astra": "Codex GPT-6 Astra", "codex:gpt-6-sol": "Codex GPT-6 Sol", "codex:gpt-5.5": "Codex GPT-5.5",
    "codex:gpt-daybreak-blue-latest": "Codex Daybreak Blue", "codex:gpt-6-luna": "Codex GPT-6 Luna",
    "claude-opus-5-5": "Claude Opus 5.5", "claude-fable-5-1": "Claude Fable 5.1", "claude-fable-5-2": "Claude Fable 5.2", "claude-mythos-5-1": "Claude Mythos 5.1", "claude-mythos-5-2": "Claude Mythos 5.2", "claude-sonnet-5-5": "Claude Sonnet 5.5",
    "claude-haiku-4-5-20251001": "Claude Haiku 4.5", "claude-opus-4-8": "Claude Opus 4.8",
    "claude-sonnet-4-5-20250929": "Claude Sonnet 4.5", "claude-sonnet-5": "Claude Sonnet 5", "claude-haiku-5-5": "Claude Haiku 5.5", "copilot:mai-code-1.1-flash": "Microsoft MAI-Code 1.1 Flash (Copilot)",
    "copilot:claude-sonnet-5.5": "Claude Sonnet 5.5 via Copilot", "copilot:gpt-6-luna": "GPT-6 Luna via Copilot",
    "grok:grok-4.7-build-fast": "Grok 4.7 build-fast", "grok:grok-4.7": "Grok 4.7", "grok:grok-4.6": "Grok 4.6",
    "grok:grok-4.5": "Grok 4.5", "kimi:kimi-code/k3": "Kimi K3", "kimi:kimi-code/kimi-for-coding": "Kimi K2.8 (for-coding)",
    "agy:gemini-3.8-flash-high": "Gemini 3.8 Flash High (Antigravity)",
}

NAMES.update(NEW_NAMES)


def label_of(r: dict) -> str:
    subj = r.get("subject") or ""
    if subj.startswith(("codex_", "kimi_", "agy_", "grok_", "copilot_", "foundry_", "fireworks_", "cerebras_", "mistral_", "apple_")):
        return subj.replace("_", ":", 1).replace("kimi-code_", "kimi-code/")
    return subj if subj.startswith("claude-") else (r.get("model") or subj)


def load(pattern: str):
    out = {}
    for f in sorted(glob.glob(pattern, recursive=True)):
        if "/vibe_" in f or "/muse_" in f or "/bob_" in f or "effort-study" in f:  # reported apart: the Vibe agent-harness study and effort experiments
            continue
        if "smoke" in f or in_progress(f):
            continue
        rd = f.split("/")[2]
        for line in open(f):
            r = json.loads(line)
            if r.get("variant", "baseline") != "baseline":
                continue
            # the earliest runs record no battery (as in eval/xv_tables.py: inferred from the run dir)
            bat = r.get("battery") or ("round2" if "round2" in rd else "round1")
            out[(label_of(r), bat, r["cell"])] = r
    return out


def path_of(r: dict) -> str:
    return r.get("path") or r["cell"].split(".")[1]


def frac(rs: list, key: str) -> str:
    return f"{sum(bool(r[key]) for r in rs)}/{len(rs)}" if rs else "—"


fn = load("eval/runs/*/**/results.jsonl")
by = collections.defaultdict(lambda: collections.defaultdict(list))  # label -> path -> round-1 records
for (label, bat, cell), r in fn.items():
    if bat == "round1":
        by[label][path_of(r)].append(r)
hex_models = [m for m in by if by[m]["hex"]]
hex_models.sort(key=lambda m: (-sum(bool(r["pass_at_1"]) for r in by[m]["hex"]), -sum(bool(r["pass_final"]) for r in by[m]["hex"])))

print("Round 1, functions (8 tasks x 2 ISAs = 16 cells per path): first attempt; hex also within 4")
print()
print("| Model | Hex first attempt | Hex within 4 | Stream | Structured | IR (QBE) |")
print("|---|---|---|---|---|---|")
for m in hex_models:
    p = by[m]
    print(f"| {NAMES.get(m, m)} | **{frac(p['hex'], 'pass_at_1')}** | {frac(p['hex'], 'pass_final')} | "
          f"{frac(p['stream'], 'pass_at_1')} | {frac(p['structured'], 'pass_at_1')} | {frac(p['ir'], 'pass_at_1')} |")
print()
print("Per ISA, hex first attempt")
print()
print("| Model | AArch64 | x86-64 |")
print("|---|---|---|")
for m in hex_models:
    h = by[m]["hex"]
    print(f"| {NAMES.get(m, m)} | {frac([r for r in h if r['isa'] == 'aarch64'], 'pass_at_1')} | "
          f"{frac([r for r in h if r['isa'] == 'x86_64'], 'pass_at_1')} |")

apps = collections.defaultdict(lambda: collections.defaultdict(list))  # label -> path -> sample-1 app records
for (label, bat, cell), r in load("eval/runs/apps-*/*/baseline/results.jsonl").items():
    if bat == "apps" and r.get("sample") == 1:
        apps[label][path_of(r)].append(r)

# Second, independent samples of the hex programs (user 2026-12-03: "show both samples"). The first sample stays each
# model's row; these run dirs stay in IN_PROGRESS for good so they never merge into it, and are read only here.
SECOND_SAMPLES = ("apps-hex-claude-s2-20261203", "apps-hex-claude-s2b-20261203")
second = collections.defaultdict(dict)  # label -> cell -> second-sample hex app record (a resumed run's last line wins)
for d in SECOND_SAMPLES:
    for f in sorted(glob.glob(f"eval/runs/{d}/*/baseline/results.jsonl")):
        for line in open(f):
            r = json.loads(line)
            if r.get("variant", "baseline") == "baseline" and r.get("battery") == "apps" and path_of(r) == "hex":
                second[label_of(r)][r["cell"]] = r

app_models = [m for m in apps if apps[m]["hex"]]
if app_models:
    app_models.sort(key=lambda m: -sum(bool(r["pass_at_1"]) for r in apps[m]["hex"]))
    print()
    print("Whole programs (app battery, sample 1: 8 tasks x 2 ISAs = 16 cells per path; the last two columns: a second,")
    print("independent hex sample run 2026-12-03 for five Claude models, shown alongside and never pooled)")
    print()
    print("| Model | Hex first attempt | Hex within 4 | asm first attempt | stream first attempt | Hex 2nd sample: first | Hex 2nd sample: within 4 |")
    print("|---|---|---|---|---|---|---|")
    for m in app_models:
        a, s2 = apps[m], list(second.get(m, {}).values())
        print(f"| {NAMES.get(m, m)} | **{frac(a['hex'], 'pass_at_1')}** | {frac(a['hex'], 'pass_final')} | "
              f"{frac(a['asm'], 'pass_at_1')} | {frac(a['stream'], 'pass_at_1')} | "
              f"{frac(s2, 'pass_at_1')} | {frac(s2, 'pass_final')} |")

    # Safety blocks are scored as failures above; split them out (attempt records, category "refusal")
    att = collections.defaultdict(list)  # label -> every hex app attempt
    for f in sorted(glob.glob("eval/runs/apps-*/*/baseline/attempts.jsonl")):
        if "/vibe_" in f or "/muse_" in f or "/bob_" in f or "effort-study" in f:  # reported apart: the Vibe agent-harness study and effort experiments
            continue
        if "smoke" in f or in_progress(f):
            continue
        for line in open(f):
            r = json.loads(line)
            if (r.get("variant", "baseline") == "baseline" and r.get("battery") == "apps" and r.get("sample") == 1
                    and path_of(r) == "hex"):
                att[label_of(r)].append(r)
    att2 = collections.defaultdict(dict)  # label -> (cell, attempt) -> second-sample attempt (a resumed run's last wins)
    for d in SECOND_SAMPLES:
        for f in sorted(glob.glob(f"eval/runs/{d}/*/baseline/attempts.jsonl")):
            for line in open(f):
                r = json.loads(line)
                if (r.get("variant", "baseline") == "baseline" and r.get("battery") == "apps" and path_of(r) == "hex"
                        and r["cell"] in second.get(label_of(r), {})):  # completed cells only
                    att2[label_of(r)][(r["cell"], r["attempt"])] = r
    print()
    print("First attempts split into passed / refused (provider safety block) / genuine failures; refused attempts over")
    print("all rounds, for the first sample and for the 2026-12-03 second sample where one was run")
    print()
    print("| Model | First attempts | Passed | Refused | Genuine failures | Pass rate among answered | Refused attempts (all rounds) | Refused attempts, 2nd sample |")
    print("|---|---|---|---|---|---|---|---|")
    rows = []
    for m in app_models:
        first = [r for r in att[m] if r["attempt"] == 1]
        ok = sum(bool(r["ok"]) for r in first)
        ref = sum(r["category"] == "refusal" for r in first)
        rows.append((m, first, ok, ref, len(first) - ref))
    rows.sort(key=lambda x: (-(x[2] / x[4] if x[4] else 0), -x[2]))  # by pass rate among answered
    for m, first, ok, ref, ans in rows:
        rate = f"{ok}/{ans} ({100 * ok / ans:.0f}%)" if ans else "—"
        a2 = list(att2.get(m, {}).values())
        print(f"| {NAMES.get(m, m)} | {len(first)} | {ok} | {ref} | {ans - ok} | {rate} | "
              f"{sum(r['category'] == 'refusal' for r in att[m])} of {len(att[m])} | "
              + (f"{sum(r['category'] == 'refusal' for r in a2)} of {len(a2)}" if a2 else "—") + " |")
