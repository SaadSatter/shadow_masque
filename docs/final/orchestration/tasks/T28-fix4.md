# T28-fix4: cleanup, retraining proposal, then browser validation (decision #163)

Handoff id: HO-T28-fix4-orchestrator. Assigned: tech-lead; then qa (Gate 1, incl. automated browser checks); evaluation-specialist (Gate 2, incl. proposal review); Gate 3; then Saad's own playtest.
Base: `experiment/scroll` at d35c2ca. Branch `task/T28-fix4`. Read: `reports/T28-fix3-qa.md`@235ee76, `reports/T28-fix3-eval.md`@d35c2ca, `reports/T28-tech-lead.md`@038789a (training plan).

## Saad's request (#163, verbatim summary)

Cleanup: (1) fix the sword-landing discrepancy between guards and disguised rivals; failing regression test first; equivalent outcomes under equivalent conditions. (2) Baseline sight assumption → 4 columns; keep the 5-column evaluation results as historical evidence; document new results separately. (3) Investigate the timing-sensitive test: real performance requirement or thread scheduling? Prefer deterministic synchronisation over wall-clock assertions; do not simply loosen the threshold. (4) Update VERSUS_SPEC.md and directly affected docs to the approved visibility rules (#154–#161).
Browser validation after independent QA acceptance. Retraining proposal prepared, not executed. No training, paid calls or merge into `main`. Preserve the existing build and trained rival.

## Build (tech-lead)

1. Sword tell (QA-N1, `evaluation/t28fix3/n1_sword_tell.py`): a sword thrown at a disguised rival and at a guard under the same conditions gives byte-identical observations to every seat at all gaps 2–8; failing test first; rule-map row if a rule changes.
2. `SIGHT = 4` in `agents/versus_baseline.py` and `agents/macros.py`; `MACROS.md` consistent. Keep the five baseline-competence tests passing.
3. Timing test `test_qa_T22_probes.py::test_server_ai_seat_gets_only_seat_b_and_a_slow_policy_is_a_logged_fallback_never_sent[ai]`: report what it measures (the 0.04 s live AI budget, #45, vs scheduling). Propose a deterministic version (e.g. injected clock or event) in your report as old→new; QA applies test edits. If production code needs an injectable clock, make that change.
4. Docs: `docs/final/VERSUS_SPEC.md` (R-V14 and visibility), `docs/final/GDD.md` §"what a player sees" only where it states the room rule for the scrolling line, clearly marked as `experiment/scroll` (main's one-room text stays true for `main`), `docs/RULE_SOURCE_MAP.md`.
5. Retraining proposal `docs/final/orchestration/proposals/T28-retrain.md`: observation/action interface changes (exact encoder diff), whether existing PPO weights can be reused, scratch vs fine-tune with reasoning, runtime/compute/cost estimates from a short timing measurement (no training), train/validation/held-out separation (new held-out set sealed by SHA-256 before any run), evaluation against the 4-column baseline, acceptance criteria and rollback conditions (the shipped rival on `main` stays untouched).

## Permitted writes

`pop/**`, `agents/**` except weights, `server/**`, `web/**`, `render/**`, `play.py`, the docs named above, `docs/final/MACROS.md`, new tests `tests/test_t28_fix4*.py`, the proposal, `reports/T28-fix4-tech-lead.md`. No existing-test edits (list old→new).

## Gate 1 (qa)

Verify 1–4 independently; apply test edits; full suite `--all-extras`. Then automated browser checks against the web build of this branch (headless, e.g. Playwright if available; otherwise say what was used): camera continuity across former room seams, independent cameras for two seats, 4-col/1-row mutual visibility, disguised rival vs guard indistinguishable, sword throw/land/retrieve, trap placement and visibility, combat at viewport edges, and no layout/opponent-state leakage in any client payload or bundle. Label these automated, not playtests. Report exact launch commands for Saad's human playtest.

## Gate 2 (evaluation-specialist)

Hidden information after 1–2; baseline results at sight 4 (new file, 5-column results kept); review the retraining proposal for soundness (split separation, criteria, rollback). No H6, no training.

## Gate 1 dispatch note (2026-11-30)

Verify `task/T28-fix4` at ad005a6 (report a1ff8c1). Branch `gate/T28-fix4-qa` from a1ff8c1. Specific points: (a) the Tech Lead found no engine defect for the sword tell and attributes the Gate 2 N1 gap-4 difference to the guard drawing and stepping when it sees B; check that independently against `evaluation/t28fix3/n1_sword_tell.py` and say whether an exploitable tell remains (drawn guard deflects vs sheathed disguised rival); (b) `AVOID_MARGIN = 1` added to keep baseline tests passing at sight 4 (cause of failures at 4 not found); (c) apply the timing-test old→new, keeping `_assert_own_seat`; (d) `agents/rl/encoder.py` keeps `SIGHT = 5` (shipped rival) — confirm it is correctly left alone.

## Gate 2 dispatch note (2026-11-30)

Review `gate/T28-fix4-qa` at 584bf39 (code ad005a6, QA tests 4e7239d). Branch `gate/T28-fix4-eval` from 584bf39. Read `reports/T28-fix4-tech-lead.md`@a1ff8c1 and `reports/T28-fix4-qa.md`@584bf39. Points: QA N1 (`AVOID_MARGIN = 1` makes path planning avoid 5 cells; is "baseline at sight 4" a fair label, and what do the numbers say, new results file separate from the 5-column history); QA N5 (guard draws when facing B within 4, disguised rival does not: pre-existing designed tell, rate it); encoder `SIGHT = 5` (N2); the retraining proposal `proposals/T28-retrain.md` (split separation, H7 seal, criteria, rollback, cost range). No H6, no training, no paid calls.

## Proposal amendment (T28-fix4-prop, 2026-11-30)

Tech-lead amends `docs/final/orchestration/proposals/T28-retrain.md` on branch `task/T28-fix4-prop` from `experiment/scroll` 31522d7, per `reports/T28-fix4-eval.md`@31522d7 "Retrain proposal": (1) a written H7 start-selection rule for the 30x6 world (replacing PROTOCOL.md §3.1's room keys), to be committed before any start is generated; (2) mandatory extra full-duel validation batch if two arms run, pre-registered tie-break; (3) criterion 3 with interval and effective n; H7 runs once, one arm, engine frozen between seal and run; plus the smaller points (exact training opponent mix, absolute-position memorisation disclosure, 0.5–1.5 M step cost range, D1 "on screen" definition). Use the label "baseline-4 (path margin 1)". Docs only. Then evaluation-specialist re-reviews the proposal only.

## Proposal re-review dispatch (2026-11-30)

Evaluation-specialist re-reviews `proposals/T28-retrain.md` at `task/T28-fix4-prop` 0e63b4a against `reports/T28-fix4-eval.md`@31522d7. Includes: check the H7 rule is satisfiable on the actual 30x6 world (count candidate floor cells, seat pairs >= 9 columns, guard spans) without generating or sealing any start; flag Saad's open choices (9-column separation, tie-break margin 2, D1 definition, 50/50 opponent mix). Branch `gate/T28-fix4-prop-eval` from 0e63b4a. Docs and read-only scripts only.
