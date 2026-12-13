---
handoff_id: HO-T28-fix4-prop-eval-evaluation-specialist
task_id: T28-fix4-prop
date: 2026-11-30 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/T28-fix4.md@40ad445 ("Proposal re-review dispatch"); reports/T28-fix4-eval.md@31522d7; reports/T28-fix4-prop-tech-lead.md@0e63b4a; proposals/T28-retrain.md@0e63b4a
source_branch: gate/T28-fix4-prop-eval
source_commit: see the commit that adds this file (branch tip)
reviewed_commit: 0e63b4a
verdict: READY FOR SAAD (with five items to carry into the step 0 rule commit, and one choice for Saad that the proposal does not yet name)
---

# T28-fix4-prop: evaluation-specialist re-review (Gate 2)

Status: done. Docs and one read-only counting script only. No H7 or validation start was generated, hash-ordered, written or sealed. No training, no H6 run (H6.json was opened only for the cells and posts the rule lists as inputs; its SHA-256 is still `d013152a...a5266`, equal to `HELDOUT_SHA256`, and the ledger still has 1 row), no paid call, no production code, test, encoder or criterion changed.

## Work completed
1. Checked each of my eight items from `T28-fix4-eval.md` against the amended proposal.
2. Counted whether the H7 rule is satisfiable on the real 30 x 6 world (`evaluation/t28fix4prop/h7_satisfiability.py`, output in `h7_satisfiability.out`). It counts candidates only; it never orders by hash or picks a start.
3. Checked the opponent-mix claim against `tools/rl/train.py` and listed Saad's open choices.

## Paths
New: `evaluation/t28fix4prop/h7_satisfiability.py`, `evaluation/t28fix4prop/h7_satisfiability.out`, this report.

## Acceptance criteria to evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Prior items 1 to 8 resolved | Yes; item 3 resolved in intent, with a wording gap | Item table |
| 2 | H7 rule satisfiable on the 30 x 6 world | Yes on the counts; two defects and one distribution issue found | Satisfiability, findings 1 to 3 |
| 3 | Open choices flagged | Yes | Saad's open choices |
| 4 | No generation, no H6, no training | Yes | the script counts only |

## Tests run
No test suite run (docs and a counting script). `python3 evaluation/t28fix4prop/h7_satisfiability.py` from the repository root exited 0; output saved. Not measured: reachability of any candidate cell (finding 3).

## Findings

### Earlier items, one by one
| Item | Status | Note |
| --- | --- | --- |
| 1 H7 rule for the world | Resolved, with defects below | Written in 5.2; committed as PROTOCOL.md 3.2 before any start (step 0, as #74) |
| 2 Validation double duty | Resolved | Criterion 2 is a screening gate, H7 the only claim; batch (b) mandatory with two arms; tie-break written. Gaps: findings 5 and 6 |
| 3 Criterion 3 weak | Resolved in intent | Reference stated as about zero, "a tie is not the rival works", Wilson interval and effective n up front, one arm, one run, engine frozen. Wording gap: finding 4 |
| 4 Opponent naming | Resolved | Verified against `tools/rl/train.py`: `snapshot_prob 0.5`, `snapshot_pool 6`, `snapshot_every 5`, greedy eval against the baseline only, `opponent_mix` logged. Matches |
| 5 Absolute position | Resolved | Memorisation disclosure and the "unseen start pairs and guard layouts on this arena" wording are in. The `obs["view"]`-only read test is promised, not written (finding 7) |
| 6 Cost | Resolved | 0.5 to 1.5 million steps, 85 min per arm, labelled as estimates |
| 7 Encoder diff | Unchanged | Not re-verified beyond my earlier pass |
| 8 D1 blocker | Resolved | Two definitions given; Saad decides |

### Satisfiability of the H7 rule (counts, not starts)
World from `pop.window.build_world(arena.LINKS)`: 30 x 6 (rooms 1, 2, 3 on top; 4, 6, 5 below). The floor test is the one the evaluation spec and H6 already use (`evaluation.spec._floor_ok`, `WALKABLE = "_tPr"`: floor, torch, pillar, rubble; loose tiles, spikes, plates, gates, air and walls are not candidates).

| Count | Value |
| --- | --- |
| Walkable floor cells (of 180) | 136 (only 45 are on a room's row 2) |
| Used cells U (tuning starts, default starts, all tuning scenario starts, H6 mapped) | 40 |
| Used posts P (default, tuning scenarios, H6, mapped to world columns) | 30 |
| Rival cell candidates (floor, not in U) | 96 |
| B options per A at column distance >= 9 | min 36, median 44, max 66; no A with zero |
| Candidates with col <= 10 / col >= 19 | 36 / 35, so at least 35 disjoint pairs, all 9 or more columns apart (need 8 for H7, 16 with validation batch b) |
| Post spans of 2 to 4 floor cells | 236 in all; 190 inside one room; 46 straddle two rooms |
| New spans (inside one room, not in P) | 167 (world rows 0 to 5: 54, 12, 16, 36, 33, 16); 32 needed for 16 starts |
| Pairs of new spans 9 or more columns apart | 12,616 |

**Satisfiable: yes.** Cell candidates (96 against 32 needed), 9-column pairs (at least 35 disjoint) and guard spans (167 against 32) are all ample, and the 5-column keep-out from rival cells is not binding at these counts. Rule step 4 (fail rather than adjust) will not trip from exhaustion at 9 columns.

### Defects and one distribution issue in the rule
1. **Spans that straddle two rooms (46 of 236).** The rule counts post candidates in world columns, but the engine's guard post is a room-local tuple `(room, row, (c0, c1))` (`pop/arena.py` `GUARD_POSTS`, `spec.parse_start`). A span across a room boundary cannot be expressed. The rule must say every cell of a span is in one room, or the tool will emit unloadable posts. Must-fix in step 0 (167 candidates remain, so no exhaustion).
2. **Name the floor test.** The proposal says "the engine's standing test". The counts depend on it: with `WALKABLE` the pool is 136; a looser test (loose tiles, plates, spikes) changes the pool and could start a rival on a trap. Pin it to `evaluation.spec._floor_ok` in the rule text, for rival cells and guard spans alike.
3. **Starts would be almost all on upper floors, unlike training and H6.** H6 and every training and tuning start are on a room's row 2 (its bottom floor). On the world, only 5 of the 96 candidates are on a room's row 2 (world row 2: 1; world row 5: 4); the rest are on room rows 0 and 1 (world rows 0, 1, 3, 4: 26, 17, 24, 24). As written, H7 would be about 95 % upper-ledge starts, terrain the learner never trains on. A weak H7 result could then mean "never saw this terrain" rather than "weak policy". Two honest options for Saad: (a) add upper-floor starts to the training set before the run (a trainer-input change; needs his approval and extends the training/validation separation test), or (b) accept it, and state the start-row shift in the claim as a confound. I did not check whether each candidate is reachable (a ledge may be cut off by a gap or a fall). A graph-only connectivity check, reading the map and no controller, is a legitimate extra rule input and worth considering. Not computed here.

### Other points on the amended text
4. **Criterion 3 reads loosely in two places.** (i) "No start is lost in both seat orders where the baseline wins both": in a baseline-against-baseline mirror neither side wins both orders except through a start-level advantage, so the per-start reference is undefined. Write the reference as a table (mirror outcome per start and seat order) or drop the clause. (ii) The Wilson interval over 16 duels needs a stated treatment of draws (half a win, or excluded with n reduced). The mirror reference is 50 % by symmetry, so "not wholly below 50 %" fails only at about 2 wins or fewer in 16; the claim is "the policy is not collapsing", and the proposal already says nothing stronger. Keep that sentence in the result report. Also say the baseline mirror on H7 is run after the seal, in the same CLI call as the policy run, so no baseline outcome on H7 can steer anything earlier.
5. **Order between H7 and validation batch (b).** Both come from one rule (tags `h7|` and `v7|`) and "share no cell or post", but the rule does not say which is generated first or whether the second excludes the first's cells from its candidates. State it (for example H7 first, then batch b over what is left); otherwise two implementations give different sets.
6. **Tie-break margin 2.** Two wins-minus-losses over 16 duels is inside noise (effective n below 16). The proposal already says a smaller margin resolves to scratch as "no evidence". The arm choice report must say it is a default rule, not evidence of a difference.
7. **Encoder read test.** The test that the encoder reads `view` only from `obs["view"]` and never `owner`, the seed or `_duel` must exist and pass before the seal, not after.

### Saad's open choices
| Choice | Proposed | Comment |
| --- | --- | --- |
| Rival separation at start | 9 columns | Satisfiable (at least 35 disjoint pairs). Puts the rivals outside each other's 10-column window, far outside the 4-column figure sight, so they must search. H7 pairs can be nearer than most training pairs. A larger value (for example 12) probably also fits; I did not count it. |
| Tie-break margin | 2 | Noise-level at 16 duels; safe because the default resolves to scratch. |
| D1 "on screen" | inside the 10 x 3 window (alternative: within 4 columns and 1 row) | The window rule counts a rival as on screen more widely; the sight rule matches what the agent perceives. A design call. Blocks every validation run. |
| Opponent mix | keep 50/50 (T07 settings) | Fine if reported as "50/50 baseline and earlier snapshot". It is not "trained against baseline-4", and H7's opponent is the baseline only. |
| `view_left` / `view_top` inputs | allowed | Learned arena knowledge, disclosed. |
| (not raised by the proposal) start-row distribution | none | Finding 3. Needs his choice before the rule is committed. |

## Reward and training method
Unchanged by this review. The terminal reward dominates shaping; the last weights are exported (`checkpoint_chosen_by_score: false` in `train.py`). The tie-break chooses between two finished runs on validation, not within a run, which stays consistent as long as validation (not H7) decides.

## Checkpoint reproducibility
Nothing trained. The new weights name and the parity and determinism criteria are in section 7 of the proposal; not run.

## Train / held-out separation
Intact today: `tools/rl` and `agents/rl` contain no read of `heldout` (only a docstring in `env.py`), the H6 hash equals the manifest constant, the ledger has one row. The H7 plan adds a seal-before-train order and a read-ban test; both are promised and neither exists yet. Carry into step 0: forbid H7 or validation start files under any path the trainer reads, and fix findings 1, 2 and 5 in the rule text.

## Evaluation validity and confounds
Effective n on H7 is below 16 (deterministic controllers, seat-swapped starts); a result near 8 wins of 16 cannot be told from the baseline mirror. The claim is limited to unseen start pairs and guard layouts on this arena and, until finding 3 is settled, to starts mostly on upper floors. Training self-play share (50 %) and the position input are disclosed confounds.

## Local inference performance
Not measured; the policy is not trained. The pure-Python forward pass is unchanged in shape (251 -> 64 -> 64 -> 9).

## Replay and fallback
No change proposed; no fallback or replay path touched.

## Known limitations
The counts depend on the floor test in `evaluation/spec.py`. Reachability and real playability of candidates were not checked. The rule's hash ordering was not run, by instruction, so I cannot say what the actual 16 starts look like.

## Unresolved findings
- [must-fix in step 0] 1 (room-straddling spans), 2 (name the floor test), 4 (criterion 3 reference per start and draws), 5 (order of H7 and batch b), 7 (encoder read test before the seal).
- [Saad's choice] 3 (start-row distribution, and whether a reachability check enters the rule), plus the table above.
- [note] 6 (tie-break is a default, not evidence).

## Requested next action
Orchestrator: take the proposal to Saad with the table of open choices and finding 3 stated plainly. Ask the Tech Lead to fold must-fix items 1, 2, 4, 5 and 7 into the rule text when step 0 starts.

Leak findings: none (nothing observation-side was run; the proposed encoder reads only the seat's own observation and `view`).
Baseline fairness: unchanged; "baseline-4 (path margin 1)" used consistently.
Reward and training method: unchanged; consistent with "last weights exported".
Checkpoint reproducibility: not applicable (no weights).
Train / held-out separation: intact now; the H7 plan is sound in order and needs findings 1, 2, 5 fixed in the rule text.
Evaluation validity and confounds: as above; start-row shift is the main new one.
Local inference performance: not measured.
Replay and fallback: not touched.
Training-run readiness: ready for Saad to decide on the proposal; not ready to run until the rule is committed (step 0), D1 is defined and the start-row choice is made. $0 API, about 85 minutes per arm (estimate).

## Student decision required
none
