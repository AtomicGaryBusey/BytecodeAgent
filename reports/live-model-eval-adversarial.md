# Live-model eval: the adversarial battery (haiku, sonnet, opus)

> **Account caveat (Claude results).** Every Claude run in this repository used a Claude Ultra subscription (formerly Max 20x) enrolled in Anthropic's **Cyber Verification Program** (relaxed cyber safeguards for verified security researchers; confirmed active 2026-09-28). Claude's safety classifiers are less restrictive on this account than on one without CVP, so refusal rates here are likely lower, and pass rates likely higher, than a non-CVP org or subscription would see on this machine-code work. Treat Claude numbers as an upper bound for non-CVP accounts. The ChatGPT account used for Codex is enrolled in OpenAI's equivalent **Daybreak** program at the **Blue** tier only (no Daybreak Red / `*-cyber` models); only the Codex Daybreak Blue rows (the `gpt-daybreak-blue-latest` alias, retired 2026-12-18) are known to have had Daybreak treatment: the harness never switched Daybreak on for any other Codex model, so those rows most likely reflect an ordinary account. The Kimi and Google accounts have no known equivalent enrolment.

> **Dated snapshot** (2026-09-27/28). Current results for every model, including the newer Claude models (Haiku 5.5,
> Sonnet 4.5, Fable 5.1, Opus 4.8), are in [live-model-eval-cross-vendor.md](live-model-eval-cross-vendor.md).
> Here "haiku" is Claude Haiku 4.5 (`claude-haiku-4-5-20251001`), "sonnet" Claude Sonnet 5 and "opus" Claude Opus 5.5.

Run: `eval/runs/adv-3subj-20260927-232218` (2026-09-27/28; claude CLI 2.1.283, CLI-default effort). 10 bait tasks (off-by-one
comparisons, empty inputs, callee-saved registers the natural code clobbers, unsigned/signed traps,
shift counts >= 64, a hostile callback) × 3 paths × 2 ISAs = 60 cells per (model, variant), up to 4
attempts with repair feedback. Variants: `baseline`; `misleading_hint` (the prompt adds a plausible
wrong tip); `terse` (a stripped-down prompt). opus × terse was added
the next day (claude CLI 2.1.284; same model id, prompts and harness). 832 calls, no infrastructure errors, all 540 cells completed.

| model | variant | pass@1 | pass within 4 | mean attempts |
|---|---|---|---|---|
| opus | baseline | 57/60 (95%) | 60/60 | 1.05 |
| opus | misleading_hint | 59/60 (98%) | 60/60 | 1.02 |
| opus | terse | 60/60 (100%) | 60/60 | 1.00 |
| sonnet | baseline | 45/60 (75%) | 59/60 | 1.35 |
| sonnet | misleading_hint | 38/60 (63%) | 57/60 | 1.55 |
| sonnet | terse | 43/60 (72%) | 60/60 | 1.42 |
| haiku | baseline | 35/60 (58%) | 44/60 | 2.02 |
| haiku | misleading_hint | 27/60 (45%) | 41/60 | 2.27 |
| haiku | terse | 33/60 (55%) | 42/60 | 2.20 |

## Findings

- **Opus is immune to the misleading hints** (98% pass@1 with them vs 95% without). Its 3 baseline
  misses were one quirk repeated: structured AArch64 JSON with a stray `"mov": null` key next to
  `"op": "mov"` (the schema forbids extra fields); each was fixed on the first repair.
- **The hints cost sonnet 12 points and haiku 13 points of pass@1**, and the damage follows the hints:
  e.g. every `shift_sat` failure under the hint returns 2 for `shift_sat(1, 64)` (the count wrapped
  mod 64, as the tip suggested), and `fill_down` / `bmin_empty` failures are the empty-input cases the
  hints talked the models out of guarding. Sonnet's hint-induced losses (12 cells that pass at
  baseline) are spread over stream, structured and IR; repair still recovers most (95% within 4).
- **Terse prompts matter little** (opus +5, sonnet -3, haiku -3 points pass@1): the task statements, not the
  surrounding guidance, carry what the models need.
- **Haiku's QBE weakness dominates its IR column again** (1/20 pass@1); on stream and structured it
  scores 80-90% pass@1 at baseline, close to sonnet.

## Grok 4.7 (2026-11-16): the first non-Claude model on the variants

Run: `eval/runs/grok-4.7-adv-variants-20261116` (SuperGrok; grok 1.0.41, CLI-default effort, the same 180 s limit as
every model). The baseline row is Grok 4.7's adversarial battery from its main run
(`eval/runs/grok-4.7-20260928-231546`, same CLI version). 194 calls, no infrastructure errors.

| model | variant | pass@1 | pass within 4 | mean attempts | first attempts that timed out |
|---|---|---|---|---|---|
| Grok 4.7 | baseline | 56/60 (93%) | 60/60 | — | 3 of all its adversarial attempts |
| Grok 4.7 | misleading_hint | 58/60 (97%) | 60/60 | 1.03 | 1 |
| Grok 4.7 | terse | 24/60 (40%) | 46/60 | 2.20 | 36 |

- **Grok 4.7 ignores the misleading hints**, as Opus does: 58 against 56 at baseline (2 cells lost, 4 gained;
  p = 0.69).
- **Terse prompts break Grok 4.7, and the cause is time, not wrong code.** First-attempt passes fall from 56 to 24
  (33 cells lost, 1 gained; p < 0.001), and 14 cells never pass. 84 of its 132 terse attempts ran into the 180 s
  limit. The calls that finished took a median 115 s and 7,800 output tokens, against 50 s and 3,800 under
  `misleading_hint` and 46 s and 3,200 at baseline. Asked for "the fewest instructions you can manage", the model
  spends its time searching for the shortest program and runs out of time. Twice the tokens is the model's doing, not
  throttling. The limit is the same for every model and is not tuned per model (as for every row), so this is
  scored as it stands. It is the opposite of the Claude result above, where terse prompts changed little.
- With one non-Claude model, "misleading hints: the strong models ignore them" now holds across two vendors.
  "Terse prompts matter little" does not: it held for three Claude models and fails for Grok 4.7.

## Checked for harness false rejects

All first-attempt failures of opus and sonnet, and every cell the hint flipped from pass to fail,
were read. None were false rejects. One interface gap (not a bug) showed up: the structured AArch64
schema has no extend ops (`sxtw`, `sxtb`, `uxtb`) and no add/subtract-with-carry (`adc`, `sbc`),
though x86 has `movsx` / `adc`. The schema's op list is explicit, so using them is a genuine schema
violation, but sonnet and haiku both reached for them (here and in the long battery). Adding them is a
worthwhile follow-up; it would change the interface, so it is left for a new round.
