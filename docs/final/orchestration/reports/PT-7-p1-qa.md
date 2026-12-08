---
handoff_id: HO-PT-7-p1-qa
task_id: PT-7-p1-qa
date: 2026-12-08 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: reports/PT-7-p1-impl-tech-lead.md@3c6ebcd (origin/task/PT-7-p1-impl); docs/final/orchestration/tasks/PT-7-p1-qa.md@71ff63b (main)
source_branch: gate/PT-7-p1-qa
source_commit: base 3c6ebcd plus this report and tests/test_pt7_p1_qa.py (own sha is returned in the final message)
reviewed_commit: 3c6ebcdb78b52444535afa9161b28e68ff86b05e (work ddd289c)
verdict: ACCEPT WITH NOTES
scope: Gate 1 on PT-7 part 1 engine rules (a, b, d, e) and the spk2 registration; spk2 findings provisional (decision #275 revises the bot)
next_action: Gate 2 (Evaluation Specialist) on the engine; follow-up QA on the revised spk2 after #275
student_decision_required: no (the Tech Lead's open question on V7-2 seat B is overtaken by #275)
---

# PT-7-p1-qa: QA report

Status: done. Per the coordinator's note, spk2 findings are provisional; the engine parts carry full weight.

## Work completed
Checked out 3c6ebcd, read the diff against be6afaf, ran the full suite once on the clean tree, and wrote 16 independent tests (`tests/test_pt7_p1_qa.py`). Mutation check: against the be6afaf `pop/versus.py` 8 of the 16 fail (rate, draw count, order, dive-kick guarantee, protected lunge, attacker sword, roll visibility); the other 8 pass on both engines (they pin things that stay: spk2 structure, registration, determinism, thrown sword, stance-change parity, no-roll cases).

## Paths
Added: `tests/test_pt7_p1_qa.py`, this report. No production code or existing tests touched. Scope of 3c6ebcd against be6afaf, non-test non-doc: `agents/modes.py`, `agents/protected_aware.py` (new), `evaluation/controllers.py`, `pop/versus.py`.

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Downed body: no damage, push, re-knockdown; lunge spent; thrown sword harmless; same-frame second knockdown refused | yes | diff of `_contacts` (spent effect for lunge, kick, sweep on `knocked_down`; thrown sword and guard branches gated); my `test_downed_rival_takes_no_damage_from_repeated_lunges` (hp 3, no push, attacker keeps sword and cell), `test_no_draw_for_a_spent_hit...`; TL tests for guard and sword. The same-frame refusal (`if other.knocked_down: continue`) contradicts no decision (#273 keeps today's order); it is nearly unreachable (only a rival kicks or sweeps, and a rival has one other body), so it is a safety net. Note: my thrown-sword test also passes on the old engine (sword path not reached identically); the TL's `test_thrown_sword_*` covers the rule |
| 2 | Disarm: one randrange(4) per applied knockdown on a drawn rival, order, ~25%, no draw otherwise, no guaranteed disarm, deterministic | yes | `test_disarm_rate_is_about_a_quarter_over_many_seeds` (400 seeds, sweep and kick, bound 18 to 32 percent), `test_the_real_stream_one_randrange...` (`[(4,)]`, none on the spent second sweep), `test_order_is_cancel_then_roll_then_drop_then_knockdown` (knocked_down is 0 at roll and drop), `test_guaranteed_dive_kick_disarm_is_gone` (both outcomes), `test_same_seed_...identical_trace`; TL tests for sheathed, unarmed, blocked, guard |
| 3 | Counter-disarm blocked while down; queued stance change otherwise untouched | yes | `not other.knocked_down` is the only change on the disarm line; `test_downed_defender_queued_stance_change_is_otherwise_untouched` (stance and queue equal to a standing control for k 1 to 3), `test_the_attacker_keeps_its_sword_against_a_downed_defender` |
| 4 | Window counter 10 to 9 contact frames | yes | `KNOCKDOWN_FRAMES` still 10; TL spy test shows 9 contact frames (ran, passes) |
| 5 | spk2 differs from spk1 only by not striking a protected body; locked files, weapon_baseline, spike_aware, agents/rl/**, TR-2 weights byte-identical to be6afaf; resolves; identity in artifacts | yes | `git diff be6afaf HEAD` is empty for agents/rl, weights, weapon_baseline, spike_aware, baseline, macros, versus_baseline, disguise_baseline, seats, observation, interface, versus_runner; `test_spk2_overrides_only_the_protected_body_rule`; `test_spk2_equals_spk1_decisions_while_no_figure_is_protected`; `test_registration_leaves_the_other_bots_resolving_as_before` (describe gives version spk2, bot_module agents.protected_aware) |
| 6 | Registration edits do nothing else; conftest reviewed | yes | `agents/modes.py` +5 lines (one Mode, one `-spk2` factory branch placed before `-spk1`); `evaluation/controllers.py` `PROTECTED_AWARE` tuple, one branch, error message list. conftest: adds `PRE_PT7_HISTORY` (4 ids), reason text, a skip marker only; no existing marker changed |
| 7 | Changed assertions only the 2 contradictions plus D4-kind; 4 new history skips keep bars | yes | `test_swordplay.py` (lunge test flipped, dive-kick test split), VERSUS_REPIN, M3 GOLDEN (greedy unchanged), fixed-seed dicts (2 keys each, PT6 kept); thresholds untouched; the 4 ids show as skips in the run |
| 8 | Hidden info: no new key or legal-action change; no roll leak ahead of event | yes | `pop/versus.py` diff touches no observation or legal-action code; `test_no_roll_outcome_is_visible_before_the_knockdown_frame` (seeds with different roll, identical observations and legal actions for both seats until the event frame), `test_downed_guard_observation_keeps_its_shape_and_leaks_no_rng_words` |
| 9 | Full suite once on a clean tree, counts separated | yes | below |

## Tests run
Environment: main checkout `.venv`, worktree clean at 3c6ebcd, one pytest at a time, load about 6.
```
.venv/bin/python -m pytest -q -p no:cacheprovider -rf     (tree clean at 3c6ebcd)
4115 passed, 65 skipped, 41 xfailed, 10 warnings in 424.81s (0:07:04)
```
Separated: passed 4115; skipped 65; xfailed 41; excluded 0; failed 0. This matches the Tech Lead's counts (the report commit adds no tests). My 16 new tests are outside that run (tree must stay clean): `tests/test_pt7_p1_qa.py` 16 passed in 0.22s. `tests/test_pt7_p1_spk2_bot.py`: 16 passed, 1 xfailed.

## Findings
Reproduced:
- [minor, provisional, spk2] `tests/test_pt7_p1_spk2_bot.py::test_the_new_bot_sweep_chain_at_v7_2_seat_b_is_a_known_finding` still xfails (194 sweeps against bound 150) on 3c6ebcd. Confirms the Tech Lead's finding; overtaken by decision #275 (revised bot). Not an engine defect. Re-check in the follow-up QA.
Unverified or notes:
- [note] The disarm window and 25 percent rate hold statistically, but a rival whose sword is `drawn` while disguised was not constructed; the no-draw for disguised rivals relies on the "drawn" condition (a disguised rival holds no drawn sword per the TL).
- [note] Pending spk2 counterparts remain `xfail(run=False)`; the four moved competence tests have no passing replacement until re-measurement (#270).
- [note] Rolls shift the duel RNG stream: pre-PT-7 traces replay differently; evidence must be labelled pre-PT-7 (as the TL says).
No blocker or major finding.

## Not checked
Disguised-rival roll with a real disguise setup; online server path (no change in `server/`); Playwright (no `web/` change); behaviour of the revised spk2 (#275); a live game-feel or evaluation re-measurement (Gate 2).

## Requested next action
Gate 2 on the engine rules; follow-up QA of the #275 spk2 revision.
