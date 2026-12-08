---
handoff_id: HO-PT-7-pickup-tech-lead
task_id: PT-7-pickup
date: 2026-12-08
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-7-pickup.md@bc5627b (main tip when read); base task/PT-7-p1-impl@dab7c21
source_branch: task/PT-7-pickup
source_commit: da43b68
reviewed_commit: n/a
verdict: n/a
scope: picking up a sword breaks the disguise (decision #277, R-V21)
next_action: QA the engine change, the changed tests and the re-pin
student_decision_required: no
---

# PT-7-pickup: tech-lead report

Status: done

consumed: docs/final/orchestration/tasks/PT-7-pickup.md at main bc5627b; base dab7c21 (task/PT-7-p1-impl).

## Work completed
Failing tests first (9662e37, 3 failed / 4 passed), then the engine change (e38c39c): `Rival._pickup` in `pop/versus.py` now sets `self.disguised = False` on its first line, the same flag DRAW clears (R-V21). One line; no new mechanic. Timing: `_pickup` is a generator that starts on the action's first frame, so the break lands then, before the sword is in hand, like DRAW (tested side by side). The disarm roll on a drawn rival is untouched (#277). Then the re-pin, RULE_SOURCE_MAP amendments and test docstring (da43b68).

## Paths
- `pop/versus.py` (one line in `_pickup`)
- `tests/test_pt7_p1_disguised_drawn.py`
- `tests/test_t44_qa.py`, `tests/test_t44c1_qa.py` (VERSUS_REPIN e94b5d0 -> e38c39c, history comment added)
- `docs/RULE_SOURCE_MAP.md` (R-V21 row text and locator; R-V-PT7d note 2 amended)

Changed assertions in `tests/test_pt7_p1_disguised_drawn.py`:
- `test_a_disguised_rival_can_pick_up_a_sword_and_stay_disguised` replaced by `test_picking_up_a_sword_breaks_the_disguise_decision_277`: `(drawn, True)` became `(drawn, False)`. This is the reachability update: a drawn disguised rival is no longer reachable by pickup.
- strict-xfail `test_no_disarm_roll_on_a_disguised_rival` replaced by `test_the_disarm_roll_applies_to_a_disguised_drawn_rival_decision_277` (roll applies, records #277). The state is set directly in the test, since pickup no longer reaches it.
- `test_a_sweep_..._today` renamed, body unchanged.
- New: timing equal to DRAW; both seats; other seat's observation key set unchanged; pickup with no disguise unchanged.
- Module docstring rewritten with the history.

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Failing test first | yes | commit 9662e37, before e38c39c |
| 2 | Minimal change in `_pickup`, roll stays | yes | e38c39c, 1 line |
| 3 | xfail replaced; reachability updated, changes documented | yes | above |
| 4 | RULE_SOURCE_MAP amended; VERSUS_REPIN re-pinned with history | yes | da43b68 |
| 5 | Hidden info: break visible only as R-V21 allows | yes | other seat's observation keys unchanged (test); no new field |
| 6 | Full suite once, counts separated | yes | below |

## Tests run
```
python3 -m pytest -q -p no:cacheprovider -rf        (anaconda python3; `uv run pytest` here fails collection, no numpy in the uv env: 46 errors, 30 skipped)
1 failed, 4144 passed, 64 skipped, 41 xfailed, 10 warnings in 515.78s (0:08:35)
```
Counts, separated: passed 4144; failed 1; skipped 64; xfailed 41.
The one failure, `tests/test_gate_t14_qa_bridge.py::test_human_on_seat_b_uses_seat_b_keys_only`, also fails at base dab7c21 (I ran that file in a detached worktree at dab7c21: 1 failed, 17 passed). It is not caused by this change. Not touched.
I did not reproduce the 19 failures in the QA run's `full1.txt` on dab7c21 (pin, baseline-decision, M3, T08 tests); my run of this branch with the same command shows none of them. I did not run dab7c21 in full, so I cannot say why they differed (possibly a different environment or a stale pin in that run). Left for QA to compare.

## Findings
No findings beyond the above. Checked scope: `git diff --name-only dab7c21..HEAD` lists only the five files above (code report excluded), all in the brief's paths; existing tests edited as the brief directs.

## Known limitations
- Both pin tests compare `pop/versus.py` to commit e38c39c; they skip if that sha is absent from the clone.
- No check that a baseline bot picks up a sword while disguised; baseline behaviour changes only if one did (the full suite shows no new failure).

## Unresolved findings
None new. The pre-existing t14 bridge failure above.

## Requested next action
Commit to review: da43b68 on task/PT-7-pickup
What changed: a disguised rival that picks up a sword (DOWN onto a dropped sword) now loses the disguise on the action's first frame, like drawing. Disarm roll on a drawn rival unchanged.
How to check it: `python3 -m pytest -q tests/test_pt7_p1_disguised_drawn.py tests/test_disguise.py tests/test_pt7_p1_protected_body.py tests/test_t44_qa.py tests/test_t44c1_qa.py`; `git diff dab7c21..da43b68 -- pop/versus.py`.
What I am unsure about: whether the QA environment's 19 baseline failures reproduce; whether baselines that pick up swords while disguised need a look.
Touches the knowledge boundary or AI seat: no (no change to observation, legal actions or macros; a disguise break was already observable under R-V21). Gate 2 does not apply by my reading; the orchestrator decides.

## Student decision required
none
