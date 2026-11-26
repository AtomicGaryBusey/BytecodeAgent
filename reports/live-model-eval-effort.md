# Live-model eval: effort, serving and run-to-run studies

> One model, run two ways (or twice the same way), on the same cells. These runs answer side questions the main
> tables cannot: what a reasoning-effort setting is worth, whether the host or the serving tier changes the result,
> and how much a result moves when nothing is changed at all.
> The runs made only for an effort comparison (`effort-study` in the run directory's name: two in October and
> November, eight for the GPT-6.2 ladder of 2026-11-23) are left out of every other table; the other runs here are the models' ordinary rows. Account caveats and method:
> [live-model-eval-cross-vendor.md](live-model-eval-cross-vendor.md),
> [cross-vendor-methodology.md](cross-vendor-methodology.md).

Every pair is first attempt against first attempt on identical cells, tested with the exact McNemar test on the
cells where the two runs disagree. Same prompts, same time limits (180 s; 400 s on the long battery), same four
attempts. The effort, host and tier pairs cover the 224 function cells, except the GPT-6.2 effort ladder, which covers the 96
app cells and the 16 hex-program cells; the second samples cover the long battery (54 cells), where the models
differ most. From `eval/effort_tables.py`:

| Comparison | A | B | First attempt A → B | Only A / only B passed | p | Within 4 A → B | Median call A → B | Median output tokens A → B | Timeouts A → B |
|---|---|---|---|---|---|---|---|---|---|
| Effort | OpenAI gpt-oss-120b (Cerebras), default effort | the same, `reasoning_effort: high` | 71 → 97 of 224 | 10 / 36 | < 0.001 | 117 → 138 | 1.4 s → 7.6 s | 1,997 → 12,149 | 1 → 18 |
| Effort | Kimi K3.1 Pro, `high` (catalog default since Kimi Code 2.5.3) | the same, `max` (catalog default on 2026-10-23) | 207 → 218 of 224 | 4 / 15 | 0.019 | 224 → 223 | 37.4 s → 77.8 s | 846 → 1,974 | 0 → 5 |
| Host | OpenAI gpt-oss-120b on Fireworks | the same on Cerebras | 71 → 71 of 224 | 16 / 16 | 1 | 120 → 117 | 11.5 s → 1.4 s | 2,077 → 1,997 | 0 → 1 |
| Serving tier | Kimi K3.1 Pro | Kimi K3.1 Pro Highspeed | 207 → 215 of 224 | 6 / 14 | 0.12 | 224 → 224 | 37.4 s → 19.3 s | 846 → 815 | 0 → 0 |
| Serving tier | Meta Muse Spark 1.3, contributor tier (Muse Code 1.4.15) | the same, paid tier (Muse Code 1.4.18) | 222 → 215 of 224 | 9 / 2 | 0.065 | 224 → 224 | 39.1 s → 42.7 s | 4,661 → 4,325 | 0 → 2 |
| Second sample (long battery) | Grok 4.7 build-fast, 2026-09-29 | the same, 2026-11-13 | 46 → 52 of 54 | 1 / 7 | 0.07 | 53 → 54 | 145.0 s → 144.4 s | 15,621 → 15,366 | 8 → 3 |
| Second sample (long battery) | Grok 4.7, 2026-09-28 | the same, 2026-11-13 | 48 → 44 of 54 | 8 / 4 | 0.39 | 50 → 52 | 275.5 s → 318.7 s | 16,024 → 15,639 | 18 → 21 |
| Second sample (long battery) | Grok 4.6, 2026-09-29 | the same, 2026-11-13 | 50 → 47 of 54 | 5 / 2 | 0.45 | 53 → 54 | 175.8 s → 128.9 s | 11,823 → 11,868 | 3 → 1 |
| Second sample (long battery) | Codex GPT-6 Astra, 2026-09-29 | the same, 2026-11-21 | 54 → 54 of 54 | 0 / 0 | 1 | 54 → 54 | 29.8 s → 20.3 s | 840 → 822 | 0 → 0 |
| Second sample (long battery) | Codex GPT-6 Sol, 2026-09-29 | the same, 2026-11-21 | 48 → 44 of 54 | 9 / 5 | 0.42 | 54 → 54 | 34.6 s → 30.4 s | 1,600 → 1,563 | 0 → 0 |
| Effort (hex programs) | Codex GPT-6.2 Sol, `low` (default) | the same, `medium`, hex programs | 13 → 16 of 16 | 0 / 3 | 0.25 | 16 → 16 | 28.4 s → 48.3 s | 1,289 → 1,874 | 0 → 0 |
| Effort (hex programs) | Codex GPT-6.2 Sol, `low` (default) | the same, `high`, hex programs | 13 → 16 of 16 | 0 / 3 | 0.25 | 16 → 16 | 28.4 s → 59.3 s | 1,289 → 2,774 | 0 → 0 |
| Effort (apps) | Codex GPT-6.2 Sol, `low` (default) | the same, `medium`, apps | 91 → 93 of 96 | 2 / 4 | 0.69 | 96 → 96 | 22.2 s → 27.1 s | 949 → 1,236 | 0 → 0 |
| Effort (apps) | Codex GPT-6.2 Sol, `low` (default) | the same, `high`, apps | 91 → 91 of 96 | 5 / 5 | 1 | 96 → 96 | 22.2 s → 39.3 s | 949 → 1,780 | 0 → 0 |
| Effort (hex programs) | Codex GPT-6.2 Astra, `low` (default) | the same, `medium`, hex programs | 11 → 15 of 16 | 1 / 5 | 0.22 | 16 → 16 | 18.7 s → 53.9 s | 729 → 1,189 | 0 → 0 |
| Effort (hex programs) | Codex GPT-6.2 Astra, `low` (default) | the same, `high`, hex programs | 11 → 16 of 16 | 0 / 5 | 0.062 | 16 → 16 | 18.7 s → 507.3 s | 729 → 1,678 | 0 → 0 |
| Effort (apps) | Codex GPT-6.2 Astra, `low` (default) | the same, `medium`, apps | 91 → 94 of 96 | 1 / 4 | 0.38 | 96 → 96 | 18.7 s → 21.5 s | 794 → 874 | 0 → 0 |
| Effort (apps) | Codex GPT-6.2 Astra, `low` (default) | the same, `high`, apps | 91 → 96 of 96 | 0 / 5 | 0.062 | 96 → 96 | 18.7 s → 23.2 s | 794 → 955 | 0 → 0 |

Where the disagreeing cells fall (only A passed / only B passed, by battery) and the effort each run recorded:

| A | B | Round 1 | Round 2 | Long | Adversarial | Apps | Hex programs | Recorded effort A | Recorded effort B |
|---|---|---|---|---|---|---|---|---|---|
| OpenAI gpt-oss-120b (Cerebras), default effort | the same, `reasoning_effort: high` | 3 / 4 | 4 / 16 | 2 / 5 | 1 / 11 | 0 / 0 | 0 / 0 | model-default | high |
| Kimi K3.1 Pro, `high` (catalog default since Kimi Code 2.5.3) | the same, `max` (catalog default on 2026-10-23) | 1 / 3 | 2 / 1 | 0 / 7 | 1 / 4 | 0 / 0 | 0 / 0 | high | cli-default, max |
| OpenAI gpt-oss-120b on Fireworks | the same on Cerebras | 1 / 3 | 7 / 6 | 1 / 0 | 7 / 7 | 0 / 0 | 0 / 0 | model-default | model-default |
| Kimi K3.1 Pro | Kimi K3.1 Pro Highspeed | 1 / 3 | 3 / 1 | 2 / 6 | 0 / 4 | 0 / 0 | 0 / 0 | high | high |
| Meta Muse Spark 1.3, contributor tier (Muse Code 1.4.15) | the same, paid tier (Muse Code 1.4.18) | 3 / 0 | 1 / 0 | 4 / 2 | 1 / 0 | 0 / 0 | 0 / 0 | model-default (max, as audited) | model-default (max, as audited) |
| Grok 4.7 build-fast, 2026-09-29 | the same, 2026-11-13 | 0 / 0 | 0 / 0 | 1 / 7 | 0 / 0 | 0 / 0 | 0 / 0 | cli-default | cli-default |
| Grok 4.7, 2026-09-28 | the same, 2026-11-13 | 0 / 0 | 0 / 0 | 8 / 4 | 0 / 0 | 0 / 0 | 0 / 0 | cli-default | cli-default |
| Grok 4.6, 2026-09-29 | the same, 2026-11-13 | 0 / 0 | 0 / 0 | 5 / 2 | 0 / 0 | 0 / 0 | 0 / 0 | cli-default | cli-default |
| Codex GPT-6 Astra, 2026-09-29 | the same, 2026-11-21 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | cli-default (low) | low |
| Codex GPT-6 Sol, 2026-09-29 | the same, 2026-11-21 | 0 / 0 | 0 / 0 | 9 / 5 | 0 / 0 | 0 / 0 | 0 / 0 | cli-default (medium) | medium |
| Codex GPT-6.2 Sol, `low` (default) | the same, `medium`, hex programs | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 3 | low | medium |
| Codex GPT-6.2 Sol, `low` (default) | the same, `high`, hex programs | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 3 | low | high |
| Codex GPT-6.2 Sol, `low` (default) | the same, `medium`, apps | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 2 / 4 | 0 / 0 | low | medium |
| Codex GPT-6.2 Sol, `low` (default) | the same, `high`, apps | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 5 / 5 | 0 / 0 | low | high |
| Codex GPT-6.2 Astra, `low` (default) | the same, `medium`, hex programs | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 1 / 5 | low | medium |
| Codex GPT-6.2 Astra, `low` (default) | the same, `high`, hex programs | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 5 | low | high |
| Codex GPT-6.2 Astra, `low` (default) | the same, `medium`, apps | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 1 / 4 | 0 / 0 | low | medium |
| Codex GPT-6.2 Astra, `low` (default) | the same, `high`, apps | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 5 | 0 / 0 | low | high |

## Findings

- **More effort buys first-attempt accuracy in both models, at a cost that differs by an order of magnitude.**
  gpt-oss-120b gains 26 cells (32% to 43%; 36 gained, 10 lost) for six times the output tokens and five times the
  time per call, and starts hitting the time limit (18 timeouts against 1). Kimi K3.1 Pro gains 11 cells (92% to
  97%; 15 gained, 4 lost) for 2.3 times the tokens and twice the time. Both differences are significant.
- **For Kimi K3.1 Pro the extra effort does not change what gets solved, only how soon.** At `high` it recovers all
  224 cells within four attempts; at `max`, 223. The first-attempt gap is in the harder batteries: 7 of the 15
  cells only `max` passed are in the long battery and 4 in the adversarial one.
- **GPT-6.2 at `low` leaves a little accuracy on the table, mostly for Astra, and mostly on hex programs**
  (2026-11-23, named by the user: Sol and Astra at `medium` and `high` against their `low` rows of 11-22, on the
  two whole-program batteries; the function batteries were not re-run, as at `low` both already pass 52-53 of the
  54 long-battery cells). Hex programs first attempt: Sol 13 -> 16 at both `medium` and `high`; Astra 11 -> 15 at
  `medium` and 11 -> 16 at `high`. Apps: Sol 91 -> 93 (`medium`) and 91 -> 91 (`high`, 5 cells gained and 5 lost);
  Astra 91 -> 94 (`medium`) and 91 -> 96 (`high`), a perfect score that only Gemini 4 Neon High has in the main table. No single
  pair is significant at 0.05 (the closest are Astra `high`, p = 0.062 on each battery), but Astra at `high` lost no
  cell `low` had passed on either battery: 10 gained, 0 lost over the 112 cells together (p = 0.002). Sol at
  `high` shows no such pattern (8 gained, 5 lost; p = 0.58). Every run passes every cell within four attempts, so
  effort here changes how soon, not whether. The cost is small: median output tokens rise by 1.1-2.3 times, and
  apps calls take 21-39 s against 19-22 s. One exception: 9 of Astra's 16 `high` hex-program calls (02:05-02:15
  PST) took 500-620 s instead of 18-53 s with no more output tokens and no retry in the CLI's log, a delay on the
  service's side, which is why that pair's median call reads 507 s. Codex CLI 0.171.0 throughout, ChatGPT Pro, 3
  calls at once; the main-table rows stay at the pinned catalog default, `low`.
- **gpt-oss-120b's ceiling is the model.** `high` is the top of the three levels Cerebras accepts for it
  (`low`, `medium`, `high`); at that level it is still at 43% and recovers 138 of 224 within four.
- **The host does not matter for gpt-oss-120b's accuracy.** Fireworks and Cerebras each score 71 of 224 and
  disagree on 32 cells, split exactly 16 / 16. Cerebras is eight times faster per call (1.4 s against 11.5 s) at
  about 1.6 times Fireworks' cost for this model ($1.96 against $1.21 charged for the function batteries). Speed changes
  nothing that is scored here, because neither host is near the time limits on this model.
- **Kimi's Highspeed tier did not cost accuracy.** K3.1 Pro Highspeed scored 215 against the standard tier's 207 at
  the same `high` effort; the 8-cell difference is not significant (p = 0.12; the two runs disagree on 20 cells, 6 one way and 14 the
  other). Highspeed answers in half the time for twice the list price and twice the plan quota. The app and hex batteries
  (finished 2026-11-14) agree: 86/96 apps first attempt against 85/96, all 96 within four in both; 14/16 hex
  functions against 11/16; 4/16 hex programs first attempt in both (16 and 15 within four).
- **Muse's paid tier did not do better than its contributor tier.** Muse Spark 1.3 on the paid tier scored 215 of
  224 function cells first attempt against the contributor tier's 222 (they disagree on 11 cells, 9 one way and 2 the
  other; p = 0.065), 224 within four in both; on the 96 app cells, 85 against 90 first attempt (7 / 2, p = 0.18) and
  94 against 96 within four. Neither difference is significant at 0.05, and both are within the run-to-run variation below. One paid attempt is a Muse search proposal scored as an empty answer under the 2026-11-16 rule (the run's ADJUSTMENTS.md).
  The client sends byte-identical requests in both tiers apart from the account's tier
  (`eval/audits/muse-1.4.18-tiers-20261113`), but the two halves did not run on the same Muse Code version: the
  contributor run used 1.4.15 (6 app attempts on 1.4.18), the paid run 1.4.18 (functions) and mostly 1.4.20 (apps),
  as the CLI updated itself before it was pinned. So this pair compares tier and client version together. Muse
  Spark 1.3 is an agent-harness row (Muse's own instructions present, no tools sent), reported in
  [live-model-eval-agent-harness.md](live-model-eval-agent-harness.md).

- **Run-to-run variation is real and about as large as some of the differences above.** Three Grok models re-ran
  the long battery on 2026-11-13 with the same CLI (grok 1.0.41), effort and limits as in September. Their first-attempt
  scores moved by +6 (Grok 4.7 build-fast, 46 -> 52), -4 (Grok 4.7, 48 -> 44) and -3 (Grok 4.6, 50 -> 47) of 54,
  with the two runs disagreeing on 8, 12 and 7 cells. None of the three changes is significant (p = 0.07, 0.39,
  0.45), and within four attempts the runs agree to within two cells. Tokens and time per call barely moved, so it is
  the answers that vary, not the load. Two consequences: the order of the three Groks on the long battery flips
  between samples (50 / 48 / 46 in September, 47 / 44 / 52 now), so **differences of a few cells on one battery
  should not be read as a ranking**; and the first-attempt figure is the noisy one, while within-four is stable.
- **Two Codex models re-ran the long battery on 2026-11-21** (named by the user; same pinned effort as in
  September, Astra `low` and Sol `medium`, but Codex CLI 0.167.0 against 0.157.1 then, and ChatGPT Pro 100 against
  Plus). GPT-6 Astra repeated exactly: 54 of 54 first attempt in both runs, no cell disagreeing. GPT-6 Sol moved
  from 48 to 44 (9 cells passed only in September, 5 only now; p = 0.42), and both runs pass all 54 within four.
  Tokens per call did not change (840 -> 822 and 1,600 -> 1,563); calls were a little faster. So Sol varies by about
  as much as the Groks, while a model at the ceiling, like Astra, has no room to vary.
  The second samples are not any model's row in the main tables: those keep the first run.

## Why the Kimi K3.1 Pro pair exists

K3.1 Pro's function batteries first ran on 2026-10-23 and 10-24 at `max`, the effort Kimi Code 2.3.1's catalog gave
the model by default. After a new `kimi login` on 2026-11-11 the catalog default was `high`, and the model's app and
hex batteries of 2026-11-10 had already run at `high`. Every row in the main tables is at its CLI's default effort,
so the function batteries were re-run at `high` on 2026-11-11 (Kimi Code 2.5.3, re-audited) and that run is now the
model's row: 207/224. The `max` run (218/224) is the same harness, prompts and limits, and is kept here. It records
its effort in each cell's metadata (`cli-default`, `max`), not in each attempt, because per-attempt recording was
added to the Kimi adapter later.

## Not covered

- No effort comparison for any Claude, Grok or Gemini model, nor for any Codex model other than GPT-6.2 (above, on
  apps and hex programs only): each ran at its CLI's default only. The Codex
  rows differ in catalog default (`low` for GPT-6.1 Sol, GPT-6.1 Terra and GPT-5.6 Sol; `medium` for GPT-5.6 Terra
  and Luna, as for GPT-6 Luna), which is a difference between rows, not a study.
- Run-to-run variation is measured for three Grok and two Codex models on one battery only (above). Second
  long-battery samples for Claude Opus 5.5 and Fable 5.1 are queued (they wait on the Claude plan). For the other pairs there is one run per setting; as a rough guide, the two Kimi serving tiers at
  the same effort differ on 20 of 224 cells and the two gpt-oss-120b hosts on 32.
- The Muse tier comparison covers functions and apps only: the paid tier did not run the hex batteries.
