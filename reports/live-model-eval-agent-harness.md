# Live-model eval: agent-harness studies (Mistral Vibe, Meta Muse Code, IBM Bob Shell)

> **These rows are not comparable with any other table in this repository and are never ranked with them.** Every
> other row is tool-free: the model receives our system prompt, the task prompt, and nothing else. Two vendors'
> coding-agent CLIs cannot be configured that way, so their models are measured *inside the vendor's agent harness*
> and reported here, apart. Plans: Mistral Vibe on the user's Mistral Pro plan (a $300 monthly Vibe Code allowance, separate from the
> plan's API allowance, which these runs did not touch; $141 of it was used by 2026-11-12, this study included, and about $15 in December by 12-18, the Mistral 5 rows included); Meta Muse Code on a Meta AI account,
> running the `-contributor` models in Meta's contributor tier (sessions are shared with Meta): Muse Spark 1.3 on
> 2026-11-11/12 with no subscription, Muse Wonder Full 1.0 on 2026-11-13 after the user subscribed to Muse Code Power
> Usage (contributor-tier calls count against that subscription's 5-hour and weekly quota); IBM Bob Shell 2.1.0 on
> 2026-12-16 on a Bob Pro trial (50 Bobcoins; 13.05 used by this study, overage off). Method and fairness contract for everything else:
> [cross-vendor-methodology.md](cross-vendor-methodology.md).

## Why these are separate

The harness's contract for a CLI subject is: zero tools, our system prompt as the only system text, a private home
per call, and each call verified against the CLI's own record of the request. Two CLIs fail the first two points
and no setting fixes it; a third, IBM Bob Shell, fails only the second. Vibe and Muse were audited with a local recorder in front of the vendor's API
(`eval/audits/recorder.py`), which saved the request each CLI actually sent; Bob from its own per-call task record
(`$HOME/.bob/db/bob.db`: system, user and assistant turns), which the adapter checks on every call.

| | Mistral Vibe 3.1.2 | Meta Muse Code 1.4.15 / 1.4.18 / 1.4.20 | IBM Bob Shell 2.1.0 |
|---|---|---|---|
| Tool definitions in the request | **7, always** (bash, read_file, write_file, edit, run_typescript, search_tool_functions, skill); no setting removes them | **None** (`--preset empty`: the request has no `tools` field) | **None**: every tool group off and a custom mode with no groups; Bob's own task record shows `availableTools: []` on every call |
| Can a tool run? | No. `disabled_tools = ["*"]` denies every one and the headless `ask` agent cannot be approved; a denied attempt is counted, a tool that ran is an isolation failure | Nothing to run | Nothing to run (a model once wrote a fake `<tool_call>` as text in COBOL Agent's audit; text is scored as written) |
| System text | A ~6,800-character Vibe agent prompt with our system prompt embedded in it (`--system-prompt-file` replaces only an inner section) | Muse's own agent prompt, 60,598 characters on 1.4.15 and 63,961 on 1.4.18 (identity, tone, repository work, tool-use sections), with our system prompt appended as its tail; plus a 27,000-28,000-character developer message of workspace reminders | Bob's own ~6,760-character system prompt (grounding, tool-use and markdown rules, five bundled skills, the environment) with our system prompt as the mode's role inside it; checked against an audited hash on every call |
| Effort | Catalog default, `high` for both models | CLI default, `max` (the CLI's help says `high`; the recorded request says `max`) | No control |
| Turns | `--max-turns 4` (room to answer after a denied tool call) | One model step | `--max-turns 1` |
| Hidden resampling | None seen | **Yes**: a stream guard discards a sample containing characters of another script and samples again | None seen |
| Reported model | Not reported by the CLI (requested id recorded) | Reported, and checked on every call | **Not reported, and not pinnable**: every tier maps to one server-side router (`premium-ide`), so the row names the product, tier and date |

So these numbers answer "how does the model do inside its vendor's agent harness, with the tools switched off",
not the tool-free question. The task prompts, the scoring, the four attempts with repair feedback and the uniform
time limits (180 s, 400 s on the long battery, 900 s for apps) are the same as everywhere else.

## Results

From `eval/harness_tables.py`. Function batteries (224 cells):

| Model (harness) | Round 1 (48) | Round 2 (62) | Long (54) | Adversarial (60) | Pass@1 | Within 4 | Mean attempts |
|---|---|---|---|---|---|---|---|
| Meta Muse Wonder 1.0 (Muse Code harness) | 48 | 62 | 52 | 60 | **222/224 (99%)** | 224/224 (100%) | 1.01 |
| Meta Muse Spark 1.3 (Muse Code harness) | 48 | 62 | 52 | 60 | **222/224 (99%)** | 224/224 (100%) | 1.01 |
| Meta Muse Wonder Full 1.0 (Muse Code harness) | 48 | 61 | 54 | 58 | **221/224 (99%)** | 224/224 (100%) | 1.01 |
| Meta Muse Ember 1.0 (Muse Code harness) | 37 | 46 | 39 | 47 | **169/224 (75%)** | 223/224 (100%) | 1.34 |
| Mistral 5 Flash (Vibe harness) | 33 | 48 | 36 | 47 | **164/224 (73%)** | 206/224 (92%) | 1.53 |
| DeepSeek V4.1 Flash (Vibe harness) | 34 | 47 | 36 | 40 | **157/224 (70%)** | 224/224 (100%) | 1.39 |
| Mistral Large 4 (Vibe harness) | 40 | 52 | 22 | 42 | **156/224 (70%)** | 219/224 (98%) | 1.44 |
| GLM-5.3 (Vibe harness) | 31 | 45 | 33 | 37 | **146/224 (65%)** | 219/224 (98%) | 1.56 |
| Mistral 5 Nano (Vibe harness) | 27 | 37 | 30 | 34 | **128/224 (57%)** | 157/224 (70%) | 2.11 |
| GLM-5.3 Flash (Vibe harness) | 28 | 36 | 19 | 39 | **122/224 (54%)** | 205/224 (92%) | 1.82 |
| IBM Bob Shell 2.1.0 (premium tier) | 30 | 36 | 5 | 32 | **103/224 (46%)** | 202/224 (90%) | 2.03 |
| Mistral Medium 3.5 (Vibe harness) | 28 | 27 | 11 | 25 | **91/224 (41%)** | 154/224 (69%) | 2.38 |

By path, and the app and hex batteries:

| Model (harness) | Stream | Structured | IR (QBE) | Apps, first attempt (96) | Apps within 4 | Hex functions, first / within 4 (16) | Hex programs, first / within 4 (16) |
|---|---|---|---|---|---|---|---|
| Meta Muse Wonder 1.0 (Muse Code harness) | 76/76 | 74/74 | 72/74 | 95/96 | 96/96 | 15/16 / 16/16 | 10/16 / 16/16 |
| Meta Muse Spark 1.3 (Muse Code harness) | 76/76 | 73/74 | 73/74 | 90/96 | 96/96 | 15/16 / 16/16 | 14/16 / 16/16 |
| Meta Muse Wonder Full 1.0 (Muse Code harness) | 75/76 | 73/74 | 73/74 | 95/96 | 96/96 | 14/16 / 16/16 | 15/16 / 16/16 |
| Meta Muse Ember 1.0 (Muse Code harness) | 70/76 | 68/74 | 31/74 | 78/96 | 96/96 | 9/16 / 16/16 | 4/16 / 13/16 |
| Mistral 5 Flash (Vibe harness) | 71/76 | 66/74 | 27/74 | 78/96 | 96/96 | 15/16 / 16/16 | 4/16 / 12/16 |
| DeepSeek V4.1 Flash (Vibe harness) | 67/76 | 44/74 | 46/74 | 81/96 | 96/96 | 10/16 / 16/16 | 2/16 / 6/16 |
| Mistral Large 4 (Vibe harness) | 67/76 | 48/74 | 41/74 | 65/96 | 96/96 | 9/16 / 14/16 | 3/16 / 8/16 |
| GLM-5.3 (Vibe harness) | 65/76 | 37/74 | 44/74 | 48/96 | 89/96 | 5/16 / 15/16 | 0/16 / 3/16 |
| Mistral 5 Nano (Vibe harness) | 70/76 | 58/74 | 0/74 | 58/96 | 96/96 | 13/16 / 16/16 | 1/16 / 10/16 |
| GLM-5.3 Flash (Vibe harness) | 45/76 | 35/74 | 42/74 | 16/96 | 65/96 | 5/16 / 12/16 | 0/16 / 1/16 |
| IBM Bob Shell 2.1.0 (premium tier) | 48/76 | 30/74 | 25/74 | 37/96 | 77/96 | 0/16 / 5/16 | not run (gate: 12/16 hex functions within 4) |
| Mistral Medium 3.5 (Vibe harness) | 48/76 | 38/74 | 5/74 | 19/96 | 52/96 | 2/16 / 6/16 | not run (gate: 12/16 hex functions within 4) |

What the harness added, from each CLI's own record of every scored attempt (all batteries):

| Model (harness) | Scored attempts | CLI versions | Timeouts | Median call | Median input / output tokens | Denied tool attempts | Harness lookups | Guard resamples | Infra retries (not scored) |
|---|---|---|---|---|---|---|---|---|---|
| Meta Muse Wonder 1.0 (Muse Code harness) | 363 | muse 1.4.20 ×361, muse 1.4.18 ×2 | 0 | 21 s | 20,668 / 3,329 | none possible (no tools sent) | — | 59 in 59 attempts (16%) | 10 |
| Meta Muse Spark 1.3 (Muse Code harness) | 366 | muse 1.4.15 ×341, muse 1.4.18 ×25 | 9 | 85 s | 19,691 / 9,971 | none possible (no tools sent) | — | 66 in 66 attempts (18%) | 7 |
| Meta Muse Wonder Full 1.0 (Muse Code harness) | 360 | muse 1.4.18 ×344, muse 1.4.20 ×16 | 1 | 39 s | 20,670 / 2,776 | none possible (no tools sent) | — | 66 in 66 attempts (18%) | 13 |
| Meta Muse Ember 1.0 (Muse Code harness) | 479 | muse 1.4.20 ×474, muse 1.4.18 ×5 | 0 | 16 s | 20,670 / 7,149 | none possible (no tools sent) | — | 96 in 96 attempts (20%) | 6 |
| Mistral 5 Flash (Vibe harness) | 516 | vibe 3.1.2 ×516 | 103 | 56 s | 5,832 / 7,359 | 257 in 115 attempts | 278 | — | 0 |
| DeepSeek V4.1 Flash (Vibe harness) | 504 | vibe 3.1.2 ×504 | 64 | 18 s | 9,188 / 2,864 | 214 in 174 attempts | 70 | — | 0 |
| Mistral Large 4 (Vibe harness) | 539 | vibe 3.1.2 ×539 | 92 | 77 s | 6,029 / 7,433 | 154 in 120 attempts | 307 | — | 0 |
| GLM-5.3 (Vibe harness) | 626 | vibe 3.1.2 ×626 | 58 | 21 s | 6,972 / 3,770 | 189 in 149 attempts | 78 | — | 0 |
| Mistral 5 Nano (Vibe harness) | 694 | vibe 3.1.2 ×694 | 122 | 44 s | 5,921 / 14,824 | 272 in 148 attempts | 267 | — | 0 |
| GLM-5.3 Flash (Vibe harness) | 795 | vibe 3.1.2 ×795 | 55 | 23 s | 6,762 / 3,414 | 175 in 123 attempts | 77 | — | 0 |
| IBM Bob Shell 2.1.0 (premium tier) | 740 | bob 2.1.0 ×740 | 2 | 9 s | not reported (Bob gives a Bobcoin cost per call) | none possible (no tools sent) | — | — | 3 |
| Mistral Medium 3.5 (Vibe harness) | 877 | vibe 3.1.2 ×877 | 34 | 78 s | 6,107 / 13,850 | 1 in 1 attempts | 0 | — | 0 |

Tools the Vibe models reached for (every attempt was denied; none ran):

| Model (harness) | Tool | Attempts naming it |
|---|---|---|
| Mistral 5 Flash (Vibe harness) | `file_system.bash` | 115 |
| Mistral 5 Flash (Vibe harness) | `file_system.read_file` | 9 |
| Mistral 5 Flash (Vibe harness) | `file_system.write_file` | 7 |
| DeepSeek V4.1 Flash (Vibe harness) | `file_system.bash` | 174 |
| DeepSeek V4.1 Flash (Vibe harness) | `file_system.write_file` | 7 |
| Mistral Large 4 (Vibe harness) | `file_system.bash` | 109 |
| Mistral Large 4 (Vibe harness) | `file_system.write_file` | 21 |
| Mistral Large 4 (Vibe harness) | `file_system.read_file` | 1 |
| GLM-5.3 (Vibe harness) | `file_system.bash` | 140 |
| GLM-5.3 (Vibe harness) | `file_system.write_file` | 13 |
| GLM-5.3 (Vibe harness) | `file_system.read_file` | 3 |
| GLM-5.3 (Vibe harness) | `file_system.edit` | 3 |
| Mistral 5 Nano (Vibe harness) | `file_system.bash` | 148 |
| Mistral 5 Nano (Vibe harness) | `file_system.read_file` | 17 |
| Mistral 5 Nano (Vibe harness) | `file_system.write_file` | 7 |
| GLM-5.3 Flash (Vibe harness) | `file_system.bash` | 103 |
| GLM-5.3 Flash (Vibe harness) | `file_system.write_file` | 33 |
| GLM-5.3 Flash (Vibe harness) | `skill` | 6 |
| GLM-5.3 Flash (Vibe harness) | `file_system.edit` | 1 |
| GLM-5.3 Flash (Vibe harness) | `file_system.read_file` | 1 |
| Mistral Medium 3.5 (Vibe harness) | `file_system.read_file` | 1 |

## Findings

- **IBM Bob Shell 2.1.0 (premium tier, 2026-12-16): 103/224 first attempt (46%), 202 within four**, the lowest
  first-attempt function score of any harness row; 37/96 apps on the first attempt (77 within four), and 0/16 hex
  functions on the first attempt (5 within four), so the hex programs were not run (the gate is 12 within four).
  The model behind Bob is unknown and may change from day to day (a server-side router), so this is a measurement
  of the product on that date, not of a model. The adapter and its isolation audit are COBOL Agent's
  (COBOLAgent `c0977c7`), ported here.
- **Most of Bob's first-attempt misses on long tasks are format, not code: 29 of 54 long-battery first attempts.**
  Bob writes a planning preamble ("I'll analyze the specification carefully...") before the answer, although the
  task asks for the answer only; where the output must be exactly one JSON object or one code block, that fails
  the parse. On the long battery only 5 of 54 passed first time. Whether Bob's own instructions or the routed
  model cause the preamble cannot be told from here: Bob's wrapper cannot be removed, so there is no tool-free
  control for the same model.
- **Cost: 13.05 Bobcoins for 747 calls** (median 9 s a call; 2 timeouts), about $5.20 at the Pro plan's $0.40 a
  Bobcoin, at 2 Bobcoins per million context tokens (COBOL Agent's measurement; Bob reports no token split).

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
- **Medium 3.5 tool-free does far worse than inside Vibe, the reverse of Large 4, and the two rows differ in
  reasoning, not only in the harness.** Tool-free through Mistral's API (`mistral:mistral-medium-3-5`, functions
  only; 2026-11-25, finished 2026-12-01; in the main tables): **24/224 (11%) first attempt, 51/224 within four**,
  against **91/224 and 154/224 inside Vibe** (agent harness). On the same 224 cells, 70 passed first attempt only
  inside Vibe and 3 only tool-free (sign test p < 0.001); within four, 106 against 3. Every path drops: stream 14/76
  against 48/76, structured 9/74 against 38/74, QBE 1/74 against 5/74, long battery 0/54 against 11/54. **This is
  not a like-for-like harness measurement:** Vibe runs the model at its catalog thinking level `high` (a median
  ~26,000 characters of reasoning per attempt in the Vibe records), while the tool-free request sends no effort, as
  for every API row, and Mistral's API then returned no reasoning at all (0 reasoning tokens in all 783 attempts;
  median answer ~200-300 output tokens). So the gap measures thinking versus none at least as much as the harness.
  A tool-free run with reasoning switched on would separate the two; it has not been run.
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
- **Mistral 5 Flash inside Vibe (`mistral-5-flash`; 2026-12-17/18): 164/224 (73%), 206 within four**; apps 78/96
  (96 within four), hex functions 15/16 (16), hex programs 4/16 (12). Stream 71/76 and structured 66/74 are the best
  of any Vibe row; QBE 27/74 holds it back: 62 QBE compile failures (mostly `invalid instruction argument` and
  `invalid class specifier`) and 60 QBE timeouts. It reached for a tool in 115 of 516 attempts (`bash` 115), every
  time denied; 99 of its 103 timeouts are the 4-turn-limit stop (65 functions, 10 apps, 24 hex programs).
- **Mistral 5 Nano inside Vibe (`mistral-5-nano`; 2026-12-18): 128/224 (57%), 157 within four**; apps 58/96 (96
  within four), hex functions 13/16 (16), hex programs 1/16 (10). **QBE 0/74 on the first attempt (7 within four)**: 206 QBE compile
  failures (`invalid class specifier` 68, `invalid instruction` 32, and malformed labels and arguments) and 74
  timeouts. Stream (70/76) and structured (58/74) are close to Flash. It reached for a tool in 148 of 694 attempts
  (`bash` 148), every time denied; 103 of its 122 timeouts are the 4-turn-limit stop. 
- **Mistral 5 without the harness (tool-free through Mistral's API, model-default effort; 2026-12-18), same cells:**
  Flash 183/224 (214 within four) against 164 (206) inside Vibe; apps 93/96 against 78; hex functions 13/16 against
  15; hex programs 7/16 (16 within four) against 4/16 (12). On functions 31 cells passed first attempt only
  tool-free and 12 only inside Vibe (sign test p = 0.005); on apps 18 against 3 (p = 0.001). Every function path
  drops inside Vibe (stream 76 against 71, structured 69 against 66, QBE 38 against 27). **Nano is the exception on
  functions**: 120/224 (159 within four) tool-free against 128 (157) inside Vibe, 15 cells against 23 (p = 0.26, not
  significant); Vibe's lead is the structured path (58 against 48), while QBE is near zero either way (2/74 against 0).
  On apps Nano does much better tool-free, 81/96 against 58 (31 cells against 8, p < 0.001); hex functions 9/16
  against 13, hex programs 3/16 (15) against 1/16 (10). Within four the arms are close (Flash functions 214 against 206, p = 0.12; apps 96 and 96 for both models).
  **Caveat, as for Medium 3.5:** Vibe runs both at thinking level `high`; the API rows send no effort. Cost: $2.21
  (Flash) and $2.13 (Nano) booked at the listed price +10%; the run stopped once on Mistral's "Model is not
  available" (engine error 3800) at 210/224 Flash cells and was resumed a minute later; the failed calls were not scored.
- **Whether the harness helps or hurts depends on the model's habits.** Large 4 loses turns to tool attempts a
  tool-free run would not offer; Medium 3.5 ignores the tools; Muse is sent none. All four Mistral-family models
  now have tool-free rows through Mistral's API (pay-per-token; Large 4 2026-11-15/16, Medium 3.5 2026-11-25 to 12-01,
  Mistral 5 Flash and Nano 2026-12-18): Large 4 and Mistral 5 Flash do better without the harness, Medium 3.5 much
  worse, and Mistral 5 Nano level on functions but better without it on apps, each with the reasoning caveat above.

## Faults found and fixed during the studies

- **Bob: a long repair prompt could not be sent.** One app answer ran to Bob's own ~150 KB output cap (Bob ends it
  with "Maximum response length reached"); the repair prompt quoting it was 158 KB, over the 100 KB argv limit, and
  the adapter stopped the run (nothing scored). Such prompts now go on stdin. Bob drops the final newline of a
  prompt read from stdin; the exact check on the recorded user turn caught that (one call voided, unscored), and
  only that one missing trailing newline is now allowed on stdin calls, noted per call. The cell then passed on its
  second attempt. COBOL Agent made the same change.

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
- Medium 3.5's tool-free row (added 2026-12-01) covers the function batteries only; no hex or app batteries
  were run on the API route. No tool-free Meta rows exist; Meta's API route
  was not investigated beyond noting that the Muse binary accepts an API key.
- The raw 1.4.15 Muse and 3.1.2 Vibe audit captures were lost with `/tmp` in the power loss of 2026-11-12; their
  findings are recorded in the adapters' docstrings (`bca/liveeval/vendor_muse.py`, `vendor_vibe.py`). Audits from
  then on are kept under `eval/audits/`.
