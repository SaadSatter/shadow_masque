---
handoff_id: HO-PT-47-INV-tech-lead
task_id: PT-47-INV
date: 2026-12-07 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-47-INV.md@241b3e9 (with the #265 amendment); PROPOSAL-PT-4-7.md@241b3e9; DECISIONS-2026-11-28.md rows #247 to #265@241b3e9; reports/PT-7-RR-rules-reviewer.md@241b3e9; reports/PT-6R-RR-rules-reviewer.md@241b3e9; gate/PT-5-qa reports/PT-5-qa-defects.md@6938f37
source_branch: task/PT-47-INV-r2
source_commit: e9eb09ca3eddad084cbc564e59c5c7d8a63e719c (planning only: no production, test or doc edit; this report is the only file added)
reviewed_commit: n/a
verdict: n/a
scope: final implementation order, affected-test inventory, new tests per task, dependencies, effort, ML implications and open decisions for PT-4, PT-5, PT-6 (+6b), PT-7 and the PT-9 sync, toward a stable RC4
next_action: orchestrator takes sections 1, 5 and 7 to Saad for the approval #264 requires before any implementation; QA may re-derive section 5 independently with the method in section 8
student_decision_required: yes (section 7: D1, D3, D4; D2 optional)
---

# PT-47-INV: tech-lead report (order, affected-test inventory, plan)

Status: done. Planning only. No `pop/`, `agents/`, `tests/` or `docs/` file was changed in git. Every rule variant used for the inventory lived in scratch copies or as an uncommitted edit that I reverted (the worktree is clean apart from this report). No paid call, no training, no H7, no push to a shared branch.

Two things about the setup. (1) `task/PT-47-INV` is checked out by a stale worktree (agent-a67e856d2b6f25bc7, at 9b551c8, without the INT-89 fix), so I could not use it. I worked on `task/PT-47-INV-r2`, cut from e9eb09c (= experiment/scroll 9b551c8 plus `fix/INT-89-c1`), as the dispatch asked. (2) The dispatch names the report `PT-47-INV.md`; the brief and the procedure name `PT-47-INV-tech-lead.md`. I used the latter.

## Summary

1. **Order.** PT-5, then PT-6 together with PT-6b, then PT-7 (part 1: a, b, d, e; part 2: guards), with PT-4 in parallel from the start, then the PT-9 sync, then one re-measurement. PT-6b is not optional: without a corrected planner 14 more existing tests fail and the scripted opponent suicides on careful steps (section 5, group B5).
2. **Inventory.** 3,970 existing tests on e9eb09c. Under the combined scratch rules 50 test functions (75 parameter ids) fail, plus 3 artifacts of my method (they refuse a dirty tree) and the one environmental failure that already fails at base. Only 9 functions directly contradict an approved rule (groups A and B7). 41 do not (they pin hashes, byte-identity, win rates, game lengths or incidental fixtures). By #264 item 6 I may not change those without Saad, and three groups cannot be fixed any other way (byte pins, baseline outcome hashes, competence thresholds). That is the main decision (D4, D1).
3. **Frozen midterm tests.** 84 tests in `tests/test_rules.py`, `tests/test_frozen_suite.py`, `tests/test_situations.py`, `tests/test_level1*.py` never reach a changed code path and none failed. `pop/situations.py` is untouched. Keep it so: implement PT-5 and PT-6 in `Rival`/`Duel` only, never in `Game`.
4. **Decisions that genuinely need Saad** (section 7): D1 how to update the baselines without changing TR-2 and without breaking the byte pins; D3 thrown sword from the last column; D4 how to treat failing tests that do not contradict a rule; D2 (optional) whether guard combat must be in RC4.
5. **Schedule.** About 37 author-hours on the critical path, about 4 working days with QA overlapping. PT-7 part 2 (guards) is the risk. All estimates are mine, not measured.

## 1. Final task order (rules from #247 to #264)

Base for every branch: B0 = `fix/INT-89-c1` e9eb09c. PT-9 is already in B0, so the "PT-9 sync" is a text-and-test change only. Branches merge, in the order below, into one integration branch `int/RC4` cut from B0. Nothing reaches `main` without Saad. Each task: failing tests committed first (AGENTS.md), RULE_SOURCE_MAP rows, implementation, full suite, QA, Gate 2 where AI-visible dynamics change, then Gate 3.

| # | Task | Owner | Branch | Rule (decisions) | Depends on |
| --- | --- | --- | --- | --- | --- |
| 0 | Test import | orchestrator | none | Put the QA strict-xfail files on the branches that own them: `tests/test_qa_pt5_gate_crossing.py` (gate/PT-5-qa), `tests/test_pt6_spikes_qa.py` (gate/PT-6-qa), `tests/test_pt4_throw_qa.py` (gate/PT-4-qa), `tests/test_pt7_knockdown_proposal.py` (task/PT-7-TL). None is on B0. | none |
| 1 | PT-5 gate cut-off | Bug Fix | `fix/PT-5` | #249 | B0 |
| 2 | PT-6 revised spikes + PT-6b baselines and LLM prompt | Tech Lead | `task/PT-6` | #249, #258, #259, #262, #264.1 | PT-5 merged (same function `Rival._enter`); D1 answered |
| 3 | PT-4 sword crosses rooms | Tech Lead | `task/PT-4` | #249 | B0 (independent); D3 answered |
| 4 | PT-7 part 1: a, b, d, e | Tech Lead | `task/PT-7` | #248, #250, #251, #254.5, #254.6, #259, #264.1, #264.4 | PT-6 |
| 5 | PT-7 part 2: guards (c) | Tech Lead | `task/PT-7` | #251, #254.1 to .4 and .7, #264.1, #264.3, #264.5 | part 1, PT-6 |
| 6 | PT-9 sync | Tech Lead | `task/PT-9-sync` | #258, #262 | PT-4 to PT-7 accepted |
| 7 | Re-measurement | ML Agent + Evaluation Specialist | `ml/RC4-remeasure` | #262, #264.7 | one integrated commit with everything above |

PT-6 and PT-6b ship together (one PR): PT-6b is what makes the baseline-dependent tests pass again after PT-6. PT-7 part 1 comes before part 2 because guards reuse the protected-hit rule.

## 2. Per task: files, rows, new tests

Row ids are tentative: the map ends at R-V48 on B0. Assign them in merge order (the reviewers noted a clash between the PT-7 proposal's R-V49 and others).

### PT-5 (R-V49)
- Rule: a run, careful step or flip whose path crosses a gate that bars after planning ends on the last open cell before it, no damage. Every intermediate frame is checked (a gate that bars on frame k and rises before landing still cuts the move). Climb and push use the same test.
- Files: `pop/versus.py` only (a `Rival._enter` override plus a per-frame record of the first barred cell on the path in `Rival._tick`). Not `pop/engine.py`: single-player R-C28 is midterm behaviour.
- Rows: new R-V49 (`design`, #249; rejected: kill, push back to the start, allow the crossing); notes under R-V22 and R-C28 ("single-player unchanged").
- New tests: un-xfail the 4 strict xfails in `tests/test_qa_pt5_gate_crossing.py` (my scratch variant makes all four pass, so they do test the rule); add careful step, climb, and recoil into a closing gate; a gate that bars on one frame only; a flip across a gate that stays open; no damage and the named effect; both seats; determinism replay; leak test (the cut shows only through the seat's own position).

### PT-6 and PT-6b (R-V50 to R-V52)
- Rule (duel only): a rival standing on a spike cell dies (`died:spikes`), sprung or not, by any route (run, walk, careful step, landing, fall, climb, push, recoil, standing when they spring). Airborne passage survives. Guards are immune and spring spikes. A hit's push onto spikes kills at any hearts (#264.1, guard hits included). Single-player R-C13 unchanged.
- Files: `pop/versus.py` (`Rival._enter`, `Duel._push`/`_push_back`, an end-of-tick occupancy check before `_check_end`, guards added to the `near` set in `Duel.tick`). PT-6b: `agents/baseline.py:164` (`how in ("run","jump")`), `agents/model_player.py:39 to 48` (prompt says a careful step never triggers spikes), and see D1. Not `pop/engine.py`, `pop/mechanics.py`.
- Rows: R-V50 rival lethality, R-V51 guards immune (intentional disguise clue, #262), R-V52 guards spring spikes; notes under R-C13, R-C15, R-D19, R-V01, R-V30. Rejected alternatives: sprung-only lethality; push-only impale (#249 first answer).
- New tests (PT-6R-RR section 6): careful step onto spikes kills (replaces the QA pin that it is safe); walk, run and landing at spike timer 0, mid-retract and sprung; flip, standing jump and dive-kick landing; fall and rig-trap fall; climb onto a spike ledge; standing when they spring (placed, so the per-frame check is proven, not only the arrival hooks); hit push and block recoil onto spikes at full hearts, while invulnerable, while knocked down; a killing hit pushes nobody; jump or flip over spikes survives; guard walking, pushed and downed on spikes lives; guards spring spikes; disguised rival dies; leak test (disguised rival and guard observed alike beside spikes; no new observation key); both on spikes the same frame is `draw:both_died`; determinism; arena route BFS (#260): every required route in rooms 2, 4, 5 stays traversable from both spawns, both directions. PT-6b: planner never plans a careful step onto spikes under the revised setting; the historical behaviour stays reachable by name; the LLM prompt no longer calls a careful step spike-safe (string test, no network). New: spawn legality (no start on a spike cell) for scenario and jitter starts.

### PT-4 (R-V08 amended)
- Rule: a thrown sword continues into the linked room (#249); flight stays filtered by the seat's view and `sees_figure` (R-V44); no observation field is added.
- Files: `pop/versus.py` `_fly_swords` (drop the same-room stop); `release_sword` only if D3 is yes. `pop/display_view.py` and the observation code already filter flight by the seat's view and need no edit.
- Rows: R-V08 amended; note under R-V44.
- New tests: un-xfail `test_a_throw_crossing_a_room_edge_the_screen_shows_keeps_flying`; three cross-room hidden-information tests required by the proposal (a hit on a rival in an unseen room reveals nothing beyond the HUD hearts R-V47 already shows; a sword resting in an unseen room is in neither seat's `swords`; the thrower learns nothing from a refused or stopped flight); throw into a wall or closed gate in the next room; hit on a guard in the next room; determinism. Vertical links are out of scope.

### PT-7 part 1 (a, b, d, e)
- Rule: a knocked-down body (rival or guard) takes no sword damage and no push; a lunge on it is spent; a thrown sword does nothing; no re-knockdown while down; one `rng.randrange(4) == 0` per applied kick or sweep on a rival with a drawn sword, order `cancel`, roll, `drop_sword`, then knockdown; guaranteed kick disarm removed; a downed rival cannot disarm by a queued stance change (#254.6); 9 contact frames documented, counter unchanged (#254.5).
- Files: `pop/versus.py` (`_contacts`, `_sword_meets`, the disarm test), docs.
- Rows: R-V10, R-V11, R-V12 rewritten (`design`, rejected alternatives per PT-7-RR); new R-V53 (shared roll); notes under R-V06 (invulnerability does not stop a kick or sweep), R-V07, R-V18 and R-V25 (a struck disguised rival is revealed: existing, now stated).
- New tests: rewrite the 13 cases in `tests/test_pt7_knockdown_proposal.py` (it encodes the superseded lunge-attempt design; PT-7-RR); lunge, thrown sword and guard stab on a downed rival do nothing (no push, no invulnerability, no disguise change); sweep or kick on a downed body does not refresh the counter; roll draw order (`randrange(4)` then `choice((1, 2))`), sheathed and disguised rivals never draw, blocked kick or sweep never draws, a sweep on a drawn rival now draws, a guard never rolls; replay and determinism; downed armed rival with a queued stance change cannot disarm; leak tests (downed disguised rival and downed guard look alike after lunge, kick and sweep; a failed roll is silent).

### PT-7 part 2 (guards)
- Rule: 2 hearts (#264.3); standing guards take 1 heart per sword hit or thrown sword, pushed away from the attacker whatever they face, 12 frames invulnerable, action and attack cancelled; same knockdown protection; non-disarmable; rig and loose-floor falls still down them at once (#254.1); spike-immune; a guard hit from behind turns and engages (#254.3); a displaced guard stays at a valid reachable cell and resumes its detection and combat, no teleport, no new pathfinding, no endless retry (#264.5); hearts in no observation, trace or `Guard.snapshot`.
- Files: `pop/guards.py`, `pop/versus.py` (`_hit_guard`, `_contacts`, `_sword_meets`, `Duel.snapshot`), `docs/final/VERSUS_SPEC.md`.
- Rows: R-V16 rewritten; new R-V54 (guard hearts and push); notes under R-V08, R-V13/R-V14, R-V30.
- New tests: guard downed at the second hit; push away from the attacker (front and back); invulnerable window; hit mid-lunge cancels it; turn and engage after a hit from behind; pushed outside its post (resumes patrol, never teleports); blocked push cell; trap and fall still down it; thrown sword costs 1 heart; kick and sweep still knock it down with no heart; no heart count in any observation or in `Guard.snapshot` (key-set test plus a value-injection leak test); guard hit pushes a rival onto spikes (#264.1); uniform acquisition now needs two hits (balance-visible).
- Keep hearts out of `Guard.snapshot`: `Duel.snapshot` feeds the digests that many existing tests pin. In my scratch run, excluding `hearts` kept every `final_snapshot_sha256` pin stable; including it would have broken 615 tests that call the snapshot (measured).

### PT-9 sync
- Files: `web/**` help data and panel text; `docs/final/GDD.md` (guard spike immunity as an intended disguise clue, #262); `docs/final/VERSUS_SPEC.md`. Existing tests that change: section 5 (two PT-9 tests pin the "pending" text and the old spike text; they pass today and fail only when the sync lands).
- New tests: each rule sentence in the panel is checked against a named engine test or scripted probe ("verify every instruction against the actual implementation", #258).

## 3. Dependencies, parallel work, effort

Hard dependencies: PT-5 before PT-6 (same function; the spike check must run on the gate-cut cell). PT-6 before PT-7 (push-onto-spike and guard-immunity tests). PT-7 part 1 before part 2. PT-9 sync after all four rule tasks. Re-measurement after everything, on one commit. Step 0 before PT-5, 4, 6, 7. D1 before PT-6b, D3 before PT-4.

Safe in parallel: PT-5 with PT-4 (`_enter` vs `_fly_swords`); PT-6b's `agents/*.py` work with PT-6 engine work (disjoint files); test-first work for PT-6 and PT-7 (new files only) with PT-5; drafting the PT-9 panel text; QA of one task with development of the next if the next branch is cut from the merged previous one.

Not safe in parallel: PT-5 with PT-6; PT-6 with PT-7 part 1 (`Duel._push` and `_contacts` regions, test dependencies); PT-7 parts 1 and 2; any two tasks editing `docs/RULE_SOURCE_MAP.md` rows at once (assign ids at merge).

Effort (my estimates; one full suite costs about 45 minutes on this loaded machine, measured 44 min 54 s, and about 9 minutes when the machine was quiet):

| Item | Author | QA + Gate 2 |
| --- | --- | --- |
| Step 0 | 15 min | none |
| PT-5 | 2 to 3 h | 1.5 h |
| PT-6 + PT-6b | 6 to 8 h | 3 h + Gate 2 |
| PT-4 | 2 h | 1 h + Gate 2 |
| PT-7 part 1 | 4 to 6 h | 2 h + Gate 2 |
| PT-7 part 2 | 8 to 12 h | 3 h + Gate 2 |
| PT-9 sync | 2 h | 1 h |
| Re-measurement | 4 to 8 h machine time | Gate 2 |

Critical path: PT-5 (3) → PT-6/6b (8) → PT-7 part 1 (6) → PT-7 part 2 (12) → PT-9 (2) → re-measurement (8) is about 39 author-hours plus roughly 10 hours of QA that cannot overlap. With QA overlapping the next author's work, about 4 working days, leaving a day of slack in the week to G4. PT-4 and the PT-6b agent-file work sit off the critical path.

## 4. ML and evaluation implications

Numbers come from existing scratch reports on engine 4568dbf (PT-6R-ML, PT-7-ML, PT-456-eval), development starts only, and are not results. I re-measured nothing for this section.

| Item | Effect on TR-2, TR-1, baselines | Action |
| --- | --- | --- |
| PT-5 | TR-2 exploited gate crossing at V7-1/B (60 of 60). Its evidence there will not hold. | re-measure; no retraining |
| PT-6 | Games with a spike death 0.002 to 0.68 per game (TR-2 problem block); mean length 680 to 235 frames; TR-2 problem block 461W/19L to 385W/95L; the scripted opponent dies by careful step in 240 of 480 games because its planner treats a step as safe. Starts that change: V7-5, V7-1, p02f, p04l, p11f. | PT-6b required |
| PT-4 | weapon baseline only | re-measure |
| PT-7 | TR-2 dealt 69% of hearts on downed rivals (86% of games). PT-7 alone: 532/10/10 to about 331/43/178 (3 hearts). Baseline-4 guard uniform 22 to 8 (2 hearts). | re-measure; D2 |
| Draw order | Every duel with a kick or sweep on a drawn rival shifts its RNG stream. Recorded traces with such a kick or sweep will not replay (extends #232). | mark pre-PT evidence like the R-V22a precedent |
| Contract | No new observation key, legal-action key or macro. `agents/rl/**`, the encoder and `tools/rl/**` untouched. CQ-1 not engaged. | none |

Findings from building the inventory that the earlier reports did not have:
1. **The planner is shared.** `agents/baseline.py` `RoomView._enter` is inherited by `agents/macros.py` `FieldView`, which TR-2's macro layer (`agents/modes.py:122`) and every scripted baseline use. Fixing the careful-step assumption for the baselines also changes how TR-2's macros expand. #262 limits the update to baselines and the LLM prompt; #264.2 says add no hardcoded movement restriction and re-evaluate the unchanged policy. They cannot both hold without a switch (D1).
2. **Byte pins protect history.** `agents/baseline.py`, `agents/macros.py`, `agents/versus_baseline.py` and `pop/versus.py` are pinned by sha256 or by git comparison in `test_t43_baseline_disguise`, `test_t44_baseline_weapon`, `test_t44_qa`, `test_t44c1_qa`. This is the existing mechanism for "preserve the historical baselines" (#262). Any edit trips it by design.
3. **Guard hits push onto spikes (#264.1).** Arena rooms 4 and 5 have a spike cell beside the guard posts. In scratch runs a baseline was hit while drawing (the other rival or the guard; I did not separate the two) and pushed onto the spike (seat B dies at (5,2,3) while drawing, one cell after (5,2,2)). Intended, but it is a new way for every controller to die and it explains most of the "lone guard" competence failures that remain after the planner fix.
4. **Starts on spike cells die on frame 1.** None of the 188 starts in `evaluation/scenarios/*.json` is on a spike cell (checked). `evaluation/e1_variants.py` `rules_ok` does not test the tile, and two test fixtures start a rival at room 5, row 2, col 3 (a spike). Add a spawn-legality check; do not let a start decide a game on frame 1.
5. **Training goldens.** The M3 equivalence digests change under every rule except PT-4 (group B2).
6. **The PT-7 baseline.** With protected downed bodies the weapon baseline keeps sweeping and lunging at a body it cannot hurt (457 and 513 frames in V7-7 and V7-2; `test_no_start_has_a_new_sustained_sweep_loop` fails in the combination). The weapon baseline's "finish the downed target" logic is now dead code and a stall. #262 only authorises spike corrections for baselines; a PT-7 correction needs the same kind of authorisation (D1).
7. **Evidence.** `tests/test_t43_evidence.py` replays committed episodes; they were produced on the old rules. They must stay unchanged and need the "valid only under the pre-PT rules" skip that `test_t44_evidence` already carries for R-V22a (#228).

## 5. Affected-test inventory

### 5.1 What was run
- Baseline on e9eb09c, whole suite, extras installed: `1 failed, 3924 passed, 34 skipped, 12 xfailed, 10 warnings in 2694.63s (0:44:54)`. The one failure is `tests/test_rl_train.py::test_smoke_training_runs_logs_exports_and_loads_back` (74 s against a 60 s wall-clock assert; the environmental failure of #263). It passed in a later run when the machine was quiet.
- Each rule as a scratch variant (section 8), run on every test whose baseline run reached a point where the variant can differ (deterministic engine: a run that never reaches that point cannot change). Then all rules together, plus the planner fix, on the whole suite: `104 failed, 3847 passed, 38 skipped, 18 deselected, 13 xfailed, 10 warnings in 546.52s (0:09:06)`. 18 deselected are parameter ids of `tests/test_gate_t04fix1_eval_probes.py::test_weird_answers_never_crash_and_never_reach_step` whose ids change from run to run; the test passes in the baseline run and only checks controller-answer validation.
- The four QA and proposal test files that are not on B0 were added as untracked copies for the runs and removed afterwards. On unchanged code they give `36 passed, 1 skipped, 13 xfailed`.

Of the 104: 26 ids are in those QA files (section 5.3), 3 are artifacts of my method, 75 are existing B0 tests (50 functions).

### 5.2 Existing tests (B0): by group
Untouchable (frozen midterm): `tests/test_rules.py`, `tests/test_frozen_suite.py`, `tests/test_situations.py`, `tests/test_level1*.py` (84 tests): none reached a changed path, none failed. Do not edit them or `pop/situations.py`.

**A. Directly contradict an approved rule: must change (6 functions).**

| Test | What it asserts now | Rule | Change |
| --- | --- | --- | --- |
| `tests/test_swordplay.py::test_knocked_down_cannot_act_and_a_lunge_always_hits` | hp 2 after a lunge on a knocked-down B | #248, #250, #259, #264.1 (R-V12) | hp stays 3, no push; the posture and legal-list asserts stay |
| `tests/test_swordplay.py::test_dive_kick_disarms_and_knocks_down_without_a_heart` | `armed is False` after a dive kick | #251, #264.4 (R-V10) | disarm follows the seeded 25% roll; knockdown and no heart stay |
| `tests/test_swordplay.py::test_thrown_sword_stops_at_the_room_edge` | the sword rests at col 9 of the same room | #249 (R-V08) | sword continues into the linked room |
| `tests/test_guards.py::test_one_clean_lunge_downs_a_guard_for_good` | one lunge downs a guard | #251, #254, #264.3 (R-V16) | first hit costs 1 heart, second downs it |
| `tests/test_guards.py::test_a_thrown_sword_downs_a_guard` | one thrown sword downs a guard | same | first costs 1 heart |
| `tests/test_baseline.py::test_planner_never_runs_onto_spikes` | last two asserts: a careful step onto spikes is a `Pose` (safe) | #258, #262 (PT-6b) | careful step predicts `dead`; the first asserts stay |

Also direct, fixture level (a rival placed on a spike cell is dead under #259): `tests/test_gate_t19_qa_probes.py::test_jump_then_direction_ends_where_the_plain_jump_does_in_every_cell` (4 ids; sweeps every cell including spike cells), `tests/test_gate_t01_qa_disguise.py::test_exhaustive_standing_disguised_figure_is_guard_shaped_or_suspicious` and `::test_masked_moves_never_move_or_turn_the_figure_unseen` (a step from (5,2,2) onto the spike at col 3 now ends the figure). Change: skip lethal cells in the enumeration. (These three are group B7: 3 functions, 6 ids.) In addition, the `[5]` ids of `tests/test_versus_baseline.py::test_the_baseline_does_not_die_to_a_lone_guard_from_a_guard_room_start` and `tests/test_gate_t05_eval_baseline.py::test_gate_t05_eval_baseline_survives_a_guard_room_start` start a rival at room 5 (row 2, col 3), which is a spike cell. I count those two functions under B5 because their other ids fail for competence reasons too.

Two PT-9 tests pass today and must change when the sync lands, by design of #258: `tests/test_pt9_help_panel.py::test_rules_sections_are_marked_pending_pt6_pt7` (pins the "to be updated once PT-6 and PT-7 are approved" marker) and `::test_spike_text_states_current_engine_behaviour` (pins "careful" as safe). Not run as failures here, because PT-9 text is not a `pop/` change.

**Failing, and do NOT directly contradict a rule. #264 item 6 forbids changing them without Saad (41 functions).**

| Group | Tests | Fails under | Why it fails | Remedy that stays inside #264.6, or the question |
| --- | --- | --- | --- | --- |
| B1 byte and git-base pins (4 fns, 6 ids) | `test_t43_baseline_disguise::test_baseline4_sources_are_byte_identical[agents/baseline.py]`, `test_t44_baseline_weapon::test_existing_baselines_are_byte_identical[agents/baseline.py]`, `test_t44_qa::test_frozen_files_equal_the_base_commit_byte_for_byte[pop/versus.py, agents/baseline.py]`, `test_t44c1_qa::test_untouched_files_equal_the_base_commit[pop/versus.py, agents/baseline.py]` | any edit to `pop/versus.py` (all engine tasks); `agents/baseline.py` (PT-6b) | They assert the file is byte-equal to f1b3c13 / 07a141e / aa2c0dd | Re-pin to the new commit and hash, as for R-V22a (#228). Mechanical; D4 |
| B2 training goldens (6 fns) | `test_M3_qa_equivalence` ×3, `test_M3_diagnostics` ×2, `test_M3F_followups::test_default_stream_and_rows_unchanged_with_every_follow_up_on` | PT-5, PT-6, PT-7a, PT-7c (not PT-4) | Digests of seeded 300-frame training episodes (goldens from aa2c0dd); the episodes cross a gate, a spike or a knockdown | Regenerate the digests with provenance; no rule is asserted. D4 |
| B3 baseline outcome hashes (4 fns, 18 ids) | `test_TR2I_lurk::test_baseline_4_outcome_hashes_unchanged` (6), `test_t43_baseline_disguise::test_baseline4_decisions_are_identical_on_fixed_seeds` (4), `test_t44_baseline_weapon::test_baseline4_decisions_are_identical_on_fixed_seeds` (4) and `::test_baseline_disguise_decisions_are_identical_on_fixed_seeds` (4) | PT-6, PT-7a, PT-7b, PT-7c | `final_snapshot_sha256` and trace digests of fixed-seed baseline games | Re-pin to the new digests, keep the old ones in the test as the historical values. D4 |
| B4 evidence replay (1) | `test_t43_evidence::test_committed_episodes_replay_exactly` | PT-6, PT-7c | committed episodes replay on the current engine | Skip as "valid only under the pre-PT rules" (precedent `test_t44_evidence`, #228). D4 |
| B5 competence and win-rate thresholds (17 fns, 22 ids) | `test_versus_baseline` (win rates on tuning, held-out and lower starts ×6, `reaches_rooms_4_and_5_and_gets_a_uniform`, `lone_guard[4,5]`); `test_gate_t05_qa_probes` (beats random, does not lose to a wait controller ×2, pure function, never needs a fallback); `test_gate_t05_fix1_qa_probes` ×2; `test_gate_t05_fix1_eval_probes` (reads only visible fields over full duels: `draw:time_up`); `test_gate_t05_eval_baseline[4,5]`; `test_t43_baseline_disguise::test_d1_takes_a_uniform_early_in_every_start` and `::test_duels_it_keeps_the_uniform_on_longer_than_baseline4_and_takes_it_as_often`; `test_t44c1_qa` (sustained sweep loop, endless sweep: 457 to 513 frames against a bound of 150); `test_t44c1_recovery::test_seat_regains_its_sword_after_a_throw` | PT-6 (spike deaths of the baseline), PT-7a (it cannot finish a downed target), PT-7c (guard fights), and their combination | The scripted baseline's competence changes under the new rules. Examples: baseline-4 `won:` rate, a uniform taken within 120 frames (`take_frame` is `None`), a sweep loop on a protected body | **Question.** The only fixes are a baseline strategy change (#262 allows spike corrections only, "not general opponent optimization") or lower thresholds (#264.6 forbids). D4 asks Saad to choose; D1 covers the spike part |
| B6 sample size and game length (7 fns, 8 ids) | `test_gate_w3_qa_T07_rl` and `test_rl_policy` (90 observations against 150 required), `test_rl_train::test_rollout_is_deterministic_for_a_seed` (5 > 5), `test_t20_qa_refused_mirror[4,5-baseline]` (69 asked against 200), `test_M3_qa_metrics::test_real_episode_probe...` (`won:A` where it expects `aborted`), `test_eval_int_i_parity::test_empty_legal_decision_ticks...` (0 empty-legal ticks; fails only for PT-6 with PT-7a), `test_gate_w3_eval_T07_probes::...decides_well_inside_one_runner_cadence` | PT-6 (games end earlier), combination | They need a minimum number of observations or of a certain tick, which shorter games no longer provide | Longer or more seeded games in the fixture, same bar; fixture-only; D4 |
| B8 fixture relies on the edge stop (2 fns) | `test_swordplay::test_unarmed_cannot_lunge_throw_or_block_but_picks_a_sword_up`, `test_t19_kneel::test_picking_up_a_sword_kneels_for_all_6_frames` | PT-4 | They throw at col 7 and then stand on col 9 where the sword used to rest. The asserted behaviour (unarmed rival picks a sword up, kneels 6 frames) is unchanged | Fixture-only: throw toward a wall or place the sword. Not a rule contradiction, so Saad's yes needed (D4) |

**Artifacts of my method, not rule effects (3 functions).** `test_eval_suite::test_a_real_heldout_run_is_claimed_once_per_frozen_policy`, `test_qa_T08_probes::test_the_ledger_is_not_bypassed_by_seed_key_scenario_subset_trials_or_seed_base` and `::test_the_ledger_line_is_written_before_the_first_trial` fail on any uncommitted change under `pop/` (they refuse a dirty tree). A no-op edit reproduces it. They should pass once the implementation is committed; check at implementation.

**Indicates a defect, not a rule change.** None found in the engine. Two items look like defects in the scripted baseline under the new rules and are reported above (B5): the weapon baseline stalls on a protected body (PT-7a), and baseline-4 steps onto spikes (PT-6, planner). The unrelated failure is the training smoke test (wall-clock, #263).

### 5.3 QA and proposal tests not on B0 (they arrive with their tasks)
- `tests/test_qa_pt5_gate_crossing.py`: the 4 strict xfails now XPASS (so they fail the strict marker); un-xfail them with PT-5. The 4 control tests keep passing.
- `tests/test_pt4_throw_qa.py`: `test_a_throw_crossing_a_room_edge_the_screen_shows_keeps_flying` XPASSes (un-xfail). Four pins assert the old edge stop and must change with #249: `test_throw_releases_on_the_third_tick_one_cell_ahead_then_two_cells_a_tick`, `test_throw_is_mirrored_for_seat_b_facing_left`, `test_a_throw_within_three_cells_of_the_room_edge_lands_at_the_edge_in_the_release_tick[7-9, 8-9]`.
- `tests/test_pt6_spikes_qa.py` (QA edits): `test_a_defender_pushed_onto_sprung_spikes_is_impaled` XPASSes (un-xfail); pins that contradict #258/#259: `test_careful_step_onto_spikes_is_safe_and_the_rival_can_stand_there` (2 seats), `test_a_run_off_a_spike_cell_is_safe` (2 seats), `test_a_lunge_hit_does_push_the_defender_onto_the_spike_cell_today` (it asserts the survive-the-push outcome), `test_same_seed_same_inputs_same_trace_on_the_spike_routes` (its route includes the careful-step crossing).
- `tests/test_pt7_knockdown_proposal.py`: 5 `test_today_*` pins and 5 `test_proposed_*` cases (the lunge-attempt design that #250 replaced) fail; rewrite to the #250 rule. The disarm-roll case still xfails because the RNG draw order differs from the superseded design.

### 5.4 Failures per rule (existing tests only, scratch variants; ids, not functions)
PT-5: 4 (all B2 goldens). PT-4: 3 (A1, B8 ×2). PT-6 without planner fix: 61; with it: 47. PT-7a: 25. PT-7b: 6 (A1, B2, B3). PT-7c: 23. PT-7d: 0 (no existing test reaches it). All together: 75. The sums do not add up because many tests fail under more than one rule.

## 6. New tests per task
They are listed under each task in section 2. Totals by me: PT-5 about 10, PT-6/6b about 25, PT-4 about 8, PT-7 part 1 about 20, PT-7 part 2 about 18, PT-9 about 6. Each needs a failing-first commit.

## 7. Decisions that genuinely need Saad

- **D1: baselines versus TR-2 versus the byte pins.** #262 approved correcting the baselines' spike assumption and preserving the historical baselines. The planner that holds the assumption is shared with TR-2's macro layer, and the files are byte-pinned. Options: (a) add a planner setting that defaults to the historical behaviour and is switched on only for the scripted baselines and a new revised baseline name; TR-2 and old results are untouched; needs a small edit to the three pinned files and re-pinning their hashes (I recommend this); (b) edit in place, TR-2 changes execution without retraining, which sits badly with #264.2; (c) do not update baselines, so the scripted opponent keeps stepping onto spikes and the re-measurement mostly measures that. Also: may a correction for PT-7 (stop striking a protected body) be made under the same "correction only" authorisation?
- **D3: thrown sword from the last column.** Today a throw from the room's last column drops the sword at the thrower's feet (`release_sword`). Under #249 should it instead fly into the next room? I recommend yes for consistency. Small, but it is a rule.
- **D4: failing tests that do not contradict a rule (#264.6).** Approve by category: re-pin byte pins and outcome hashes (B1, B3), regenerate training digests (B2), skip the evidence replay as pre-PT (B4), fixture-only edits (B6, B8, and the spike-start fixtures in B7). For the competence thresholds (B5, 17 functions) there is no option inside #264.6 and #262: either allow a baseline strategy correction for the new rules or allow the thresholds to be re-derived on the re-measured baseline with the same statistical bar. This blocks the full-suite gate of PT-6 and PT-7, so it is needed before implementation.
- **D2 (optional): is guard combat required in RC4?** It is the largest and riskiest item. I propose to keep it in the plan but last, so that RC4 can ship without it if it slips. That is a schedule and scope choice, not a design change.
- Carried from the proposal, not needed for the build: how the TR-2-V draw-criterion gap affects reading the re-measurement.

## 8. Method, limits and what I did not check
- **Variants.** Source-level patches to copies of the worktree (scratch, outside git), then copied in uncommitted for the runs and reverted with `git checkout`. Each variant is my reading of the rule, not the real implementation: v5 gate cut at landing only (no per-frame record); v6 kills on `_enter`, push and an end-of-tick check, guards spring spikes; v4 removes the same-room stop only; v7a lunge, thrown sword and re-knockdown no-ops; v7b the 25% roll; v7c guards with 2 hearts, push, 12-frame invulnerability, turn (no return-to-post model, hearts left out of `Guard.snapshot`); v7d the stance-change guard. A real implementation can move individual results.
- **Selection.** A plugin recorded, in the baseline run, which tests reach each variant's divergence point; variant runs used only those tests plus the four QA files. Gaps: tests that start subprocesses or read source files are covered only by the final whole-suite run; two attackers striking one body in the same frame are flagged but modelled only roughly.
- **Whole-suite run.** One run with all rules together and the planner fix: 4,002 of 4,020 collected tests ran (18 ids excluded above). Variant attribution for combination-only failures was done with seven combination runs (for example, the sweep-loop stall appears with PT-7a plus PT-7b).
- **Not done.** No retraining, no TR-2 or baseline measurement, no performance claim, no H7. The wall-clock and effort numbers are estimates. Not read in full: the PT-4, PT-5, PT-6 QA reports beyond the defect handoff; `PT-456-ML`, `PT-456-eval`, `PT-7-eval`. I relied on the numbers quoted in the proposal and in PT-6R-ML and PT-7-ML.
- Scratch material is in the session scratchpad (`inv/`): `mkvar.py` (variants), `flagplug.py` (selection), `runvar.sh`, `res_*.txt` (raw results), `group.py` (grouping). It is not committed.

## Tests run
```
.venv/bin/python -m pytest -p no:cacheprovider -p flagplug -rfEs --durations=40 -v   (e9eb09c, unmodified)
1 failed, 3924 passed, 34 skipped, 12 xfailed, 10 warnings in 2694.63s (0:44:54)

all variants together + planner fix, uncommitted, whole suite plus 4 QA files
104 failed, 3847 passed, 38 skipped, 18 deselected, 13 xfailed, 10 warnings in 546.52s (0:09:06)

scope: git diff --name-only e9eb09c..HEAD -> docs/final/orchestration/reports/PT-47-INV-tech-lead.md only
```

## Acceptance criteria → evidence
| # | Criterion (brief and #265) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Final task order with dependencies and branch plan, files touched, rule rows | yes | sections 1, 2 |
| 2 | Complete affected-test inventory, file::test, assertion, decision, must-change or defect | yes, with the limits in section 8 | section 5 |
| 3 | Failing tests that do not directly contradict a rule are flagged | yes | section 5.2 groups B1 to B8 |
| 4 | Frozen midterm tests marked untouchable | yes | section 5.2 |
| 5 | New tests per task | yes | sections 2 and 6 |
| 6 | #265: dependencies, files, ML implications, effort, parallelism, remaining decisions, all of #247 to #264 | yes | sections 1 to 4, 7 |
| 7 | Planning only | yes | no production, test or doc change committed |

## Findings
[major] The baseline-dependent competence tests (group B5) cannot be made to pass inside #262 and #264.6 as written. It needs D1 and D4.
[major] The planner and macro executor are shared between the scripted baselines and TR-2; a baseline-only spike fix is not possible without a switch (D1).
[minor] `evaluation/e1_variants.py` `rules_ok` does not reject a start on a spike cell; the rule makes such a start fatal on frame 1.
[minor] Three held-out and ledger tests refuse a dirty working tree; check them after the implementation is committed.

## Known limitations
Section 8.

## Unresolved findings
D1 to D4 above.

## Requested next action
Orchestrator: present sections 1, 5 and 7 to Saad. After approval, run step 0 and dispatch PT-5 and PT-4 in parallel, then PT-6 with PT-6b. QA (optional): re-derive the section 5.2 table with a different variant implementation, or check that every listed test fails for the stated reason.

Commit to review: not applicable (planning only; the report is the deliverable)
What changed: nothing in the repository except this report
How to check it: section 8 describes how each number was produced; the raw results are in the scratchpad `inv/` directory
What I am unsure about: whether the real PT-5 and PT-7c implementations reproduce my scratch results exactly; the effort estimates; which of the 41 non-contradicting tests Saad will let me change
Touches the knowledge boundary or AI seat: no (planning only). Gate 2 will apply to PT-4, PT-5, PT-6, PT-7 when they are implemented.

## Student decision required
D1, D3, D4 (and optionally D2) in section 7. Not answered here.
