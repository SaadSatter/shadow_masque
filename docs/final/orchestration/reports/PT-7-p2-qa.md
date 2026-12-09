---
handoff_id: HO-PT-7-p2-qa-qa
task_id: PT-7-p2-qa
date: 2026-12-08 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-7-p2-qa.md@978a676 (main); reports/PT-7-p2-impl-tech-lead.md@ee01878 (task/PT-7-p2-impl; code 569169c)
source_branch: gate/PT-7-p2-qa
source_commit: see the branch head (tests commit 9dad3ef; this report is committed after it)
reviewed_commit: ee01878404a5d0bf147f7f33be286181f4bb7210
verdict: REJECT
---

# PT-7-p2-qa: QA report (Gate 1)

Status: done. Verdict REJECT: one major finding, reproduced (QA-PT7p2-1, the #281 "no repetitive attack loops after recovery" criterion is not met). Everything else in the brief is met.

## Work completed
Read the Tech Lead handoff and the engine diff (`pop/guards.py`, `pop/versus.py`; 55 lines). Wrote 27 independent tests plus 8 strict-xfail finding tests (`tests/test_pt7_p2_qa.py`), measured guard attack loops with a read-only harness over every development start (both seats, stand-in and baseline-4, six scripted bots) on the base 8babd41 and on the reviewed commit, ran a mutation check, and ran the full suite once on a clean tree.

## Paths
- `tests/test_pt7_p2_qa.py` (new, mine).
- Harness and TSVs (not committed, scratch): `/private/tmp/claude-501/s/244113509349/scratchpad/qa-pt7p2/{loops.py,inv.py,base.tsv,head.tsv,full.txt}`.
- Scope check: `git diff --name-only 8babd41..ee01878` outside `tests/` and `docs/` is exactly `pop/guards.py` and `pop/versus.py`. `.github/` and `ci/` untouched. Nothing under `agents/`, `render/`, `server/`, `web/`, `play.py`, `pop/observation.py`, `pop/interface.py`.

## Acceptance criteria → evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | 2 hearts; standing hit: 1 heart, turn, push if free, 12 invulnerable frames | yes | TL's tests plus mine: `test_repeated_real_lunges_from_behind...` (real lunges, hearts go 2 -> 1 -> 0, one per hit), `test_the_guard_hit_rule_is_seat_symmetric` (seat B), mutation check below |
| 2 | Blocked push still costs the heart | yes | `test_a_push_into_a_wall_edge_or_gap_is_blocked_but_costs_the_heart` (room edge col 9, wall col 0, gap), `..._closed_gate_...`, `..._never_crosses_a_room_boundary`; TL's guard and rival block tests |
| 3 | Last heart downs; downed guard never hit or pushed again | yes | `test_a_downed_guard_is_never_hit_or_pushed_again_by_any_source` |
| 4 | Knockdown (sweep/kick) also turns; non-disarmable; no heart on knockdown | yes | `test_a_kick_knockdown_from_behind_also_turns_the_guard`, `test_a_sweep_from_the_front_...keeps_facing`, `test_a_hit_guard_is_not_disarmed...` |
| 5 | Rig and loose-floor falls still down; spike immunity, springing unchanged; guard push onto spikes kills a rival | yes | `test_a_guard_in_a_loose_floor_fall_is_down_at_once_with_both_hearts`, `test_a_guard_pushed_onto_spikes_by_a_hit_is_unharmed...`, `test_a_guard_pushes_a_rival_onto_spikes_with_a_real_lunge_and_it_dies`; TL's rig test |
| 6 | #281 no repetitive attack loops after recovery (spk bots, dev starts) | **no** | QA-PT7p2-1. 16 of 936 runs become 1800-frame time_up draws with 72 to 95 guard attacks (base: 5 attacks, decisive in ~500 to 900 frames). Not a lunge-cooldown loop (spacing stays at or above 16) |
| 7 | #281 blocked patrol return (adopts cell, no teleport, no infinite retries) | yes | `test_walk_back_never_teleports_and_a_blocked_return_settles...` (at most 2 moves in 400 frames, c0 == c1 == col). Teleport counter over all 936 harness runs: 0 |
| 8 | #281 repeated displacement; rear attacks; trap-induced knockdowns | yes | `test_a_guard_displaced_twice...`, `test_a_swept_guard_that_was_already_hit...`, loose-floor test above; rear lunge in the real-lunge test |
| 9 | #281 TR-2 measurement | partial | "TR-2" runs need a policy and its pipeline; not run (see Not checked). The locked pipeline file diff is empty (row 11) |
| 10 | Hearts never leak (observations, rendering, LLM prompt, traces, `Guard.snapshot`, server) | yes, with note M1 | `test_no_observation_or_legal_list_gains_a_hearts_or_stagger_field...` (seats A and B), `test_the_observation_tree_has_the_same_keys_before_and_after...`, `test_guard_snapshot_has_no_private_fields...`, `test_the_duel_snapshot_after_a_hit...` (hearts 1 vs 2, byte-equal snapshots), `test_no_frontend_server_or_web_file_mentions...` (render, web, server, agents, play.py, observation, interface, seats, runner, trace), `test_hearts_are_only_referenced_in_guards_and_versus`; TL's LLM-prompt test. `server/` has no guard fields beyond the observation (grep) |
| 11 | Locked pipeline byte-identical to 8babd41 | yes | `git diff --name-only 8babd41 ee01878` outside tests/docs = `pop/guards.py`, `pop/versus.py` only; TL's `test_tr2_locked_pipeline_...` passes in the full run |
| 12 | Changed assertions: 3 contradictions (sign off or reject, #264.6); 12 D4 re-pins | yes | see "Changed assertions" below |
| 13 | The single failure is `test_no_engine_files_changed_by_r2` only because of INT-76-fix | yes, with note M2 | Reproduced: it fails with `'pop/guards.py\npop/versus.py' == ''`, the diff `3c6ebcd..HEAD` over `pop/`. That is its only cause |
| 14 | Full suite once, clean tree, separated counts | yes, with note M2 | below |

## Changed assertions
- **A. Contradictions (3), #264.6.** `test_guards.py::test_two_clean_lunges_down_a_guard_for_good` and `::test_a_thrown_sword_costs_a_guard_a_heart_and_two_down_it`: sign off; the intent (a hit reaches the guard, the last heart downs it) is kept and the second hit is delivered with `_hit_guard` directly (stated in the report: an engaged guard would block a second real lunge). I added a real-lunge sequence of my own so the real path is covered too. `test_pt4_impl_qa.py::test_a_throw_into_the_next_room_...`: **signed off under #264.6.** The replaced test still proves the throw reaches the guard in the next room and the sword rests in that room; a second test proves the downing. Note: the old `swords == [g.cell]` became "one sword, in room 5", slightly weaker (the guard is now pushed, so the cell differs); minor.
- **B. D4-kind re-pins (12 ids).** Checked every hunk: `VERSUS_REPIN` e94b5d0 -> 2d1eed5 (2 files), M3 goldens train/updates/rows with greedy unchanged and old values kept in comments, `*_PT7P2` dicts that extend the PT7 ones. No rule is asserted in any of them, controller sources are unchanged, and `git diff 2d1eed5 ee01878 -- pop` is empty, so the pin names the final engine file. Accepted as D4. (The M3 train hash failed once in my full run, see M2.)

## Tests run
```
uv run --all-extras pytest -q -p no:cacheprovider tests/test_pt7_p2_qa.py
27 passed, 8 xfailed        (gate branch, includes the 8 strict-xfail finding tests)

uv run --all-extras pytest -q -p no:cacheprovider -rf         (clean tree, gate/PT-7-p2-qa at 9dad3ef = ee01878 + my test file only)
2 failed, 4193 passed, 69 skipped, 50 xfailed, 10 warnings in 710.70s (0:11:50)
FAILED tests/test_M3_qa_equivalence.py::test_broad_eval_on_leaves_training_stream_and_optimiser_inputs_identical
FAILED tests/test_pt7_p1_qa2.py::test_no_engine_files_changed_by_r2
```
Separated: Tech Lead run at 569169c was 1 failed, 4167 passed, 69 skipped, 42 xfailed. The difference is +26 passed (27 of my passes, minus the M3 failure that passed for the Tech Lead) and +8 xfailed (my strict xfails). Failures: `r2` = the known INT-76-fix item, confirmed sole cause. `M3 train` = M2 below. Skips are the same 69; 0 skipped by me.
Re-runs: the M3 test passed alone, passed 3 times as a whole file (4 passed each), and the first 1354 tests of the suite including `test_M3_qa_equivalence.py` passed (1354 passed, 34 skipped, 3 xfailed).

Mutation check (pop/versus.py temporarily changed so `_hit_guard` calls `knock_out()` at once, then restored with `git checkout`): 11 of my tests failed, so they do detect removal of the feature. (A previous partial full run was killed and restarted, because this mutation overlapped it; the reported run started after the restore and the tree was clean.)

## Findings
Reproduced:

[major] QA-PT7p2-1 `pop/guards.py` / `pop/versus.py` (`_hit_guard`) — a swept or hit guard with one heart left rises and attacks again forever against the sweep-only spike bots (#281: "no repetitive attack loops after recovery"). Reproduction: `PYTHONPATH=. python /private/tmp/claude-501/s/244113509349/scratchpad/qa-pt7p2/inv.py tuning D1 D1-a A standin baseline-weapon-spk2` (also seat B `D1-a-B`, `D1-c`, `D1-c-B`, opponents stand-in and baseline-4, and spk3). Or `uv run pytest tests/test_pt7_p2_qa.py -k guard_attack_loop` (8 strict xfails). Expected: the duel ends (base 8babd41: 5 guard attacks, `won:A` at frame 503 for D1-a, 515 for D1-c). Actual: `draw:time_up` at frame 1800 with 95 guard attacks (D1-a, spk2), 93 (D1-c, spk2), 73 and 72 (spk3); the guard sits at col 1, 1 heart, and the spk bot keeps sweeping it (knocked_down cycles 1..10) so the guard rises and lunges every ~25 frames and the bot never lunges. The base downed the guard with the first lunge, so the loop could not form. Scope: 16 of 936 runs (D1-a, D1-a-B, D1-c, D1-c-B x seats x two opponents x spk2, spk3); no teleport; draws 162 -> 173 across the 936 runs, and the six other bots (versus-baseline, baseline-weapon, baseline-weapon-spk1, baseline-disguise) show no new draw. Pre-existing loops (V7-7 B and V7-8 A at 185 and 184 attacks, F5La at 97) are identical at base and head, so they are not attributable. A bot that lunges ends the duel: the guard goes down on the second hit.
  Likely cause (unverified): sweeps never cost a heart (#254), the spk2/spk3 weapon bots never lunge a guard that has been sweeped (#273 hold-back), and the 1-heart guard is not downed by sweeps. Two possible fixes to put to Saad; QA does not choose: (a) accept it as a bot limitation and record it (Gate 2 to measure), (b) a rule or bot change. It is the Student's call whether a sweep should cost a heart (not decided here).

[minor] M1 `Guard.snapshot()["invulnerable"]` is now non-zero for 12 frames after a guard hit, and zero otherwise. It is evaluator-only (`Duel.snapshot`, runner, monitors; not a seat observation, prompt, render or server), and it reveals only that a hit just happened, which is publicly visible (the push). The hearts count itself never appears. Not a leak under the brief; noted so that nobody exposes the snapshot to a seat.

[minor] M2 `tests/test_M3_qa_equivalence.py::test_broad_eval_on_leaves_training_stream_and_optimiser_inputs_identical` failed once in my full run (`train` hash 9d71a2e0... instead of the re-pinned c82a0699...) and passed in all five other runs (alone, the file x3, the 1354-test prefix, and the Tech Lead's full run). I could not reproduce it. Unexplained, intermittent; the failure was near the start of the suite (~1%) and another agent's pytest was running on the machine at the time. Treat as unverified; re-run it at Gate 3.

[minor] M3 The TL's `test_no_front_end_or_agent_reads_guard_hearts` scans `"._hearts"` only; my scan also covers `_stagger`, `_displaced` and `GUARD_HEARTS` and passes.

[minor] M4 Not a regression: after a sweep and a rise, `_stagger` (frozen while knocked down) resumes afterwards, so a hit-then-swept guard stays idle up to 12 extra frames after it rises. Harmless, noted.

Unverified concerns: Gate 2 should check the TL's open question (does the re-engage after recovery make a second real hit too rare in duels), and that evaluation monitors (`downed`/`knocked_down`) do not see one-heart hits (TL noted it).

## Known limitations
No retraining, no `--live`, no browser or Playwright run (the change is engine-only, no `web/` file touched).

## Not checked
- TR-2: no policy pipeline was run (needs shipped weights and a training/eval pipeline; byte-identity of the locked files was checked instead).
- Pyodide/browser smoke, online server messages beyond a source scan: no `server/` or `web/` file changed.
- VERSUS_SPEC and GDD "one hit" wording still stale (TL noted; outside its write set).

## Unresolved findings
QA-PT7p2-1 (major), M2 (unverified).

## Defect handoff (HANDOFF_PROTOCOL v2, to the Bug Fix Agent) if the orchestrator routes the fix
- Defect: QA-PT7p2-1. Failing tests: `tests/test_pt7_p2_qa.py::test_no_sustained_guard_attack_loop_after_recovery_with_the_spk_bots` (8 strict xfails; remove the marker when fixed).
- Reproduction and expected/actual: above. Candidate fixes need a Saad decision first (rule vs bot vs accept), so the Bug Fix Agent should not guess.
- Do not touch the locked pipeline, `pop/observation.py`, `interface.py`, hearts visibility.

## Requested next action
Orchestrator: route QA-PT7p2-1 to Saad (a rule or bot change, or accept and record it), then, if fixed, a Bug Fix cycle and QA re-run. Gate 2 (Evaluation Specialist) afterwards as the Tech Lead requested. Read this report on `gate/PT-7-p2-qa`.

## Student decision required
Whether a sweep or kick should cost a guard a heart, or whether spk2/spk3 should be allowed to lunge a rising guard (#281 consequence). Not answered here.
