# Backlog queue — "proceed with the next loop"

Worked by an event-driven loop (2026-11-14; it was a 10-, then 30-minute poll). `eval/watch.py` runs in the
background and exits on the first event (a run stops or starts, a new abort line, a guard trip, a stall, low memory,
or a 6-hour heartbeat), which wakes the session; a 3-hourly cron job is the backup and re-arms the watcher. Tools:
`eval/status.py` (one report of everything live or parked, with real wake times), `eval/stop.py` (stop by PID:
never `pkill -f`), `eval/pin.py` + `eval/pins.json` (pinned CLI binaries: Muse 1.4.20, agy 1.5.7, Claude Code
2.1.323; an update needs an audit, then a re-pin), `eval/regenerate.py` (all tables, analytics, dashboard; refuses
to run while an unfinished run is not in `model_names.IN_PROGRESS`). Each wake:

1. **Is a backlog item actively working?** A live `bca.liveeval run` process or chain script for an item below that
   is making calls. If yes, let it run (check it is healthy: no abort, isolation error or crash; handle one if
   found). A run only *waiting* on a vendor quota reset (Argon, a Kimi window) is **parked**, not active: it does
   not block the next item.
2. **If none is active**, take the first item under *Eligible* whose prerequisites hold, start it (smoke first for a
   new subject), and move it to *In progress*.
3. **When an item finishes**: review it (first-attempt failures, false rejects, harness faults). Any finding that
   needs work becomes a new item at the end of *Eligible* (or *Needs the user*) with its source named. Then mark it
   done.
4. **Stop** when *Eligible* and *In progress* are both empty: present *Needs the user* in one message.

Standing rules apply to every item: uniform time limits and output caps; no pay-per-token spend without a cost
estimate and the user's approval; Codex/ChatGPT plan only for models the user names; never commit or push unless
asked; never spoof a vendor client; local models yield to the CodeGraph agent (guard: pause at MemAvailable <= 4 GB or
swap >= 8 GB; user, 2026-11-14, replacing MemFree <= 1 GB).

**Power loss 2026-11-12 03:52** (machine hung; journal ends 03:51 with no panic/OOM/lockup line; NVRM
NV_ERR_NO_MEMORY allocation failures 22:56-03:34). Rebooted 07:49 into kernel 7.0.0-1019 (was 6.17.0-1032). No record
was corrupted; calls in flight had no attempt record and re-ran. All chains moved to `eval/runs/chain-lib.sh`:
finished steps are skipped, logs appended, and the hex gate read from the cell records (the old chains read it from
a log that a resumed run rewrites, which would have skipped Opus 4.7's hex programs).

**Reboots 2026-11-12 12:32, 12:53, 15:23** (system updates; kernel 7.0.0-1025). No record corrupted. Chains relaunched
15:34 with the same resume-safe scripts. Claude Code updated itself 2.1.322 -> 2.1.323: every attempt records its
cli_version; attempts from 15:34 on are 2.1.323 (Opus 4.7's last 2 hex-program cells, then Sonnet 4.6, Opus 4.6, 4.5).

## In progress








- **Claude output-cap re-run** (2026-11-12, approved by the user): Claude Code continued calls past `max_tokens`
  with an injected user turn; the Claude adapter now stops at the cap (scored as written) and fails closed on any
  other user turn. 46 cells with a continued attempt were superseded (`eval/supersede.py`; list in
  `eval/out/continued-cells.json`) and are re-run by `eval/runs/claude-cap-rerun-20261112.sh`: hex programs of Opus 4.8
  (1), Sonnet 5 (7), Mythos 5.1 (4), Opus 4.7 (5), then the older-Claude chain (Sonnet 4.6 functions 18, apps 11, ...).
  When done: regenerate and restate the four committed hex-program rows (Opus 4.8, Sonnet 5, Mythos 5.1, Opus 4.7)
  and Opus 4.7's row in the cross-vendor and hex reports. Other harnesses audited the same day: no continuation.
- **Copilot `kimi-k3`**: **parked until the credits reset on 2026-12-01.** Functions 214/224 first attempt (224
  within four; Kimi Code's K3: 204, p = 0.076); hex functions 12/16 (16 within four); hex programs 9 of 16 cells done
  (3 first attempt, 9 within four) when November's credits ran out at 21:30 on 11-12 (Copilot then fails every call:
  void attempts, nothing scored); apps not started. In December: `eval/runs/copilot-kimi-k3-rest-20261112.sh` resumes
  hex programs (7 cells), then apps; `gpt-5.3-codex` after that, once the user enables its policy.
- **Six older Claude models** (Claude Ultra plan): `eval/runs/claude-older-resume-20261112.sh` (was
  `claude-older-20261111.sh`), one model after another; Opus 4.7 hex programs, then Sonnet 4.6, Opus 4.6, Opus 4.5.
  **2026-11-13 03:5x: STOPPED by the user mid-apps (plan usage); see Needs the user.** Earlier: finish Sonnet 4.6, then pause; Opus 4.6 and Opus 4.5 are backlogged** (see Needs the user).
  The multi-model chain was stopped; `eval/runs/claude-sonnet-4-6-finish-20261113.sh` finishes Sonnet 4.6 alone
  (apps, then hex programs; waits 20 min and resumes after a Cloudflare 403 abort).
- **Kimi K3.1 Pro Highspeed, then K2.7 Code Highspeed** (Allegretto): queue `eval/runs/kimi-highspeed-20261111.sh`,
  resumer `eval/runs/kimi-highspeed-resume-20261111.sh`. **Parked on the 7-day cap since 11-12 01:53**: K3.1 Pro
  Highspeed functions and hex functions done, apps partway; K2.7 Code Highspeed not started. The resumer probes every
  15 minutes and restarts the queue when the week's window resets.
- **Gemini 4 Argon High functions** (Google AI Pro): own 8-hourly loop, restarted 11-12 after the user signed in
  again. agy updated itself to 1.5.7 at that sign-in: re-audited (eval/audits/agy-1.5.7-20261112, same request as
  1.5.3), Default agent mode pinned, and the sign-in token file (keyring unusable after the reboot) is now copied
  into each private home. Cells from here on are on agy 1.5.7 (recorded per attempt). Parked on quota until ~11-14.

## Eligible (in order)

1. **Regenerate the reports when a parked or running battery completes** (Sonnet 4.6, Opus 4.6, Opus 4.5; Kimi K3.1
   Pro Highspeed apps and hex programs; Kimi K2.7 Code Highspeed; Argon): remove the run from
   `eval/model_names.IN_PROGRESS`, review its first-attempt failures, then `eval/xv_tables.py`, `app_tables.py`,
   `hex_tables.py` > `eval/out/`, `eval/update_report_tables.py` for the cross-vendor, apps, hex reports and README,
   `eval/code_quality.py`, `eval/update_analytics_report.py`, `eval/dashboard.py`; add each model's notes by hand.
4. **(Grok half DONE 2026-11-13 10:08, grok 1.0.41: first attempt s1 -> s2 on the same 54 cells, Grok 4.7 build-fast 46 -> 52 (1/7 disagree, p 0.07), Grok 4.7 48 -> 44 (8/4, p 0.39), Grok 4.6 50 -> 47 (5/2, p 0.45); within four 54, 52, 54. Reported 2026-11-14 in live-model-eval-effort.md (both samples ran on grok 1.0.41, same effort). Claude half HELD, user stopped Claude-plan runs) Second long-battery sample, non-Codex members of the top seven**: Opus 5.5, Fable 5.1 (Claude plan); Grok 4.7
   build-fast, Grok 4.7, Grok 4.6 (SuperGrok). Whole battery, 54 cells each, ~270 calls.
5. **(RUNNING 2026-11-25 11:10, user go-ahead: eval/runs/claude-plan-items-20261125.sh; baseline arm, 3 samples, user 11-25 "Yes add it": eval/runs/claude-declared-baseline-20261125.sh, starts after the chain) `declared` hex variants, two more samples for Opus 5.5** (~65 calls, Claude plan).
6. **(RUNNING 2026-11-25 11:10, user go-ahead: eval/runs/claude-plan-items-20261125.sh) `assisted` on Opus 4.8 and Sonnet 5**, rounds 1 + 2 (~280 calls, Claude plan).
7. **(DONE 2026-11-13 19:4x)** Kolibri-1 hex functions: 0/16 first and 0/16 within four (64 attempts: encoding 27, wrong result 20, token budget exhausted 11, hang 3, crash 2, oob 1; median 988 s and 23,196 tokens per call); gate not met, no hex programs. Served on vLLM's default MoE config (tuned one lost; speed only).
8. **(DONE 2026-11-22: see Done. Was in progress since 2026-11-13 23:0x; paused 11-14 00:25 by the old MemFree guard, restarted 00:4x with the new rule; from 11-14 ~02:1x 4 calls at once (BCA_VLLM_SLOTS) + n-gram speculative decoding (measured: per call 7.8 -> ~10.3 tok/s on task prompts, 4 at once ~41 tok/s total): `eval/runs/apriel-20261113.sh`, server eval/apriel/serve.sh, guard eval/apriel/mem-guard.sh; smoke 5/5, 4 first; ~7.8 tok/s, functions ~1.5 days) Apriel-1.6-15B-Thinker** local baseline: adapter holds back everything before `[BEGIN FINAL RESPONSE]` (vendor_vllm FINAL_MARKERS, tests added, uncommitted); weights pinned 5810d5f1.

- **(GLM-5.3 DONE 23:42 and written up: 146/224 (219), apps 48/96 (89), hex fn 5/16 (15), hex programs 0/16 (3); DeepSeek V4.1 Flash DONE 11-26 01:20 and written up: 157/224 (224), apps 81/96 (96), hex fn 10/16 (16), hex programs 2/16 (6)), queued 2026-11-25 15:05, user "Yes": GLM-5.3 and DeepSeek V4.1 Flash in Vibe after GLM-5.3 Flash, eval/runs/vibe-more-20261125.sh; DeepSeek added to vendor_vibe.MODELS from the refreshed catalog; GLM-5.3 Flash costs ~$0.002 a call on the Vibe meter.)**
- **(DONE 2026-11-25 20:13 and written up in live-model-eval-agent-harness.md: 122/224 (205), apps 16/96 (65), hex fn 5/16 (12), hex programs 0/16 (1); started 14:45, moved up by the user: eval/runs/vibe-glm-5-3-flash-20261125.sh, Vibe 3.1.2 reinstalled + auto-update off, smoke 6/6) Was queued for 2026-12-01 (user 11-25: "queue GLM-5.3 Flash for when usage resets"):** GLM-5.3 Flash through the Vibe
  harness (`vibe:zai-glm-5-3-flash`, Mistral-hosted; listed in the 11-11 Vibe catalog), on the Vibe allowance after the
  12-01 reset. An agent-harness study row (live-model-eval-agent-harness.md), never a main-table row. Re-read the Vibe
  catalog first (stale since 11-12; see below), and smoke it before the full set.
- **Running 2026-11-25 (user go-ahead):** Gemini 4 Carbon High (`eval/runs/agy-carbon-high-20261125.sh`, smoke 6/6) -- **PARKED by the user 2026-11-26 02:5x** ("Let's park antigravity for now") at 107/224 function cells (57 first, 102 within four), quota-paced; stopped via stop.py; resume only when the user asks (re-run `eval/runs/agy-carbon-high-resume-20261125.sh` after editing its start time; it stays in IN_PROGRESS);
  Mistral Medium 3.5 tool-free round 1 on the last of November's API allowance (`eval/runs/mistral-medium-3-5-20261125.sh`,
  cap $2.90 booked). Done 13:14: rounds 1 + 2 complete (110 cells), first 17/110, within four 37/110; $2.31 booked =
  $1.54 real (user's portal 26.95 -> 28.49), real = 0.67 x booked. 14:01: long battery partial on the last credit
  (user 13:4x), 19/54 cells, 0 first / 0 within four, $1.60 booked = $1.30 real (portal 29.79/30). Left for after 12-01 if
  the user wants a full row: 35 long + 60 adversarial cells (~$2-3 real at 0.8 x booked). **FINISHED 12-01 14:59 on
  December's allowance and written up 12-01 (see Done).**
- **Muse catalog refreshed 2026-11-25** (eval/audits/muse-1.4.20-catalog-20261125): no new text models; two new hidden
  3D-generation models (assetgen-nano-1.0, assetgen-pro-1.0, 2026-11-03), out of scope. Spark 1.2 (older) never run.

## Needs the user (the loop does not start these)

- **GitHub/Forgejo sanitised and pushed 2026-11-19 (user ran both pushes): main = 0c684a994 on both.** Still open: tell Aurora SRE to reset its clone and not push fe67557d8; GitHub Support request to purge fe67557d8 and 76e7d81f3 (retrievable by SHA until GC). Normal pushall is safe again (the github remote is still PUBLIC: check new material first).
- **Next local models for the Aurora DGX Spark cluster (user, 2026-11-16), AFTER Qwen3.8-Flash-Next finishes:** Xiaomi MiMo V2.6 Flash, Meta Muse Glimmer 30B (an open-weight Meta model served locally; tool-free, unlike the Muse Code harness rows). Same route as Flash-Next: ask Aurora SRE for serving details (endpoint route, model id, stack, quant, thinking/sampling, concurrency, key scope), audit one request, smoke 5, full set. Do not start before Flash-Next is complete. **11-22 04:5x, Aurora SRE (information, not approval):** Flash-Next unloaded, its route deleted. Next is XiaomiMiMo/MiMo-V2.6-Flash-MOPD @ 5220c3f5 (official FP8, 309B MoE / 15B active; the user chose MOPD over Flash-RL), NOT serving yet: send nothing until Aurora SRE says it is up. Provisional: vLLM 0.31.0 + Ray, TP=2, max-model-len 131072, max-num-seqs 16, MTP off for the baseline, mimo reasoning parser, route `MiMo-V2.6-Flash-MOPD` on the same LiteLLM proxy and the existing key (expires 2026-12-16). Model card sampling temp 1.0 / top_p 0.95. Still to come with "up": thinking control, chunk model names, tok/s, final context. Then: MODELS entry, audit one request, smoke 5, and the user's go-ahead before the full set. **11-22 15:2x, Aurora SRE: UP.** Route `MiMo-V2.6-Flash-MOPD` (alias `gym-eval`), same proxy and key (env/key files in ~/.config/bca, never in the repo). Final serving config: vLLM 0.31.0, TP=2, official FP8, MTP with 1 draft token, max context 131,072, KV pool ~275k tokens (2 near-full prompts at once is the ceiling; key limit 2 parallel), thinking ON by default (`chat_template_kwargs.enable_thinking`), reasoning in `reasoning_content`, checkpoint sampling temp 1.0 / top_p 0.95, ~40 tok/s single stream (~59 at 2), cold start ~13 min. Acceptance check done 15:26 (eval/audits/mimo_acceptance.py; capture eval/audits/mimo-v2.6-flash-mopd-20261122/): both calls HTTP 200, every chunk named `MiMo-V2.6-Flash-MOPD`, reasoning separate, clean [DONE]; reported to Aurora SRE. Note for Flash-Next: the server runs under nohup (not systemd); connection errors (not HTTP errors) mean it is down: tell the user. **11-25 17:0x, user:** Aurora cluster down for maintenance for a few hours; two quants of Meta Muse Glimmer 30B are prepared. When the user brings them up, benchmark both (the user's go-ahead): serving details from Aurora SRE, audit one request each, smoke 5, then the full set with the same chain and gate as MiMo. Send nothing to the cluster until it is back. **11-26, Aurora SRE (information):** BF16 live 11:52Z (route gym-eval; per-quant name Muse-Glimmer-30B-BF16 served by vLLM since 12:15Z, its LiteLLM route + key grant waiting on the Director). Same vLLM image as MiMo (commit 88641915). Acceptance check passed 04:07 PST on gym-eval (eval/audits/muse-glimmer-30b-bf16-20261126/). Script ready, NOT launched: eval/runs/glimmer-30b-bf16-20261126.sh (env ~/.config/bca/glimmer-30b.env); start when Aurora says the named route is live. Tell Aurora when BF16 is done (before the FP8 swap). **BF16 DONE 2026-11-28 16:13 PST and written up** (functions 93/224 first, 142 within four; QBE 0/74; hex functions 2/16, 6 within four, gate not met; apps 26/96, 62 within four; one DNS stop 11-27 04:46 from a WAN outage at the cluster's site, resumed 07:03, no cells lost; api host now pinned in this machine's /etc/hosts, user 11-28). **FP8: RUNNING from 2026-11-28 16:20** (Aurora swapped the weights only, 00:14-00:18Z; acceptance check passed on the named route Muse-Glimmer-30B-FP8: eval/audits/muse-glimmer-30b-fp8-20261128/; BF16 name 404): eval/runs/glimmer-30b-fp8-20261128.sh, smoke 5/5. **FP8 DONE 2026-11-30 05:00 PST and written up** (functions 90/224 first, 144 within four; hex functions 2/16, 6 within four, gate not met; apps 22/96, 58 within four; no difference from BF16 significant, Fisher p 0.62-0.92; no infra errors); Aurora told. Glimmer complete.

- **MAI-Code `misleading_hint` + `terse` via Foundry** (with a Foundry baseline): MAI-Code via Foundry: approved by the user 11-16 (~$3-5 incl. a Foundry baseline, cap $8), but the deployment was refused: the subscription lacks the feature MAI-Code-1.1-Flash GlobalStandard requires (SpecialFeatureOrQuotaIdRequired). The user applied for access 11-16 09:1x. Checked 11-17 09:01: still no access. Next check: once a day (daytime heartbeat), not every heartbeat (user: Microsoft needs time), by running `eval/runs/mai-code-foundry-adv-variants-20261116.sh` (exit 4 = no access yet; a refused create costs nothing); when it creates the deployment it runs baseline + both variants, cap $8 booked; the other listed SKU (DeveloperTier) is priced for fine-tuned models only and the adapter accepts GlobalStandard only.

- **(MOVED to Eligible 11-19: user go-ahead to finish after 15:00 PST.) Sonnet 4.6 remainder, STOPPED by the user 2026-11-13 03:5x** ("It's using too much usage. I'm about to run out"):
  apps 80/96 (16 cells left; in-flight attempts were killed unrecorded, so they re-run from their last recorded
  attempt), hex programs (16, gate met) not started. Functions are complete (224/224). Resume only when the user
  says so: `eval/runs/claude-sonnet-4-6-finish-20261113.sh`. No Claude-plan run starts without the user's go-ahead.

- **(RUNNING 2026-11-25 11:10, user go-ahead: eval/runs/claude-plan-items-20261125.sh; Opus 4.6 DONE 17:14 and written up: functions 193/224 (224), hex functions 13/16 (15), apps 80/96 (96), hex programs 9/16 (12); Haiku 4.5 apps DONE 19:22 (15/96, 59 within four; written up); assisted Opus 4.8 101/110 and Sonnet 5 94/110 DONE and written up; declared x3 DONE 19:44 (47/48) and baseline arm 20:03 (42/48), 0 blocks in 104 attempts; written up in live-model-eval-declared.md; claude-plan items COMPLETE) Opus 4.6 (Opus 4.5 done 11-19)** (`claude-opus-4-6`, `claude-opus-4-5-20251101`), full set each (~400-440 Claude-plan
  calls per model, about 12-15 h each): paused by the user on 2026-11-13, after Sonnet 4.6. Do not start until the
  user asks. When approved, run them with a Sonnet-style finisher (one model, 403-aware), not the old six-model chain.

- **Copilot, December**: `gpt-5.3-codex` (test call 2026-11-16, user-approved: the request reached the model, so no policy step is needed; it was refused 402 "You have exceeded your monthly quota", November's premium credits being spent, so nothing was charged. Before running on 12-01: its /responses request carries a `text` key the adapter has not audited (it failed closed: `unexpected request keys ['text']`); capture one request, check `text` is only output formatting/verbosity at Copilot's default, then allow it; eval/runs/smoke-copilot-gpt-5.3-codex-20261116) and the
  rest of `kimi-k3`'s app battery need the credits that reset on 2026-12-01; November's are being spent on kimi-k3.
- **CREDITS SPENT 12-01 16:29 (apps 36/96: 23 first, 33 within four; hex functions 16/16, 15 first; ~1,070 credits in all, plan 0.1% left). RESUME IN JANUARY: re-run the rest script (apps resume, then hex programs, gate met). Was RUNNING 12-01 15:54 (user 15:3x "Run until credits end"): gpt-5.3-codex rest** (eval/runs/copilot-gpt-5.3-codex-rest-20261201.sh,
  no floor: hex functions, apps, hex programs if gated, until Copilot refuses; leftovers resume in January). Functions
  DONE 15:33: 205/224 first, 224 within four, ~653 credits (median 1.7 a call); the 30% floor stopped the first chain at 27%.
- **(functions done; see above) gpt-5.3-codex full set** (user 12-01 "Codex only": Kimi K3's 7 hex programs (~500 credits
  at November's ~24 a call) and apps (~2,000-4,000) wait for January). eval/runs/copilot-gpt-5.3-codex-20261201.sh;
  text key {"verbosity": "low"} only (eval/audits/copilot-gpt-5.3-codex-20261201); smoke 5/5, ~0.46 credits a call;
  estimate ~200-800 credits; 30% gate; started at 70% remaining.
- **DONE 12-01 14:59, written up 12-01 (see Done): Mistral Medium 3.5 finish** (eval/runs/mistral-medium-3-5-finish-20261201.sh; cap 8.40 booked,
  raised to 8.60 at 14:58 for the last 3 adversarial cells; ~$2.7 real this month).
- **DONE 12-01 14:15, written up 12-01 (see Done): MAI Code 2 Flash, then MAI Code 2** (eval/runs/copilot-mai-code-2-20261201.sh; ids
  mai-code-2-flash / mai-code-2 confirmed by listModels; both at 50% off until 2027-05-18, which the credits show; the
  Responses `text` key is {"verbosity": "low"}, now allowed with that key only; smokes 5/5 each; credit gate 30%).
  Estimate: Flash ~10-220 credits for the full set, MAI Code 2 ~100-2,200 (MAI-Code 1.1 Flash's token volume at the
  top end), so MAI Code 2 may stop at the 30% gate and Kimi K3 / gpt-5.3-codex likely wait for January.
- **Copilot, December: MAI Code 2 and MAI Code 2 Flash** (user 2026-11-28: on Copilot since 11-17, not yet evaluated;
  queued for 12-01). Before running: confirm the exact Copilot model ids and versions with the SDK's listModels (the
  ids are not known yet), audit the request keys as for every new Copilot route, and smoke-test each. Then the full set
  per model, like the other Copilot rows: functions (224), hex functions (16), apps (96), hex programs (16) if hex
  functions reach >= 12/16 within four. They draw on the same December premium credits as gpt-5.3-codex and kimi-k3.
  ORDER (user 2026-11-28): the MAI Code 2 pair FIRST, since only Copilot serves them; Kimi K3 and gpt-5.3-codex come
  after, as their models have native ecosystems of their own. Still estimate credits per model before starting.
- **Qwen3.8-27B on the user's DGX cluster** (BACKLOGGED 2026-11-21: the user has other models to prioritise first; do not raise until asked): needs the endpoint, serving stack, model id, quantisation, sampling.
- **Pay-per-token** (backlogged by the user 2026-11-16; do not raise unless asked): MAI-Thinking-1 + DeepSeek-V4-Pro apps/hex (Foundry, ~$40-65); GLM-5.3 + Qwen 3.8 Max
  apps/hex (Fireworks, ~$120-190); further Foundry models; Mistral Studio API.
- **Housekeeping**: Docker images (Forgejo GC dropped by the user 11-16: a private backup repo).

## Done (this loop)

- Mistral Medium 3.5 tool-free (`mistral:mistral-medium-3-5`, Mistral API, functions only) complete 2026-12-01 14:59: rounds 1 + 2 on 11-25 (November allowance), long and adversarial partial on the November cap and finished in place on 12-01 (eval/runs/mistral-medium-3-5-finish-20261201.sh; cap 8.40 -> 8.60 booked at 14:58 for the last 3 adversarial cells). Round 1 11/48 first (21 within four, 3.02 attempts), round 2 6/62 (16, 3.47), long 0/54 (0, 4.00), adversarial 7/60 (14, 3.45); functions 24/224 first (11%), 51/224 within four, 3.50 attempts; stream 14/76, structured 9/74, QBE 1/74. 732 failed attempts, all its own code (spot-checked: schema misuse, unencodable immediates, QBE compile errors). No reasoning tokens in any of 783 attempts at the API default, whereas Vibe ran it at thinking `high` (91/224; paired 70 vs 3 cells, p < 0.001): written up as reasoning-and-harness, not harness alone. Cost: ledger $7.95 booked / 785 calls; real ~$5.5 ($2.84 November by the portal, ~$2.7 December at 0.67). Removed from IN_PROGRESS, regenerated --quality, written up (README, cross-vendor, agent-harness, methodology plan table + API note, analytics intro, TODO).
- Microsoft MAI Code 2 Flash and MAI Code 2 via Copilot complete 2026-12-01 14:15 (Copilot CLI 1.0.107 / SDK 1.0.29, Copilot Pro AI credits, Copilot's default effort medium, 2 at once; both 50% off on Copilot until 2027-05-18; request audited: `text` = {"verbosity": "low"} only, now allowed by COPILOT_TEXT_KEYS, eval/audits/copilot-mai-code-2-20261201/): Flash functions 92/224 first (200 within four; MAI-Code 1.1 Flash 107/151, p 0.18 / <0.001), hex fn 3/16 (15), apps 26/96 (72), hex programs 0/16 (0; all genuine); MAI Code 2 190/224 (224), 10/16 (16), 68/96 (96), 2/16 (8). Credits from the per-call ai_credits: Flash ~78, MAI Code 2 ~356 (plan 99.9% -> 71.0%). 17 transient transport failures voided and re-run. Removed from IN_PROGRESS (smoke dirs stay), display names added, regenerated --quality, written up (README, cross-vendor, apps, hex, analytics intro; verbosity audit in the methodology).
- Xiaomi MiMo-V2.6-Flash-MOPD (user's DGX Spark cluster), finished 2026-11-25 12:10 (chain eval/runs/mimo-flash-mopd-20261122.sh): functions 103/224 first (187 within four), hex functions 6/16 (16), apps 49/96 (96), hex programs 1/16 (9); the best local model on every battery. Hex functions ran at 4, not 8 (runner caps --jobs at 4; records say 8, the prose says 4). Reported 11-25 (cross-vendor, apps, hex, README, analytics); Aurora SRE told.
- Codex GPT-6 Luna apps complete 2026-11-23 01:51 (user-named 11-23 to use the week's remaining ChatGPT Pro plan; codex 0.171.0, effort medium = pinned catalog default, 3 at once, eval/runs/codex-gpt-6-luna-apps-20261123.sh): 20/96 first, 79/96 within four, 2.57 attempts; 53 of 76 first-attempt failures are assembler rejections. Regenerated; README apps table resynced from the apps report (it had been missing 11 rows incl. GPT-6.2, Neon, Hydrogen, Flash High and the local models) and its prose updated; apps report bullet written.
- GPT-6.2 effort ladder complete 2026-11-23 03:23 (user-named 11-23, battery chosen by the user; eval/runs/codex-gpt-6.2-effort-study-20261123.sh, codex 0.171.0, 3 at once, ~2.4 h): first attempt low -> medium / high. Hex programs: Sol 13 -> 16 / 16, Astra 11 -> 15 / 16. Apps: Sol 91 -> 93 / 91, Astra 91 -> 94 / 96. All 96/96 and 16/16 within four. No single pair p < 0.05; Astra high pooled 10/0 (p = 0.002). 9 Astra-high hex calls stalled 500-620 s server-side. Pairs added to eval/effort_tables.py (+ Apps / Hex programs columns), written up in live-model-eval-effort.md; effort-study dirs out of IN_PROGRESS (excluded from other tables by name).
- Codex GPT-6.2 Sol and Astra complete 2026-11-22 16:52 (Codex 0.171.0 audited + pinned, effort low = catalog default, ChatGPT Pro, ~30 min each): Sol functions 220/224 first (224), hex fn 16/16, apps 91/96 (96), hex programs 13/16 (16); Astra 222/224 (224), 15/16 (16), 91/96 (96), 11/16 (16). Median reasoning tokens 0. Removed from IN_PROGRESS (smoke dirs stay), regenerated, written up (README, cross-vendor incl. the GPT-6.2 instructions/prefix finding, apps, hex, analytics).
- Apriel-1.6-15B-Thinker complete 2026-11-22 05:10 (BF16 @ 5810d5f1, vLLM 0.29.0, token budget, 4 at once + n-gram spec decoding): functions 44/224 first, 101 within four (QBE 0/74); hex functions 0/16 (gate not met, no hex programs); apps 0/96, 4 within four (339 of 378 failed attempts are assembler format-rule rejections; final-response marker never leaked). The run script stopped bca-vllm-apriel. Weights moved 11-22 (user) to the models share: ServiceNow/Apriel/safetensors/ServiceNow-AI--Apriel-1.6-15b-Thinker-5810d5f17230/ (18 files sha256-verified), removed from the bca-hf-models volume; to re-serve, copy them back into an HF cache snapshot first (serve.sh runs offline). Removed from IN_PROGRESS, display names added (Apriel, plus hex-table keys for Kolibri and Flash-Next), regenerated --quality, written up (README, cross-vendor local, apps, hex, analytics).
- Qwen3.8-Flash-Next complete 2026-11-22 01:05 (user's two-Spark cluster, NVFP4, MTP x2, token budget): functions 93/224 first, 170 within four (best local; 142 of 328 failed attempts are budget stops, 134 QBE compile failures); hex functions 4/16 (12); apps 41/96 (77); hex programs 0/16 (1; 53 of 64 attempts budget stops). Removed from IN_PROGRESS, regenerated --quality, written up (README, cross-vendor local section, apps, hex, analytics; cites eval/qwen3.8-flash-next/). Next on the cluster (MiMo V2.6 Flash, Muse Glimmer 30B): asked the user 11-22 before contacting Aurora SRE.
- Gemini 4 Neon High complete 2026-11-22 00:43 (agy 1.5.7, Google AI Pro; two quota 429 stops, resumed unchanged): functions 220/224 first, 224 within four (4 adversarial misses: 3 timeouts, 1 wrong answer); hex functions 16/16, apps 96/96, hex programs 16/16, all first attempt; no safety-filter blocks. Removed from IN_PROGRESS (smoke dir stays), regenerated, written up in README, cross-vendor, apps, hex, analytics.

- Codex plan items, 2026-11-21 12:56-13:22 (user-named; codex 0.167.0, pinned effort): second long sample GPT-6 Astra 54 -> 54 of 54 first attempt (no disagreement), GPT-6 Sol 48 -> 44 (9/5, p 0.42), both 54/54 within four; Astra `declared_annotated` hex programs 14/16 first, 16/16 within four, never blocked (baseline and `declared` 15/16). Reported in live-model-eval-effort.md and live-model-eval-declared.md; not main-table rows.

- Claude Opus 4.5 full set, 2026-11-19 18:40-22:52 (Claude Code 2.1.323, user go-ahead): functions 218/224 first (223), hex functions 11/16 (16), apps 91/96 (96), hex programs 2/16 (12). No refusals, no infra errors; failures are its own code (output cap only 3 hex-program attempts). In the main tables, CVP caveat. Opus 4.6 still held.

- Claude Sonnet 4.6 full set, 2026-11-19 17:49 (Claude Code 2.1.323): functions 196/224 first (213), hex functions 10/16 (12, gate held), apps 58/96 (72), hex programs 0/16 (1). Whole-program failures are almost all output-cap cut-offs with no answer (apps 110 of 113 failed attempts, hex programs 63 of 64), scored under the cut-off rule. In the main tables, CVP caveat. Opus 4.6/4.5 still held.

- Mistral Large 4 tool-free (Mistral API) full set, 2026-11-16 13:15: functions 177/224 first (223), hex functions 8/16 (16), apps 67/96 (91), hex programs 3/16 (11). Spend $42.70 booked = ~$27.0 real of the $30 November allowance (portal 12:07 $25.16; rate 0.561). In the main tables; compared with its Vibe row in the agent-harness report. No further Mistral API spend this month.

- Grok 4.7 `misleading_hint` + `terse`, 2026-11-16 ~10:50: misleading_hint 58/60 first (baseline 56; -2/+4, p 0.69), terse 24/60 (-33/+1, p < 0.001; 46 within four): 84 of 132 terse attempts hit the 180 s limit, the model spending ~2x the tokens hunting for the shortest code. Written up in live-model-eval-adversarial.md.

- Muse Ember 1.0 full set, 2026-11-16 10:08: functions 169/224 first (223 within four), hex functions 9/16 (16), apps 78/96 (96), hex programs 4/16 (13). Three tool-proposal attempts scored under the `tool.muse.*` rule (all IR, no text). Muse round 2 complete (Wonder Full, Wonder, Ember); agent-harness report.

- Muse tier comparison, 2026-11-16 02:49: paid Spark 1.3 functions 215/224 first (224) vs contributor 222 (9/2, p 0.065; isqrt.ir.aarch64's 11-13 search proposal scored under the 11-16 rule); apps 85/96 (94) vs 90 (96) (7/2, p 0.18). Not significant; confounded with Muse Code 1.4.15 vs 1.4.18/1.4.20. Pair in eval/effort_tables.py; prose in the effort and agent-harness reports.

- Gemini 3.8 Flash High full set, 2026-11-15 20:34: functions 210/224 first (224 within four; was 211 before the xxh64 cut was scored), hex functions 9/16 (16), apps 88/96 (96), hex programs 8/16 (12). Rules (user, 11-15): a `manage_task` call and an output-limit cut each score the text written so far, no do-over; 10 tool-call and 9 cut attempts, the first live cut verified under the corrected check. ADJUSTMENTS.md in the hex-programs, apps and vendors-all runs; methodology notes; set-aside logs renamed `set-aside.*.jsonl` (the report globs had read them).
- Muse Wonder 1.0 full set, 2026-11-15 21:10: functions 222/224 (224), hex functions 15/16 (16), apps 95/96 (96), hex programs 10/16 (16); in the agent-harness report.

- Gemini 4 Hydrogen High full set, 2026-11-15: functions 224/224 first attempt (first perfect row), hex functions 15/16 (16), apps 93/96 (96), hex programs 10/16 (15; 5 cells filter-blocked on the first attempt, bf x86-64 on all four). Gemini 3.8 Flash High functions completed (211/224, 224 within four) and hex functions 9/16 (13). In the tables; notes written.

- Gemini 4 Argon High complete 2026-11-14 21:45, all on agy 1.5.7 (pinned): 191/224 first, 205 within four; 29 cells filter-blocked on the first attempt (28 long), 19 on all four; 195 answered first time, 191 passed. Earlier-serving cells (122) superseded and re-run (user: option 1). In the tables; notes in cross-vendor, methodology, README, TODO. Follow-up eligible: Gemini 3.8 Flash High's last cell + hex (item 3) can now run (Argon no longer holds the quota).

- Kimi K3.1 Pro Highspeed complete 2026-11-14 18:43 (apps 86/96 first, 96 within four; hex programs 4/16 first, 16 within four; by-hand check of each failure kind: all the model's own). Removed from IN_PROGRESS, tables regenerated, notes added.

- **Kolibri re-tune and commit** (user, 2026-11-13): config re-tuned (bs 1 on the GB10: M16 N32 K64 G1 w4 s5; 2048
  from B200 E=256 with num_stages 3) and kept in eval/kolibri-tune/; serve.sh verified (vLLM reads it from the repo);
  47.3 / 47.1 tok/s tuned vs 46-48 default, no gain on today's stack. All pending work committed in six commits
  (d24d37c8f .. f86d07c1e) plus the methodology note; NOT pushed (the user has not asked). `.git/gc.log` reports too
  many unreachable loose objects (left by the history rewrite): `git prune` is housekeeping for the user to approve.

- **Write-up of every finished run** (2026-11-12, at the user's request; not committed): by-hand review of the new
  runs (no false rejects; 162 suspect attempts in 39 groups, 15 cross-check rejections); cross-vendor, apps, hex,
  methodology, analytics, README and TODO updated; new reports `live-model-eval-agent-harness.md` (Vibe, Muse) and
  `live-model-eval-effort.md` (effort, host, serving tier); new generators and `eval/model_names.py`; list prices
  for the five Codex models and Kimi Highspeed; code quality rebuilt (12,624 passing solutions re-run, all passed
  again); analytics section 10 and the dashboard regenerated; dashboard artifact republished (version 8).
- Opus 4.7 (older-Claude chain, third of six), finished 16:04 on 11-12: functions 209/224 first (223 within four), hex functions 16/16 first (16 within four), apps 81/96 first (96 within four), hex programs 9/16 first (12 within four).
- Muse Spark 1.3 agent-harness study, finished 12:30 on 11-12: functions 222/224 first (224 within four), hex
  functions 15/16 (16), apps 90/96 (96), hex programs 14/16 (16). 371 attempts, 346 on Muse Code 1.4.15 and 25 on
  1.4.18; 66 guard resamples (18% of attempts: disclose, they are hidden extra samples); 7 infra retries; 9 timeouts.
- Vibe agent-harness study, finished 02:33 on 11-12: Large 4 fn 156/224, apps 65/96, hex fn 14/16, hex programs
  8/16 within four (3 first; several json_lint timeouts); Medium 3.5 fn 91/224, apps 19/96, hex fn 6/16 (gate not met).
- Fable 5 (older-Claude chain, second of six): functions, hex 16/16, apps, hex programs finished 01:45 on 11-12.
- Opus 5 (older-Claude chain, first of six): functions, hex, apps, hex programs finished 00:42 on 11-12.

- **User answers 2026-11-26 11:3x:** Cursor harness audit: LATER (backlogged). ARM-reference study variant: SKIP
  (dropped). Mistral Medium 3.5 tool-free: FINISH on December's API credit after the 12-01 reset (35 long + 60
  adversarial, ~$2-3 real), then report the full row (DONE 12-01: finished and written up, see Done). Commit + push both remotes (GitHub after a sanitization check).

- **32 GB Mac study (user 2026-11-30; plan: eval/mac-32gb-test-plan.md):** which model is best on a 32 GB Mac. User
  decisions 11-30: a 128 GB M5 Max Mac for the fit check and the confirmation, with a 32 GB machine emulated by
  capping GPU memory; Qwen3.8-27B in (off the backlog for this study); the screens on the Aurora cluster, not this
  machine, arranged directly with Aurora SRE (request sent 11-30 15:0x, awaiting reply); the memory-cap rule is
  recommended, awaiting the user. Next: Aurora's reply; how to reach the Mac; a llama-server label in the harness;
  Stage 0 fit check.

- **User decisions 2026-12-03 14:4x (popup):** gpt-5.3-codex: HOLD the write-up until January's credits finish it.
  Mistral Medium 3.5 direct API with reasoning on: NOT NOW (backlogged, ~$10-20). Fable 5.2 + Mythos 5.2 second
  hex-program sample: FINISH after the 15:00 reset (eval/runs/claude-s2-at-reset-20261203.sh, which also stops the
  Opus 4.8 + Sonnet 5.5 second sample at 15:00). QUEUED: the stream path rejects any GNU as warning while the asm path
  ignores warnings (found 12-01 on MAI Code 2 Flash rpn.stream.aarch64.s3, `.zero 0`; changed no result): make the two
  consistent, with tests and a recheck of stored answers.
- **Second hex-program samples, 12-03 (user: burn the expiring weekly Claude usage; no new Claude models exist,
  claude-mythos-5 is 404):** eval/runs/apps-hex-claude-s2-20261203 (Opus 5.5 16/16 done; Fable 5.2 9/16, Mythos 5.2
  8/16 until the Fable limit) and apps-hex-claude-s2b-20261203 (Opus 4.8 + Sonnet 5.5, until 15:00). Both IN_PROGRESS.
  15:10: s2 complete (Fable 5.2 15/16 first, 16 within four; Mythos 5.2 15/16, 16; Opus 5.5 14/16, 16 with ZERO
  refusals, against 7/16, 12 and 22 refusals on 10-01). s2b stopped at 15:00 at 27/32; user 15:1x (popup): "Finish
  them" (resumed 15:12) and "Show both samples": the first sample stays the table row, the second goes alongside for
  the five models, and the refusal change is a dated finding. Keep both dirs in IN_PROGRESS for good (like the
  declared study) so the second sample never merges into the first-sample rows.
- **Second hex-program samples DONE 2026-12-03 15:55 and written up** (hex report: two second-sample columns in
  the whole-program table and a refused-attempts column, generated by eval/hex_tables.py from SECOND_SAMPLES; a
  safety-finding bullet and an "Added 2026-12-03" section; one line in the declared report). Opus 5.5 14/16 first,
  16/16 within four, 0 blocks in 18 (October: 7/16, 12/16, 22 of 34 blocked; p = 0.02); Fable 5.2 15/16 (16),
  Mythos 5.2 15/16 (16), Sonnet 5.5 12/16 (16, 0 blocks in 21), Opus 4.8 11/16 (15). Run dirs stay in IN_PROGRESS
  for good. Regenerated (no --quality).

- 2026-12-16 DONE (written up in reports/live-model-eval-agent-harness.md; 13.05 Bobcoins): IBM Bob Shell 2.1.0 harness study (user 12-16: separate harness row, full set, 40-Bobcoin cap, overage off, key reused from ~/.config/cba/bob.env). Adapter ported from COBOLAgent's vendor_bob.py (bca/liveeval/vendor_bob.py + tests; "/bob_" kept out of the model tables like Vibe/Muse). eval/runs/bob-study-20261216.sh; ledger ~/.local/state/bca/bob-spend.json. Write-up: a harness-study section next to Vibe/Muse (eval/harness_tables.py needs the bob_ glob).

- 2026-12-18 DONE (Flash 164/224, 78/96 apps; Nano 128/224, 58/96 apps; harness report): Mistral 5 Flash and Mistral 5 Nano in the Vibe harness study (user 12-17: "Vibe harness rows"; both answered one test call in Vibe 3.1.2 at $0.00, eval/audits/vibe-3.1.2-catalog-20261217). eval/runs/vibe-mistral-5-20261217.sh (smoke, functions, hex fn, apps, gated hex programs; Flash then Nano). Write-up: harness report rows. API tool-free rows not approved.
- 2026-12-18 DONE (Flash 183/224, 93/96 apps; Nano 120/224, 81/96 apps; $2.21 + $2.13 booked; main tables + harness comparison): Mistral 5 Flash and Nano tool-free through Mistral's API (user 12-18: "for an even comparison"; cap $8 booked per model; model-default effort). eval/runs/mistral-5-api-20261218.sh, started 17:01. User's portal 12-18 17:00, before the first call: API allowance 10% used (~$3 of $30), pay-as-you-go off (the allowance is a hard stop), resets ~12-31; Vibe allowance 5% used (~$15 of $300, the 12-17/18 Vibe runs included). Write-up: main tables, plus a harness-cost comparison in the harness report.
- 2026-12-19 DONE (126/224, 157 within four; apps 76/96; hex fn 13/16; hex programs 5/16 (14); level with the API row, p = 0.42; cross-vendor local-models section + README): Mistral 5 Nano Preview on the Aurora cluster (`nemochonk-nano`, open weights NemoChonk-Nano-95B-A7B-Preview, MXFP4, experimental on GB10). Start when Aurora SRE confirms the key grant AND the Mistral 5 API run is done. Default effort (high), Aurora's recommended sampling, no chat_template_kwargs, 128K context; 6-cell smoke, then the full set. Third Nano row beside the API and Vibe rows. gpt-oss-20b-mxfp4 is offline on Aurora from 2026-12-19 03:06Z.
