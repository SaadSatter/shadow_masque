---
handoff_id: HO-PT-4-impl-eval
task_id: PT-4-impl
date: 2026-12-07 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-4-impl-eval.md@main; reports/PT-4-impl-qa.md@6c69c6a (gate/PT-4-impl-qa; reviewed task/PT-4-impl @ 862c95a)
source_branch: gate/PT-4-impl-eval
source_commit: 6c69c6a
reviewed_commit: 862c95a
verdict: ACCEPT WITH NOTES
scope: Gate 2 on the thrown-sword crossing into the linked room (#249 PT-4(b), #266 D3, #264.7, #267): hidden information, TR-2 checkpoint, diagnostic comparison with e9eb09c, determinism
next_action: orchestrator Gate 3
student_decision_required: no
---

# PT-4-impl: evaluation specialist report (Gate 2)

Status: done

## Work completed
Checked the diff (two conditions in `pop/versus.py`: `release_sword` and `_fly_swords`), then ran the same development games on a detached worktree at e9eb09c and on 862c95a with the same seeds and the TR-2 checkpoint. No training, no `--live`, no H7, no held-out file opened. Development conditions only (the 64 training combos and the 16 V7 duels that `evaluation/tr2_eval.py` already uses). Per-game state hashes were compared. The comparison scripts are throwaway (scratchpad); the one durable artefact is `tests/test_pt4_impl_eval.py`.

## Paths
- `tests/test_pt4_impl_eval.py` (new, 5 tests)
- this report

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | TR-2 checkpoint loads (sha 254690a8…6ebab); observation keys and legal actions unchanged | met | `agents/rl/weights/ppo-scroll-run-3.json` hashes to `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab` (`shasum -a 256`); `load_net` accepts it and refuses a wrong or missing hash (test). Cross-tree dump of both seats' full `observe()` and `legal_actions()` for 14 ticks of a crossing throw: key sets equal on every tick, legal actions equal on every tick; the only differing field is A's own `swords` (see Findings) |
| 2 | Hidden info: a sword in an unseen room never reaches either seat's observation or the encoder | met | Seat B (two rooms away): observation, legal actions and encoder vector are identical to a control run where A does nothing, on all 16 ticks (test); B's dump is also identical to e9eb09c. The encoder reads only `obs["swords"]` (nearest sword, count), keeps no sword memory (`Encoder.tracks` holds figure tracks only) and never reads `owner`. QA's tests cover the display view and the online messages |
| 3 | A seat that later sees a resting sword it never saw fly learns nothing beyond what is visible | met | B at (3,1,5) sees the landed sword as `{row, col, flying: False}`; the entry equals the one for a sword placed by hand at the same cell (test). No owner, origin room or history |
| 4 | Diagnostic only (#264.7): development games that change versus e9eb09c | met (counts below) | next section |
| 5 | Determinism and replay | met | `greedy-spec` (128 TR-2 games) run twice on 862c95a: 128 of 128 state hashes equal. Games the change does not touch have equal hashes across the two trees. QA's test compares full snapshots of the throw over 3 seeds. I did not run the SD-1 trace replay tool |

## Diagnostic comparison with e9eb09c (greedy, seed 10000, one run each per tree)
TR-2 (`ppo-scroll-run-3`, greedy), `python -m evaluation.tr2_eval run --block greedy-b4` and `--block greedy-spec`:

| Opponent | Games | Outcomes old -> new | State hash changed | Result changed | Aborted / fallbacks / policy errors (new) |
| --- | --- | --- | --- | --- | --- |
| baseline-4 | 80 (64 training combos, 16 V7) | 79 W 1 L -> 79 W 1 L | 0 | 0 | 0 / 0 / 0 |
| disguise baseline | 64 | 64 W -> 64 W | 0 | 0 | 0 / 0 / 0 |
| weapon baseline | 64 | 64 W -> 64 W | 2 (p10l, both seats) | 0 | 0 / 0 / 0 |

So 2 of 208 TR-2 development games change; both are wins, in 429 frames instead of 768. Not run: the sampled arms and the lurk and WAIT-only blocks (not asked; they hold further games the change could touch).

Scripted pairings, 80 conditions each, greedy, same seed (my own script around `VersusRunner`, seat X is the first named):

| Pairing | State hash changed | Result changed | Draws old -> new | Aborts / fallbacks (new) |
| --- | --- | --- | --- | --- |
| baseline-4 vs baseline-4 | 0 | 0 | 10 -> 10 | 0 / 0 |
| disguise vs baseline-4, and reverse | 0 and 0 | 0 and 0 | 10 -> 10 each | 0 / 0 |
| weapon vs baseline-4, and reverse | 10 and 10 | 5 and 5 | 9 -> 9 each | 0 / 0 |
| weapon vs disguise | 14 | 7 | 9 -> 11 | 0 / 0 |
| weapon vs weapon | 20 | 8 | 12 -> 12 | 0 / 0 |

The changed games come from a handful of start and order combinations (p03f, p07, p09, p10, p12f, p14, V7-1, V7-4), each counted for both seats and several pairings. Direct check on p09f/A (weapon vs baseline-4): the thrown sword used to rest at (6,2,9) and now rests at (5,2,0), in the next room. Same 114 frames and winner, different state hash. So some changed games differ only in where the sword lies.

Weapon baseline throws, counted by wrapping `Duel.release_sword` over 320 games per tree: total throws 19 to 23 per pairing in the old tree against 21 to 25 in the new one; throws whose first cell is in the next room: 4, 4, 8, 8 in both trees (old: dropped at the feet, new: flies, 20 of 20 now fly). The other changed games are flights that begin in the room and now continue over the edge; my counter does not see those directly.

Weapon-baseline behaviour after cross-room throws: no fallback, no abort, no policy error in any of the 320 scripted games or the 128 TR-2 weapon/disguise games. One new stall: p03f, weapon vs disguise, both seats, loss at 637 frames -> draw at the 3600-frame limit (that game contains a cross-room throw). I did not trace the cause. Games p10 and p14 swap winners, consistent with a thrown sword now able to hit a rival in the next room (QA criterion 5).

## Tests run
```
uv run --all-extras pytest -q -p no:cacheprovider tests/test_pt4_impl_eval.py
5 passed in 0.04s
uv run --all-extras pytest -q -p no:cacheprovider tests/test_pt4_impl_eval.py tests/test_pt4_impl_qa.py
16 passed
uv run --all-extras pytest -q -p no:cacheprovider tests/test_rl_policy.py tests/test_rl_encoder.py
20 passed in 2.01s
```
I did not rerun the full suite; QA's 3955 passed line stands for 862c95a.

## Findings
No leak reproduced and no blocker or major finding.
- [note, reproduced] The only change to any seat's observation is the thrower's own `swords`: with A at (2,0,9) the loose sword at (3,0,4) is listed before the change and absent from tick 3 on (it left the window). That is the window rule, not a leak, but a policy trained when throws stopped at the room edge now sees its thrown sword vanish. TR-2 greedy development results are unaffected (table above).
- [minor, reproduced] Weapon-baseline stall: p03f, weapon vs disguise, loss -> draw at 3600 frames, both seats. Diagnostic only (#264.7); not a gate failure.
- [note] Past results that include weapon-baseline games are not reproducible on 862c95a for 2 of 64 TR-2 games, and for up to 20 of 80 weapon-vs-weapon scripted games. Do not compare post-change weapon-baseline numbers with TR-1 or TR-2 history without saying so.

Leak findings: none found. Probed: far-seat observation, legal actions and encoder vector identical with and without the throw; both seats' key sets and legal actions equal to e9eb09c; first sight of a resting sword equals a hand-placed loose sword; encoder has no sword memory and no `owner` read.
Baseline fairness: unchanged (same observation and macro affordances); weapon baseline shows no fallback or abort after cross-room throws, one stall noted above.
Reward and training method: not touched (no file under `agents/`, `tools/rl/` or `evaluation/` is in the diff).
Checkpoint reproducibility: TR-2 sha verified, a wrong or missing sha refused.
Train / held-out separation: no held-out or H7 path opened; development conditions only.
Evaluation validity and confounds: old and new on the same seeds and conditions, one greedy run each; counts are diagnostic, not a significance test.
Local inference performance: not measured (no change on the inference path).
Replay and fallback: no fallback or abort in 208 TR-2 and 320 scripted games; 128 TR-2 hashes reproduced on a second run.
Training-run readiness: not assessed (out of scope).

## Known limitations / Not checked
Sampled-arm TR-2 games, lurk and WAIT-only blocks, vertical links, wall-clock latency, the full suite, the SD-1 replay tool, the web client. The cause of the p03f stall is not traced.

## Unresolved findings
The p03f weapon-baseline stall (diagnostic).

## Requested next action
Orchestrator Gate 3 on 862c95a, keeping `tests/test_pt4_impl_qa.py` and `tests/test_pt4_impl_eval.py` with the change. Whether the p03f stall needs a look is for the orchestrator or Saad; I have not changed the baseline.

## Student decision required
None.
