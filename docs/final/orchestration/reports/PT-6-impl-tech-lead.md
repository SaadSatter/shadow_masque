---
handoff_id: HO-PT-6-impl-tech-lead
task_id: PT-6-impl
date: 2026-12-07 19:30 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-6-impl.md@548e7bc; reports/PT-47-INV-tech-lead.md@fe0a1d9; reports/PT-6b-TR2-impact.md@990af17 (ml/PT-6b-TR2-impact); tests/test_pt6_spikes_qa.py and reports/PT-6-qa.md@0294fd1 (gate/PT-6-qa)
source_branch: task/PT-6-impl
source_commit: 911e516 (base 254aab7, gate/PT-5-impl-eval)
reviewed_commit: n/a
verdict: n/a
---

# PT-6-impl: tech-lead report (lethal spikes + PT-6b spike-aware bots, Option C)

Status: partial. The engine rule, the Option C bots, the LLM prompt and the approved test changes are done. 26 existing tests still fail: all are competence or win-rate tests of the historical bots (group B5). The brief and #266 D4 send those to Saad, so I did not touch them. The full suite is therefore not green.

## Work completed
1. **Engine (R-V-PT6a to c, `pop/versus.py` only).** One occupancy test per frame, `Duel._spike_check`, runs after every mover, pusher and fall and before `_check_end`. A grounded rival (`posture == "standing"`, not `_airborne`) on a spike cell dies with `died:spikes`, sprung or not, at any hearts, by any route. Airborne passage survives because a flipping rival keeps its take-off cell until it lands. Guards are never tested (immune). Guards spring spikes: `Duel._guard_near_cells` adds the three cells around every standing guard to the springing set in `Duel.tick`. A knocked-down body is not pushed (`Duel._hit`, #259). Legal moves onto spikes stay legal and executable. `pop/engine.py`, `Game` and single-player R-C13 are untouched.
2. **Spawn legality.** `evaluation/e1_variants.py::rules_ok` now rejects a start on a spike cell. `spec.parse_start` already refuses one, so scenario files could not contain one (also checked: none of `evaluation/scenarios/*.json` does).
3. **PT-6b, Option C (#268).** New `agents/spike_aware.py`: `SpikeAwareFieldView(FieldView)` predicts a careful step or a climb onto a spike cell as `dead`. A mixin swaps the planning view class in `_context` for three executors. Bots: `baseline-4-spk1`, `baseline-disguise-spk1`, `baseline-weapon-spk1` (separate names, `Mode` entries in `agents/modes.py` `EXTRA_RIVALS`, built by `modes.make_controller`). Historical names, sources and planner are unchanged.
4. **LLM prompt.** See "Prompt change" below. It deviates from the brief in one respect, and the reason is listed under Findings.
5. **Tests.** Failing-first commits `a747b1b` (engine) and `e4d992a` (PT-6b). Then the implementation commit `66c3624`, and the existing-test changes under #266 D4 in `911e516`.

## Paths
Changed: `pop/versus.py`, `evaluation/e1_variants.py`, `agents/spike_aware.py` (new), `agents/modes.py`, `agents/model_player.py`, `docs/RULE_SOURCE_MAP.md` (new rows R-V-PT6a to d; one clause added to the R-C13 row), new tests `tests/test_pt6_impl.py`, `tests/test_pt6b_spike_aware.py`, `tests/test_pt6_spikes_qa.py` (from 0294fd1, edited), and 16 existing test files listed in the table below.
Not touched (checked with `git diff --stat 254aab7..HEAD`: empty): `agents/baseline.py`, `agents/macros.py`, `agents/versus_baseline.py`, `agents/disguise_baseline.py`, `agents/weapon_baseline.py`, `agents/rl/**`, `tools/rl/**`, `pop/situations.py`, `pop/engine.py`, `docs/EVALUATION_SUITE.md`.

## Prompt change (old text recorded)
`agents/model_player.py` `SYSTEM_PROMPT` is pinned by hash in the frozen midterm suite (`tests/test_frozen_suite.py::test_model_system_prompt_unchanged`), and it is true of the midterm's single-player rules. It is unchanged and stays the default. `build_system_prompt(rules="versus")` and `ModelPlayer(..., rules="versus")` swap exactly two statements:

| | old (still the default) | new (`rules="versus"`) |
| --- | --- | --- |
| line 40 | `- STEP_LEFT / STEP_RIGHT: careful step one block. Never walks off an edge, never triggers death by spikes.` | `- STEP_LEFT / STEP_RIGHT: careful step one block. Never walks off an edge. Stepping onto spikes kills, like a run.` |
| line 48 | `Landing on spikes from a jump or a fall kills. Falls:` | `In a duel, standing on a spike cell kills you at once, sprung or not, by any route: a run, a careful step, a climb, a landing, a fall or a push from a hit. Only passing over spikes in the air (a jump) is safe; guards are not hurt by them. Falls:` |

No `--live` call was made. The model player is not wired into any duel path in the repository (`tests/test_t22_modes.py` asserts it is not shipped), so nothing selects `rules="versus"` yet.

## Acceptance criteria -> evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Any grounded rival on a spike cell dies by any route, sprung or not, any hearts; airborne survives | Yes | `tests/test_pt6_impl.py` (walk, run, step at timers 0/7/15, both seats; climb; placed; standing when a tile turns to spikes; recoil; flip over each of the six spike cells both ways); `tests/test_pt6_spikes_qa.py` |
| 2 | Guards immune and spring spikes; downed body not pushed | Yes | `test_a_guard_springs_the_spikes_beside_it_and_walks_over_them_unharmed`, `test_a_knocked_down_body_is_not_pushed_onto_spikes` |
| 3 | Legal but dangerous moves stay legal and executable | Yes | the engine tests above submit them through `step` and they are accepted; `legal_actions` reads no tile |
| 4 | Spawn legality, `rules_ok` | Yes | `test_no_start_may_place_a_rival_on_a_spike_cell`, `test_every_committed_scenario_start_is_off_the_spikes` |
| 5 | RULE_SOURCE_MAP rows | Yes | R-V-PT6a to d (placeholder ids, to be assigned at merge) |
| 6 | PT-6b new files only, versioned bots, behaviour limited to the spike assumption | Yes | `agents/spike_aware.py`; `test_everything_else_is_predicted_as_before` (every prediction that differs is a `dead` for STEP or UP); `test_without_spikes_in_play_the_new_bots_play_exactly_like_the_historical_ones` (identical input traces in the spike-free Undercroft, three bots) |
| 7 | Locked files unchanged; historical bots byte-identical | Yes | empty diff above; existing byte pins pass |
| 8 | LLM instructions corrected, old text recorded | Partly | table above; default text kept because of the frozen hash |
| 9 | TR-2 planner identity test | Yes | `test_tr2_planner_outputs_are_identical_to_the_historical_planner` pins a sha256 of every (pose, action) prediction and of the cheapest path to each room edge over all six rooms; measured on the unmodified planner before PT-6b. `test_tr2_still_runs_the_stock_executor_and_view`, `test_the_locked_files_and_tr2_modules_do_not_import_the_spike_aware_module` |
| 10 | Register new names where controllers are selected | Partly | `agents/modes.py` done. `evaluation/controllers.py::make_scripted` not changed (see Findings) |
| 11 | Existing-test changes per #266 D4, old to new documented | Yes | table below |
| 12 | B5 thresholds not lowered; which still fail and why | Yes | list below |
| 13 | Full suite once, real line | Yes | below |

## Changed existing assertions (old -> new)
| Test | Old | New | Why |
| --- | --- | --- | --- |
| `test_pt6_spikes_qa.py` (the QA file, brought from 0294fd1) | careful step safe and the rival stands there; a run off a spike cell is safe; hit push onto sprung spikes leaves the defender alive at hp 2; `test_a_defender_pushed_onto_sprung_spikes_is_impaled` strict xfail; same-seed route used the careful step | careful step kills on the arrival frame; a rival placed on spikes dies on frame 1; the push kills; xfail marker removed; route reduced to the (now lethal) careful step | #258, #259, #264.1 |
| `test_t44_qa.py`, `test_t44c1_qa.py` `VERSUS_REPIN` | `9f13b87` | `66c3624` (history kept in the comment: f1b3c13, 9f13b87) | B1; `pop/versus.py` changed |
| `test_M3_qa_equivalence.py` `GOLDEN` (4 digests); `test_M3_diagnostics.py` `GOLDEN_TRAIN`, `GOLDEN_ALL`; `test_M3F_followups.py` reads the first | aa2c0dd / 9f13b87 digests | regenerated at 66c3624; old values kept in comments | B2 |
| `test_t43_baseline_disguise.py`, `test_t44_baseline_weapon.py`, `test_TR2I_lurk.py` | `BASELINE4_TRACES`, `DISGUISE_TRACES`, `B4_GOLDEN` | new `*_PT6` dicts used by the tests; the old dicts stay in the files | B3 |
| `test_t43_evidence.py::test_committed_episodes_replay_exactly` | replays committed episodes | skipped as valid only under the pre-PT-6 rules (precedent `test_t44_evidence`); evidence files not touched | B4 |
| `test_gate_t19_qa_probes.py::test_jump_then_direction_ends_where_the_plain_jump_does_in_every_cell` | enumerates every bottom-row cell incl. spikes | skips spike cells | B7 (#266 D4) |
| `test_rl_policy.py`, `test_gate_w3_qa_T07_rl.py` | 6 seeded duels, bar 150 observations | 12 seeded duels, same bar | B6 (90 collected before) |
| `test_gate_w3_eval_T07_probes.py` | 1 duel, bar > 50 timed decisions | 6 seeded duels, same bars | B6 (15 before) |
| `test_rl_train.py::test_rollout_is_deterministic_for_a_seed` | `TUNING_STARTS[0]` (ends after 5 decisions) | `TUNING_STARTS[2]`, same bar `> 5` | B6 |
| `test_t20_qa_refused_mirror.py` (baseline seeds 4 and 5) | one match, bar 200 asked, 20 refused | pool of 4 seeded matches per case, same bars | B6 |
| `test_M3_qa_metrics.py::test_real_episode_probe...` | `TRAIN_STARTS[0]` expects `aborted` | `TRAIN_STARTS[13]`, still cut at max_frames | B6 |
| `test_eval_int_i_parity.py::test_empty_legal_decision_ticks...` | counted over the 8 tuning games | falls back to `TRAIN_STARTS[13]` when those are 0; matrix and bar unchanged | B6 |

`test_baseline.py::test_planner_never_runs_onto_spikes` left as is (Option C leaves the historical planner unchanged). `test_gate_t01_qa_disguise.py` (the other two B7 tests) did not fail on this implementation, so I did not touch them.

## Tests run
```
uv run --all-extras pytest -q -p no:cacheprovider -rf        (once on 911e516; an earlier run on 66c3624 gave 62 failed, which led to the test changes above)
26 failed, 3999 passed, 35 skipped, 12 xfailed, 10 warnings in 726.63s (0:12:06)
```
The 26 failures are all existing tests of the historical baseline-4, baseline-disguise and baseline-weapon (group B5). The smoke-training wall-clock test passed this time (not the #263 environmental failure). One skip is the new B4 skip.

Scope: `git diff --name-only 254aab7..HEAD` lists only the paths in "Paths".

## Findings
**B5, still failing, not changed (#266 D4: "try the bot corrections first, any still failing return to Saad").** All 26 are on the historical bots, which Option C leaves unchanged by design.
- `test_versus_baseline.py` (9 ids): win-rate bars on tuning, held-out and lower starts, `reaches_rooms_4_and_5_and_gets_a_uniform`, `lone_guard[4,5]`. `test_gate_t05_*` (11 ids): beats random, does not lose to a wait controller by fighting a guard (4), pure function over a duel, never needs a fallback, default start vs wait, random sweep, `survives_a_guard_room_start[4,5]`. Reason: the historical bot dies on a careful step onto spikes, or is pushed onto them by a guard or the other rival (#264.1), or two of the fixture starts are on a spike cell (`lone_guard[5]`, `survives_a_guard_room_start[5]` start at room 5 row 2 col 3).
- `test_t44c1_qa.py::test_stuck_runs_full_duration_no_endless_sweep[V7-5-A-b4]` and `test_t44c1_recovery.py::test_seat_regains_its_sword_after_a_throw[F5La-A-standin, V7-5-A-b4]`: the historical weapon baseline dies early (armed 5 frames against a bound of 30).
- `test_t43_qa.py::test_same_seed_twice_is_identical_and_seat_swap_mirrors_outcome[B2-b, B2-c, F5-b]`: the subject now loses (`won:B`) and its seat-swapped twin wins (`won:A`), which is the correct mirror. The assertion can only map `A` to `B` (`"won:B".replace("A","B")` stays `won:B`), so it holds only when the subject wins. This is a pre-existing weakness of the assertion exposed by the new outcomes, not a rule contradiction. I did not change it.
- Evidence for Saad's D4 choice. In a scratch run (not committed, `make_baseline` swapped for the spike-aware factory in the four B5 test modules) 11 of the 20 ids that fail with baseline-4 still fail with `baseline-4-spk1`. So the spike-aware correction removes about half; the rest come from guard pushes (#264.1), starts on a spike cell, and strategy that does not suit the new rules. I would not read it as a measurement of bot quality: it patches name references and I did not check that every reference was patched.

**[major] The brief's LLM-prompt instruction conflicts with the frozen suite.** `build_system_prompt()` is hash-pinned in `tests/test_frozen_suite.py` and describes the midterm single-player rule, where a careful step is safe. Editing it in place needs Saad's approval to change that frozen test. I added a versus variant instead and left the default. If Saad wants the default changed, the pin must change with his explicit approval.

**[minor] `evaluation/controllers.py::make_scripted("baseline-4-spk1")` would silently return the historical baseline-4 under the new name** (its fallback is `make_baseline(name)`). I did not edit that file (not in this brief's write set, and `SPECIALISTS` is pinned by `test_e1_i_h7.py`). Whoever wires the revised bots into the evaluation harness (ML Agent or Evaluation Specialist) should add the branch and, for H7, keep `check_h7_opponent` as is (it already refuses every name except `versus-baseline`).

**[minor] Guard-push test fixture.** `tests/test_pt6_impl.py` has no test that a guard hit pushes a rival onto spikes, because guard combat is PT-7's. The engine path is the same `Duel._hit`; the Barracks guard did push a drawing baseline onto the spike at (4,2,6) in my scratch runs. Not asserted in a test.

**[minor] `VERSUS_REPIN = "66c3624"`.** The two byte pins read `pop/versus.py` from that commit. If the orchestrator rebases or squashes this branch the pin must be updated to the surviving sha (same property as the PT-5 `9f13b87` pin).

Unverified: that no other code path puts a rival on a spike cell mid-air and leaves `_airborne` true when it lands (the existing flip, dive-kick and fall tests pass, including a kick that lands on spikes); the route BFS of #260 is covered by flipping over each spike cell in both directions, not by a full graph search; the web build was not run.

## Known limitations
- Bots were not measured for quality; no H7, no retraining, no `--live`.
- The R-V-PT6 row ids are placeholders.
- `docs/final/GDD.md` and the PT-9 panel text still say careful steps are safe (PT-9 sync owns it; `tests/test_pt9_help_panel.py` still passes with the old text).
- The model player is not wired to a duel, so `rules="versus"` has no caller yet.

## Unresolved findings
The 26 B5 failures above; the frozen-prompt conflict; the `make_scripted` registration gap.

## Requested next action
QA: review `task/PT-6-impl` at 911e516 (Gate 1). Re-derive the B5 list independently (`uv run --all-extras pytest -q -p no:cacheprovider tests/test_versus_baseline.py tests/test_gate_t05_*.py tests/test_t43_qa.py tests/test_t44c1_qa.py tests/test_t44c1_recovery.py`). Evaluation Specialist: Gate 2 applies (the knowledge boundary is untouched, but this changes the dynamics TR-2 plays in and adds scripted opponents). Orchestrator: take the B5 list, the frozen-prompt question and the `make_scripted` gap to Saad.

Commit to review: 911e516 on task/PT-6-impl
What changed: grounded rivals die on any spike cell in the duel by any route; guards are immune and spring spikes; a downed body is not pushed; spike starts are rejected; three new `-spk1` scripted bots plan around careful-step and climb spikes without touching the locked planner or TR-2; a versus LLM prompt variant; existing tests re-pinned or enlarged per #266 D4.
How to check it: `uv run --all-extras pytest -q -p no:cacheprovider tests/test_pt6_impl.py tests/test_pt6_spikes_qa.py tests/test_pt6b_spike_aware.py`; locked-file check `git diff --stat 254aab7..HEAD -- agents/baseline.py agents/macros.py agents/versus_baseline.py agents/rl` (empty); full suite as above.
What I am unsure about: whether the end-of-tick check misses a route in which a rival is grounded on a spike cell with `_airborne` left true; whether Saad wants the default LLM prompt changed (needs the frozen pin); the B5 policy.
Touches the knowledge boundary or AI seat: no for observation, legal actions and contract (unchanged, tested). Yes for dynamics TR-2 plays in, so Gate 2 applies.

## Student decision required
1. The 26 competence tests of the historical bots (D4 B5): re-derive thresholds on the revised bots, switch those tests to the `-spk1` bots, or accept them as historical-only and skip them.
2. Whether the default `build_system_prompt()` (frozen-suite hash) should change, or the versus variant is enough.

## r2 (PT-6-impl-r2, decisions #268, #270, #271)
Consumed: bac7ea0 and this report.

1. **26 historical-bot tests**: each test and bar is byte-unchanged. A node-id list in `tests/conftest.py` (`PRE_PT6_HISTORY`) skips them with "valid only under the pre-PT-6 spike rules (historical bot, #270, precedent #228); last held at engine 254aab7" plus a per-id reason (`pre_pt6_reason`). Reasons: the historical bots step onto, or are pushed onto, spikes that now kill (win-rate, no-fallback and no-death bars; most ids); two starts are on a spike cell (`lone_guard[5]`, `survives_a_guard_room_start[5]`); `test_t43_qa` mirror assertion only maps A to B, so it holds only when the subject wins (3 ids); the weapon bot dies before 30 armed frames (3 ids, t44c1). Reproduce at the historical commit: `uv run python tests/run_pre_pt6_history.py` (detached worktree at 254aab7). I ran it: **26 passed in 16.04s** at 254aab7.
2. **Versus prompt**: only `evaluate.make_player` builds the LLM player (midterm `evaluate.py`, `audit.py`, and `play.py --watch`, which is S1-S3 single-player). I added `rules="midterm"` to `make_player` and `start_watch`, forwarded to `ModelPlayer`; the default is the frozen prompt. No pop, web, server, evaluation or agents module builds it; an AST test fails if one does without `rules="versus"`. Unverified: no versus caller exists yet, so nothing passes `rules="versus"` in a duel; whoever wires one must.
3. **make_scripted**: resolves the three `*-spk1` names through `agents.spike_aware.FACTORIES` (a test patches the factory and proves it is called); historical names unchanged; unknown names raise `ValueError` (before, any name fell back to `make_baseline(name)`). `SPECIALISTS` unchanged. `describe()` now writes `name`, `version` (`spk1`) and `bot_module` (`agents.spike_aware`) into evaluation rows; historical bots keep the source-hash version and `bot_module: None`.
4. **#271 counterparts**: `tests/test_pt6_spk1_counterparts.py` has 26 pending-bar `xfail(run=False)` tests, one per id. The same test runs with the spike-aware bots via `POP_SPK1_COUNTERPART=1 uv run pytest <historical id>` (conftest swaps the bot factories). I did not measure them and claim no bar (final re-measurement, #270).
5. `pop/versus.py` unchanged, so `VERSUS_REPIN` unchanged.

Per-id list (all 26, skipped):

| node id |
| --- |
| `tests/test_versus_baseline.py::test_baseline_beats_wait_and_random_in_most_duels_on_tuning_starts[WaitController]` |
| `tests/test_versus_baseline.py::test_baseline_beats_wait_and_random_in_most_duels_on_tuning_starts[RandomController]` |
| `tests/test_versus_baseline.py::test_baseline_beats_wait_and_random_in_most_duels_on_held_out_starts[WaitController]` |
| `tests/test_versus_baseline.py::test_baseline_beats_wait_and_random_in_most_duels_on_held_out_starts[RandomController]` |
| `tests/test_versus_baseline.py::test_from_the_default_start_the_baseline_reaches_rooms_4_and_5_and_gets_a_uniform` |
| `tests/test_versus_baseline.py::test_the_baseline_does_not_die_to_a_lone_guard_from_a_guard_room_start[4]` |
| `tests/test_versus_baseline.py::test_the_baseline_does_not_die_to_a_lone_guard_from_a_guard_room_start[5]` |
| `tests/test_versus_baseline.py::test_baseline_beats_wait_and_random_on_lower_tuning_starts[WaitController]` |
| `tests/test_versus_baseline.py::test_baseline_beats_wait_and_random_on_lower_tuning_starts[RandomController]` |
| `tests/test_gate_t05_eval_baseline.py::test_gate_t05_eval_baseline_survives_a_guard_room_start[4]` |
| `tests/test_gate_t05_eval_baseline.py::test_gate_t05_eval_baseline_survives_a_guard_room_start[5]` |
| `tests/test_gate_t05_fix1_qa_probes.py::test_qa_fix1_independent_random_start_sweep_beats_the_opponent[WaitController]` |
| `tests/test_gate_t05_fix1_qa_probes.py::test_qa_fix1_default_start_vs_wait` |
| `tests/test_gate_t05_qa_probes.py::test_qa_baseline_never_needs_a_fallback_over_randomised_duels_in_every_room` |
| `tests/test_gate_t05_qa_probes.py::test_qa_baseline_is_a_pure_function_of_its_observation_stream_over_a_full_duel[2-WaitController-starts1]` |
| `tests/test_gate_t05_qa_probes.py::test_qa_baseline_beats_random_in_most_duels_from_both_seats_and_swapped_starts` |
| `tests/test_gate_t05_qa_probes.py::test_qa_baseline_does_not_lose_to_a_wait_controller_by_fighting_a_guard[4-mine0-theirs0-False]` |
| `tests/test_gate_t05_qa_probes.py::test_qa_baseline_does_not_lose_to_a_wait_controller_by_fighting_a_guard[14-mine1-theirs1-False]` |
| `tests/test_gate_t05_qa_probes.py::test_qa_baseline_does_not_lose_to_a_wait_controller_by_fighting_a_guard[16-mine2-theirs2-False]` |
| `tests/test_gate_t05_qa_probes.py::test_qa_baseline_does_not_lose_to_a_wait_controller_by_fighting_a_guard[22-mine3-theirs3-False]` |
| `tests/test_t43_qa.py::test_same_seed_twice_is_identical_and_seat_swap_mirrors_outcome[B2-b]` |
| `tests/test_t43_qa.py::test_same_seed_twice_is_identical_and_seat_swap_mirrors_outcome[B2-c]` |
| `tests/test_t43_qa.py::test_same_seed_twice_is_identical_and_seat_swap_mirrors_outcome[F5-b]` |
| `tests/test_t44c1_qa.py::test_stuck_runs_full_duration_no_endless_sweep[V7-5-A-b4]` |
| `tests/test_t44c1_recovery.py::test_seat_regains_its_sword_after_a_throw[F5La-A-standin]` |
| `tests/test_t44c1_recovery.py::test_seat_regains_its_sword_after_a_throw[V7-5-A-b4]` |

### r2 full suite (once, clean committed tree)
```
uv run --all-extras pytest -q -p no:cacheprovider -rf
4015 passed, 61 skipped, 38 xfailed, 10 warnings in 636.82s (0:10:36)
```
Passed 4015, failed 0, skipped 61 (35 earlier + the 26 history ids), xfailed 38 (12 earlier + 26 pending counterparts), excluded 0. Skips and xfails are not passes. Two earlier r2 runs were stopped by me before finishing and are not counted.
