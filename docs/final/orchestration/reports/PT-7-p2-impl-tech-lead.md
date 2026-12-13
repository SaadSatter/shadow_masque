---
handoff_id: HO-PT-7-p2-impl-tech-lead
task_id: PT-7-p2-impl
date: 2026-12-08 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-7-p2-impl.md@1677ba8 (main); reports/PT-7-p2-prep-tech-lead.md@3de5b83 (task/PT-7-p2-prep); DECISIONS-2026-11-28.md #278 and #281 (main)
source_branch: task/PT-7-p2-impl
source_commit: 569169c (base origin/experiment/scroll 8babd41)
reviewed_commit: n/a
verdict: n/a
scope: guard combat, 2 hearts, push, walk-back, knockdown turn (PT-7 part 2)
next_action: QA (Gate 1), then Gate 2 (Evaluation Specialist)
student_decision_required: no
---

# PT-7-p2-impl: Tech Lead report

Status: done.

## Work completed
- Failing tests first (e63a4e7: 17 of 23 failed, 6 were pins that already held), then the engine (0b628b2), D4 re-pins and RULE_SOURCE_MAP rows (608cded), the #281 checks and a one-line guard (2d1eed5), final re-pin (569169c).
- `Guard._hearts` (2, private), `_stagger`, `_displaced` (all underscore, so out of `snapshot()`). `Duel._hit_guard(g, d)` replaces `knock_out()` at the lunge and thrown-sword sites: invulnerable or downed does nothing; else one heart; last heart downs it; otherwise it faces the attacker, recovers for the 12 invulnerable frames, and is pushed one cell if free (a blocked push still costs the heart).
- Walk-back only after a hit push, only while no rival is seen; a blocked step makes the current cell a one-cell post (#278). Chase wander is unchanged (tested). A sweep/kick knockdown also turns the guard (#278).
- Unchanged: knockdown protection, non-disarmable, rig and floor falls (still `knock_out()` at once), spike immunity, springing spikes. No observation field, no hurt cue, no evaluation access to hearts.
- Not touched: `agents/baseline.py`, `macros.py`, `versus_baseline.py`, `agents/rl/**`, spk bots, `pop/observation.py`, `interface.py`.

## Paths
`pop/guards.py`, `pop/versus.py`, `docs/RULE_SOURCE_MAP.md` (R-V-PT7e/f/g, placeholder ids), `tests/test_pt7_p2_guard_hearts.py` (new, 31 tests). Existing tests changed (see counts). VERSUS_SPEC section 4 and the GDD guard line still say "one hit": not in the brief's write set, left for the orchestrator or a doc task.

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Hearts private, never in snapshot, traces, observations | yes | `test_hearts_never_appear...`, `test_observation_is_identical...`, `test_hearts_do_not_reach...`, `test_the_llm_prompt_cannot_differ...`, `test_no_front_end_or_agent_reads_guard_hearts` |
| 2 | Standing hit, turn, push, 12 invulnerable, last heart downs | yes | first six tests of the new file |
| 3 | Unchanged protections, hazards, spike cases | yes | knockdown, sweep, floor, rig, spike tests |
| 4 | Guard pushes rival onto spikes kills (test only) | yes | `test_a_guard_hit_pushes_a_rival_onto_spikes...` |
| 5 | #278 walk-back, re-post, knockdown turn, no wander change | yes | walk-back, stuck, chase-wander, knockdown-turn tests |
| 6 | #281: no attack loop, blocked return, repeated displacement, rear attacks, spikes, trap knockdowns, no leak, TR-2 byte-identical | yes | `test_recovery_creates_no_attack_loop`, `test_repeated_displacement...`, `test_a_hit_guard_still_falls...`, `test_tr2_locked_pipeline_is_byte_identical_to_the_base` (git diff vs 8babd41 of agents/rl, tools/rl, baselines, observation, interface, seats, runner is empty) |
| 7 | Counts separate | yes | below |

## Changed existing tests, separate counts
- **A. Direct contradictions (3 functions, as briefed):** `test_guards.py::test_one_clean_lunge_downs_a_guard_for_good` (renamed `test_two_clean_lunges...`), `test_guards.py::test_a_thrown_sword_downs_a_guard` (renamed), `test_pt4_impl_qa.py::test_a_throw_into_the_next_room_knocks_out_a_guard_there` (replaced by a one-heart test plus a second-hit test; **PT-4 QA test: needs QA sign-off, #264.6**). The second hit in the first two uses `_hit_guard` directly after the window, because an engaged guard would block a real second lunge.
- **B. D4-kind, 12 ids:** `VERSUS_REPIN` e94b5d0 -> 2d1eed5 in `test_t44_qa`, `test_t44c1_qa` (2); M3 goldens train/updates/rows regenerated, greedy unchanged, old values in comments (`test_M3_qa_equivalence` x3, `test_M3F_followups` x1 via the shared GOLDEN) (4); outcome hashes: D1-a and V7-3 keys regenerated for baseline-4 in t43 (2) and t44 (2) and baseline-disguise in t44 (2), as `*_PT7P2` dicts that extend the PT7 ones (6). Controller sources unchanged.
- **C. Historical-bot history skips (#270):** none needed; no historical-bot competence test failed.
- **D. Other:** `test_pt7_p1_qa2.py::test_no_engine_files_changed_by_r2` diffs 3c6ebcd..HEAD over `pop/`; it fails as expected. Per #281 I did not edit it (Bug Fix, INT-76-fix). I briefly edited then restored it (commit after 608cded); final diff of that file against base is empty.

## Tests run
```
uv run --all-extras pytest -q -p no:cacheprovider -rf    (clean tree at 569169c)
1 failed, 4167 passed, 69 skipped, 42 xfailed, 10 warnings in 744.90s (0:12:24)
FAILED tests/test_pt7_p1_qa2.py::test_no_engine_files_changed_by_r2
```
An earlier full run at 608cded (before the #281 tests and the one-line fix) gave 13 failed, 4147 passed: the 12 D4 ids above plus that same pin, before my re-pins. Scope: `git diff --name-only 8babd41..HEAD` = RULE_SOURCE_MAP, pop/guards.py, pop/versus.py, 8 test files (all above); plus this report.

## Findings
[minor] The #281 checks (commit 2d1eed5) were written after the engine, so they were not failing-first; they are verification of #278 behaviour. The 23 original tests were failing-first.
[minor] `_hit_guard` now also ignores a downed guard (found while writing the repeated-displacement test: a second hit would otherwise push a downed body).
[minor] `evaluation/monitors.py` guard-hit metrics read `downed`/`knocked_down`; a one-heart hit is invisible to them (from the prep report). Evaluation Specialist's file.
[minor] Hit guards recover and then, when a rival is in sight, draw and fight; in the loop test the exchange stays within the 16-frame lunge cooldown. A rival that blocks forever can still trade blocks with a guard indefinitely (existing R-V05 behaviour, not new).
[minor] RULE_SOURCE_MAP ids are placeholders; VERSUS_SPEC/GDD "one hit" wording not updated (outside write set).

## Known limitations
No retraining, no H7, no `--live`, no browser/Pyodide run. Evaluation re-measurement of baseline wins and uniform takes (#264.7) not done. Pickup change (PR #76) is not on this base: expect a `VERSUS_REPIN` merge at integration, and rule-id merges in RULE_SOURCE_MAP.

## Unresolved findings
None blocking.

## Requested next action
Commit to review: 569169c on task/PT-7-p2-impl (report committed after it)
What changed: a standing hit on a guard now costs one of two private hearts, turns, pushes and staggers it for 12 invulnerable frames; the last heart downs it. A pushed guard walks back to its post unless blocked (then re-posts). A sweep knockdown turns it. Nothing a seat can see or send changed.
How to check it: `uv run --all-extras pytest -q tests/test_pt7_p2_guard_hearts.py tests/test_guards.py tests/test_pt4_impl_qa.py`; then the full suite on a clean tree. Probe: post (2,0,(5,5)), rival A at (2,0,4) with a drawn sword, LUNGE: guard ends at col 6 facing left, `_hearts` 1.
What I am unsure about: whether the guard's re-engage after recovery (draw, 3 frames, then block) makes the second hit too rare in real duels (Gate 2 should measure); the scheduling of walk-back versus sight when a rival stands just out of sight.
Touches the knowledge boundary or AI seat: yes (guard dynamics the AI seat meets; hearts stay hidden). Gate 2 applies.

## Student decision required
none.
