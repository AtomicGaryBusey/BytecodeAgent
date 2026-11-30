# Live-model eval: agent-harness studies (Mistral Vibe, Meta Muse Code)

> **These rows are not comparable with any other table in this repository and are never ranked with them.** Every
> other row is tool-free: the model receives our system prompt, the task prompt, and nothing else. Two vendors'
> coding-agent CLIs cannot be configured that way, so their models are measured *inside the vendor's agent harness*
> and reported here, apart. Plans: Mistral Vibe on the user's Mistral Pro plan (a $300 monthly Vibe Code allowance, separate from the
> plan's API allowance, which these runs did not touch; $141 of it was used by 2026-11-12, this study included); Meta Muse Code on a Meta AI account,
> running the `-contributor` models in Meta's contributor tier (sessions are shared with Meta): Muse Spark 1.3 on
> 2026-11-11/12 with no subscription, Muse Wonder Full 1.0 on 2026-11-13 after the user subscribed to Muse Code Power
> Usage (contributor-tier calls count against that subscription's 5-hour and weekly quota). Method and fairness contract for everything else:
> [cross-vendor-methodology.md](cross-vendor-methodology.md).

## Why these are separate

The harness's contract for a CLI subject is: zero tools, our system prompt as the only system text, a private home
per call, and each call verified against the CLI's own record of the request. Two CLIs fail the first two points
and no setting fixes it. Both were audited with a local recorder in front of the vendor's API
(`eval/audits/recorder.py`), which saved the request each CLI actually sent.

| | Mistral Vibe 3.1.2 | Meta Muse Code 1.4.15 / 1.4.18 / 1.4.20 |
|---|---|---|
| Tool definitions in the request | **7, always** (bash, read_file, write_file, edit, run_typescript, search_tool_functions, skill); no setting removes them | **None** (`--preset empty`: the request has no `tools` field) |
| Can a tool run? | No. `disabled_tools = ["*"]` denies every one and the headless `ask` agent cannot be approved; a denied attempt is counted, a tool that ran is an isolation failure | Nothing to run |
| System text | A ~6,800-character Vibe agent prompt with our system prompt embedded in it (`--system-prompt-file` replaces only an inner section) | Muse's own agent prompt, 60,598 characters on 1.4.15 and 63,961 on 1.4.18 (identity, tone, repository work, tool-use sections), with our system prompt appended as its tail; plus a 27,000-28,000-character developer message of workspace reminders |
| Effort | Catalog default, `high` for both models | CLI default, `max` (the CLI's help says `high`; the recorded request says `max`) |
| Turns | `--max-turns 4` (room to answer after a denied tool call) | One model step |
| Hidden resampling | None seen | **Yes**: a stream guard discards a sample containing characters of another script and samples again |
| Reported model | Not reported by the CLI (requested id recorded) | Reported, and checked on every call |

So these numbers answer "how does the model do inside its vendor's agent harness, with the tools switched off",
not the tool-free question. The task prompts, the scoring, the four attempts with repair feedback and the uniform
time limits (180 s, 400 s on the long battery, 900 s for apps) are the same as everywhere else.

## Results

From `eval/harness_tables.py`. Function batteries (224 cells):

| Model (harness) | Round 1 (48) | Round 2 (62) | Long (54) | Adversarial (60) | Pass@1 | Within 4 | Mean attempts |
|---|---|---|---|---|---|---|---|
| Meta Muse Spark 1.3 (Muse Code harness) | 48 | 62 | 52 | 60 | **222/224 (99%)** | 224/224 (100%) | 1.01 |
| Meta Muse Wonder 1.0 (Muse Code harness) | 48 | 62 | 52 | 60 | **222/224 (99%)** | 224/224 (100%) | 1.01 |
| Meta Muse Wonder Full 1.0 (Muse Code harness) | 48 | 61 | 54 | 58 | **221/224 (99%)** | 224/224 (100%) | 1.01 |
| Meta Muse Ember 1.0 (Muse Code harness) | 37 | 46 | 39 | 47 | **169/224 (75%)** | 223/224 (100%) | 1.34 |
| DeepSeek V4.1 Flash (Vibe harness) | 34 | 47 | 36 | 40 | **157/224 (70%)** | 224/224 (100%) | 1.39 |
| Mistral Large 4 (Vibe harness) | 40 | 52 | 22 | 42 | **156/224 (70%)** | 219/224 (98%) | 1.44 |
| GLM-5.3 (Vibe harness) | 31 | 45 | 33 | 37 | **146/224 (65%)** | 219/224 (98%) | 1.56 |
| GLM-5.3 Flash (Vibe harness) | 28 | 36 | 19 | 39 | **122/224 (54%)** | 205/224 (92%) | 1.82 |
| Mistral Medium 3.5 (Vibe harness) | 28 | 27 | 11 | 25 | **91/224 (41%)** | 154/224 (69%) | 2.38 |

By path, and the app and hex batteries:

| Model (harness) | Stream | Structured | IR (QBE) | Apps, first attempt (96) | Apps within 4 | Hex functions, first / within 4 (16) | Hex programs, first / within 4 (16) |
|---|---|---|---|---|---|---|---|
| Meta Muse Spark 1.3 (Muse Code harness) | 76/76 | 73/74 | 73/74 | 90/96 | 96/96 | 15/16 / 16/16 | 14/16 / 16/16 |
| Meta Muse Wonder 1.0 (Muse Code harness) | 76/76 | 74/74 | 72/74 | 95/96 | 96/96 | 15/16 / 16/16 | 10/16 / 16/16 |
| Meta Muse Wonder Full 1.0 (Muse Code harness) | 75/76 | 73/74 | 73/74 | 95/96 | 96/96 | 14/16 / 16/16 | 15/16 / 16/16 |
| Meta Muse Ember 1.0 (Muse Code harness) | 70/76 | 68/74 | 31/74 | 78/96 | 96/96 | 9/16 / 16/16 | 4/16 / 13/16 |
| DeepSeek V4.1 Flash (Vibe harness) | 67/76 | 44/74 | 46/74 | 81/96 | 96/96 | 10/16 / 16/16 | 2/16 / 6/16 |
| Mistral Large 4 (Vibe harness) | 67/76 | 48/74 | 41/74 | 65/96 | 96/96 | 9/16 / 14/16 | 3/16 / 8/16 |
| GLM-5.3 (Vibe harness) | 65/76 | 37/74 | 44/74 | 48/96 | 89/96 | 5/16 / 15/16 | 0/16 / 3/16 |
| GLM-5.3 Flash (Vibe harness) | 45/76 | 35/74 | 42/74 | 16/96 | 65/96 | 5/16 / 12/16 | 0/16 / 1/16 |
| Mistral Medium 3.5 (Vibe harness) | 48/76 | 38/74 | 5/74 | 19/96 | 52/96 | 2/16 / 6/16 | not run (gate: 12/16 hex functions within 4) |

What the harness added, from each CLI's own record of every scored attempt (all batteries):

| Model (harness) | Scored attempts | CLI versions | Timeouts | Median call | Median input / output tokens | Denied tool attempts | Harness lookups | Guard resamples | Infra retries (not scored) |
|---|---|---|---|---|---|---|---|---|---|
| Meta Muse Spark 1.3 (Muse Code harness) | 366 | muse 1.4.15 ×341, muse 1.4.18 ×25 | 9 | 85 s | 19,691 / 9,971 | none possible (no tools sent) | — | 66 in 66 attempts (18%) | 7 |
| Meta Muse Wonder 1.0 (Muse Code harness) | 363 | muse 1.4.20 ×361, muse 1.4.18 ×2 | 0 | 21 s | 20,668 / 3,329 | none possible (no tools sent) | — | 59 in 59 attempts (16%) | 10 |
| Meta Muse Wonder Full 1.0 (Muse Code harness) | 360 | muse 1.4.18 ×344, muse 1.4.20 ×16 | 1 | 39 s | 20,670 / 2,776 | none possible (no tools sent) | — | 66 in 66 attempts (18%) | 13 |
| Meta Muse Ember 1.0 (Muse Code harness) | 479 | muse 1.4.20 ×474, muse 1.4.18 ×5 | 0 | 16 s | 20,670 / 7,149 | none possible (no tools sent) | — | 96 in 96 attempts (20%) | 6 |
| DeepSeek V4.1 Flash (Vibe harness) | 504 | vibe 3.1.2 ×504 | 64 | 18 s | 9,188 / 2,864 | 214 in 174 attempts | 70 | — | 0 |
| Mistral Large 4 (Vibe harness) | 539 | vibe 3.1.2 ×539 | 92 | 77 s | 6,029 / 7,433 | 154 in 120 attempts | 307 | — | 0 |
| GLM-5.3 (Vibe harness) | 626 | vibe 3.1.2 ×626 | 58 | 21 s | 6,972 / 3,770 | 189 in 149 attempts | 78 | — | 0 |
| GLM-5.3 Flash (Vibe harness) | 795 | vibe 3.1.2 ×795 | 55 | 23 s | 6,762 / 3,414 | 175 in 123 attempts | 77 | — | 0 |
| Mistral Medium 3.5 (Vibe harness) | 877 | vibe 3.1.2 ×877 | 34 | 78 s | 6,107 / 13,850 | 1 in 1 attempts | 0 | — | 0 |

Tools the Vibe models reached for (every attempt was denied; none ran):

| Model (harness) | Tool | Attempts naming it |
|---|---|---|
| DeepSeek V4.1 Flash (Vibe harness) | `file_system.bash` | 174 |
| DeepSeek V4.1 Flash (Vibe harness) | `file_system.write_file` | 7 |
| Mistral Large 4 (Vibe harness) | `file_system.bash` | 109 |
| Mistral Large 4 (Vibe harness) | `file_system.write_file` | 21 |
| Mistral Large 4 (Vibe harness) | `file_system.read_file` | 1 |
| GLM-5.3 (Vibe harness) | `file_system.bash` | 140 |
| GLM-5.3 (Vibe harness) | `file_system.write_file` | 13 |
| GLM-5.3 (Vibe harness) | `file_system.read_file` | 3 |
| GLM-5.3 (Vibe harness) | `file_system.edit` | 3 |
| GLM-5.3 Flash (Vibe harness) | `file_system.bash` | 103 |
| GLM-5.3 Flash (Vibe harness) | `file_system.write_file` | 33 |
| GLM-5.3 Flash (Vibe harness) | `skill` | 6 |
| GLM-5.3 Flash (Vibe harness) | `file_system.edit` | 1 |
| GLM-5.3 Flash (Vibe harness) | `file_system.read_file` | 1 |
| Mistral Medium 3.5 (Vibe harness) | `file_system.read_file` | 1 |

## Findings

- **Muse Spark 1.3 inside Muse Code: 222/224 first attempt (99%), every cell within four**, with 90/96 on the app
  battery, 15/16 hex functions and 14/16 hex programs on the first attempt. Read beside the tool-free tables, only
  Codex GPT-6 Astra (221) is in that range on functions, but **the comparison is not like for like** and should not
  be made as a ranking: Muse answers under a 60,000-character agent prompt, at `max` effort, with a hidden resample
  (below). What can be said is that the harness did not get in its way.
- **Muse Wonder Full 1.0 inside Muse Code (2026-11-13): 221/224 first attempt (99%), every cell within four**;
  95/96 on the app battery (96 within four), 14/16 hex functions and 15/16 hex programs on the first attempt, all
  16 of each within four. On functions it is level with Muse Spark 1.3 (222); on whole programs it is ahead (95
  against 90 apps, 15 against 14 hex programs). It is also far cheaper per call: a median 2,776 output tokens and
  39 s against Spark 1.3's 9,971 and 85 s, at the same `max` effort, with 1 timeout in 360 attempts against 9 in
  366. Its three first-attempt function misses were each fixed on the second attempt. The same caveats apply as for
  Spark: Muse's 64,000-character agent prompt, `max` effort and the hidden resample; not a tool-free row.
- **Wonder Full was resampled exactly as often as Spark 1.3: 66 of 360 attempts (18%)**, with the same shape:
  10 of 227 function attempts, 1 of 18 hex-function, 1 of 17 hex-program and **54 of 98 app attempts (55%)**. All
  66 resampled attempts passed. The guard looks like a property of Muse Code on long answers, not of the model.
- **Muse Code resamples behind the caller's back, and far more on whole programs.** When a streamed answer contains
  characters of another script, Muse fails that sample and draws another inside the same step. It happened in 66 of
  366 scored attempts (18%): 8 of 227 function attempts (4%), none of 17 hex-function attempts, 4 of 19 hex-program
  attempts, and **54 of 103 app attempts (52%)**. The model's answer here is always the sample Muse kept. 58 of
  the 66 resampled attempts passed, against 294 of the 300 that were not resampled, so the guard is not rescuing
  failures; but each resample is a draw no tool-free row gets, which is one more reason these rows stand apart.
- **The same model without the harness does better.** Mistral Large 4 measured tool-free through Mistral's API
  (2026-11-15/16, in the main tables): 177/224 functions first attempt (79%, 223 within four) against 156 inside
  Vibe; apps 67/96 (91 within four) against 65 (96); hex functions 8/16 (16) against 9/16 (14); hex programs 3/16
  (11) against 3/16 (8). The 21-cell gap on functions is about the size of Vibe's harness losses described below
  (82 turn-limit stops), so most of the difference is the harness, not the model. Apps are the exception: Vibe's
  extra turns recover every app cell within four, the API row 91.
- **Mistral Large 4 inside Vibe: 156/224 (70%), 219 within four**, and 65/96 on apps with every cell recovered.
  **Its largest single loss is the harness, not the task**: 92 of its failed attempts are timeouts, and 82 of
  those are Vibe stopping the turn at the 4-turn limit without a final answer, the turns having gone on tools it
  could not use. It reached for a tool in 120 of 539 attempts (`bash` 109 times, `write_file` 21), every time
  denied. One answer says so in the first line of what should have been an assembly program: "bash execution is
  denied in this environment, so I'll write the assembly carefully by hand (no local assembler available to test
  against)". The long battery shows it most (22 of 54). It also made 307 `search_tool_functions` lookups, the
  harness's own tool-catalogue query, which returns a count and reaches nothing outside.
- **Mistral Medium 3.5 inside Vibe: 91/224 (41%), 154 within four**; QBE 5/74. (Mistral's model card marks Medium 3.5
  deprecated since 2026-10-31, with Large 4 as the replacement; it was still Vibe's default model,
  `mistral-vibe-cli-latest`, when this ran on 2026-11-11/12, and the API still serves it.) It almost never reached for a tool
  (once), so its result is closer to what the model does unaided: 254 of its failed attempts are invalid QBE.
  19/96 on apps, 6/16 hex functions within four, so the hex-program gate was not met.
- **GLM-5.3 Flash inside Vibe (Mistral-hosted, `zai-glm-5-3-flash`; 2026-11-25): 122/224 (54%), 205 within four**;
  apps 16/96 (65 within four), hex functions 5/16 (12, the gate exactly), hex programs 0/16 (1). It behaves like
  Large 4, not Medium 3.5: it reached for a tool in 123 of 795 attempts (`bash` 103, `write_file` 33, `skill` 6),
  every time denied, and 50 of its 55 timeouts are Vibe stopping the turn at the 4-turn limit with no final
  answer. Hex programs show it most: 24 of 63 failed attempts are those stops, and 14 more are malformed hex.
  Its other failures are its own code (40 assembler rejections and 40 QBE compile errors on functions, 81 wrong
  outputs on apps). No tool-free row exists for this model, so the harness cost cannot be measured directly.
- **GLM-5.3 inside Vibe (Mistral-hosted, `glm-5-3`; 2026-11-25): 146/224 (65%), 219 within four**; apps 48/96
  (89 within four), hex functions 5/16 (15), hex programs 0/16 (3). The same model tool-free through Fireworks
  (2026-11-08, in the main tables) scored 172/224 (217 within four): 26 cells fewer on the first attempt inside
  Vibe, level within four. Nearly all of the gap is the structured path, 37/74 inside Vibe against 64/74
  tool-free (stream 65 against 68, QBE 44 against 40). It reached for a tool in 149 of 626 attempts (`bash`
  140), every time denied, and 57 of its 58 timeouts are the 4-turn-limit stop, 39 of them on hex programs,
  which is most of why it passed 3 of 16 there. The Fireworks row has no apps or hex runs to compare.
- **DeepSeek V4.1 Flash inside Vibe (Mistral-hosted, `deepseek-v4-1-flash-1017`; 2026-11-26): 157/224 (70%),
  every cell within four**; apps 81/96 (96 within four), hex functions 10/16 (16), hex programs 2/16 (6). The
  tool-free Fireworks row of the same model name (2026-11-08 to 11-11; Mistral's `-1017` build may not be the identical
  checkpoint) scored 190/224 on functions, 65/96 on apps, 16/16 hex functions and 4/16 hex programs (11 within
  four). So Vibe costs it 33 function cells on the first attempt (stream 67 against 73, structured 44 against 55,
  QBE 46 against 62) and most of its hex programs, **but it does better on apps inside Vibe (81 against 65)**, the
  one battery where a harness row beats its tool-free row here. It reached for `bash` in 174 of 504 attempts,
  every time denied, and all 64 of its timeouts are the 4-turn-limit stop, 44 of them on hex programs.
- **Whether the harness helps or hurts depends on the model's habits.** Large 4 loses turns to tool attempts a
  tool-free run would not offer; Medium 3.5 ignores the tools; Muse is sent none. A tool-free row for either
  Mistral model would need Mistral's API directly (pay-per-token, not run).

## Faults found and fixed during the studies

Both were adapter faults, found from the runs' own records, and the affected cells were moved to `superseded/` in
their run directories and re-run from scratch before anything was reported.

- **Vibe: the turn limit was retried as an infrastructure error**, which gave Mistral Large 4 extra draws; so was
  a completed `search_tool_functions` lookup. The turn limit is now a scored timeout and the lookup a recorded
  harness event. All 19 Large 4 cells with any infrastructure entry were superseded and re-run.
- **Muse: the discarded sample was graded.** The first adapter passed on Muse's streamed text as it arrived, so a
  guard resample produced the discarded partial answer followed by the new one (a duplicate label, scored as an
  assembler failure), and the second model task tripped the isolation check. The adapter now grades Muse's own
  final answer and checks it against the sample that completed. Three function cells were superseded and re-run.

- **Muse: the version probe let the launcher update itself.** Model calls ran with auto-update off, but the
  adapter's `muse --version` check did not, and on 2026-11-13 it updated Muse Code from 1.4.18 to 1.4.20 at the
  start of a resumed step. The adapter refused the unaudited version and the runs stopped; nothing was scored on it.
  The probe now carries the switch, 1.4.20 was audited (`eval/audits/muse-1.4.20-20261113`), and the eval now runs a
  pinned copy of each CLI (`eval/pins.json`), so an update is a deliberate step after an audit.

Two things changed under the Muse study and are recorded per attempt: Muse Code updated itself from 1.4.15 to
1.4.18 when the machine was rebooted on 2026-11-12, after 341 of the 366 scored attempts. 1.4.18 was re-audited
before any cell ran on it (`eval/audits/muse-1.4.18-20261112`): the same request shape, effort and output cap;
Muse's own instructions grew by about 3,400 characters. The last 6 app cells and all 16 hex programs ran on 1.4.18.
Auto-update is now switched off for every call. **1.4.20 changes one line of Muse's own prompt**: 1.4.18 told
every model "You are powered by Muse Spark ... identify yourself as 'Muse Code powered by Meta Muse Spark'"; 1.4.20
names the requested model. So Wonder Full's functions, hex functions and apps (344 attempts, on 1.4.18) ran under
the Muse Spark identity line, and its hex programs (16 attempts, on 1.4.20) under its own name. Nothing else in the
request differs.

## What was not done

- **Muse Ember 1.0** completed on 2026-11-16 and is in the tables above. Three of its attempts ended with Muse
  proposing one of its own built-in tools after the model step, each with no answer text and all on the IR path
  (`tool.muse.search` twice, `tool.muse.read_file` once). From 2026-11-16 (user decisions) any such proposal
  (`tool.muse.*`) is handled as agy's `manage_task` call is: the call is stopped there, before the tool runs, and the
  text written before it is scored, with no second try. Two were first logged as infrastructure errors and recorded
  that way from their kept streams (`eval/replay_voided.py`; the run's ADJUSTMENTS.md); the third was stopped by the
  adapter itself. Muse Wonder 1.0 completed on 2026-11-15.
- **The tier comparison** (paid `muse-spark-1.3` against the contributor run, same cells; functions and apps,
  complete 2026-11-16) is reported in [live-model-eval-effort.md](live-model-eval-effort.md), not as a row here:
  215 against 222 of 224 functions and 85 against 90 of 96 apps first attempt, neither significant, on different
  Muse Code versions. The client sends byte-identical requests in both tiers
  (`eval/audits/muse-1.4.18-tiers-20261113`). One paid attempt was stopped unscored when Muse proposed a
  `tool.muse.search` task with no tools sent; three recorded replays did not reproduce it
  (`eval/audits/muse-1.4.18-search-20261113`).

- GLM-5.3 and GLM-5.3 Flash, also served through Vibe, were not run (GLM-5.3 is measured tool-free on Fireworks).
- No tool-free row is planned for Medium 3.5 (deprecated). No tool-free Meta rows exist; Meta's API route
  was not investigated beyond noting that the Muse binary accepts an API key.
- The raw 1.4.15 Muse and 3.1.2 Vibe audit captures were lost with `/tmp` in the power loss of 2026-11-12; their
  findings are recorded in the adapters' docstrings (`bca/liveeval/vendor_muse.py`, `vendor_vibe.py`). Audits from
  then on are kept under `eval/audits/`.
