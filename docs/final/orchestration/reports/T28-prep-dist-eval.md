---
handoff_id: HO-T28-prep-dist-evaluation-specialist
task_id: T28-prep (Step A)
date: 2026-11-30 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/T28-prep.md@5ad7597; decisions #164-#172 (DECISIONS-2026-11-28.md@5ad7597); reports/T28-fix4-prop-eval.md@263ed10; proposals/T28-retrain.md@0e63b4a
source_branch: eval/T28-prep-dist
source_commit: 263ed10 (base; this report's own commit is the branch tip, recorded by the receiver)
reviewed_commit: n/a
verdict: n/a (producer step; proposal for Saad, review is Step C)
---

# T28-prep Step A: evaluation-specialist report (start distribution)

Status: done.

## Work completed
1. Read the brief, decisions #164-#172, the T28-fix4-prop review and the amended retrain proposal.
2. Built a map-only connectivity check over the 30 x 6 world and classified every walkable cell by stratum and reachability.
3. Proposed a training start distribution with ground and ledge starts, weights, a deterministic selection rule with its own hash tag, and proof of separation from H6 and the H7 / validation pool.
4. Wrote `docs/final/orchestration/proposals/T28-start-distribution.md`. Did not generate, hash-order or seal H7 or validation starts.

## Paths
New: `docs/final/orchestration/proposals/T28-start-distribution.md`, this report, and under `evaluation/t28prepdist/`: `reach_counts.py`, `propose_training_set.py`, `check_separation.py`, `train_distribution.json`, `__init__.py` and the three `.out` files. No production code, test, trainer, encoder or criterion changed.

## Acceptance criteria to evidence
| # | Criterion (brief, Step A) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Candidate sets covering ground and valid upper-ledge starts | Yes | Proposal 4.1; 16 pairs, 28 cells (12 new ledge cells) |
| 2 | Weights | Yes | 1/3 each of ground-ground, ground-ledge, ledge-ledge; ledge slots 50 % |
| 3 | Reachability check, map only | Yes | Proposal 3; `reach_counts.out` |
| 4 | Strict separation from H6 and the H7 candidate pool, disjoint cells and configurations | Yes, for cells; configurations by construction | Proposal 5; `check_separation.out`. Posts: training uses default posts only |
| 5 | Counts from read-only scripts; H7 not generated or sealed | Yes | Scripts count and propose training starts only |

## Tests run
```
python3 evaluation/t28prepdist/reach_counts.py          -> exit 0
python3 evaluation/t28prepdist/propose_training_set.py  -> exit 0 (wrote train_distribution.json)
python3 evaluation/t28prepdist/check_separation.py      -> exit 0 (all asserts held)
shasum -a 256 evaluation/heldout/H6.json -> d013152a84aed5d6ddf189a306e1dfa66f8b178a68dde2f6d5039684e82a5266
evaluation/heldout/ledger.jsonl: 1 row
```
`uv run pytest -q` was not run: no production code or test changed.

## Findings
1. **Every used cell is ground.** All 40 used cells (training, default, scenarios, H6) are room-row-2 cells; 91 of the 96 free cells are ledges. H7 will be about 95 % ledge whatever is trained. Hence 50 % ledge slots in training (the only way to train the stratum H7 mostly measures).
2. **Ground-floor H7 is not possible.** Only 4 (strong) or 5 free ground cells remain, and reusing H6 or training cells would break the separation. The result must be tabulated by stratum and must not claim ground-floor generalisation.
3. **Ledges are never dead ends.** All 91 upper and mid cells are strongly connected to the trunk without jumps (climb and drop edges). 10 ground cells in rooms 4 and 5 need a jump over the spike; 3 of them are existing training starts.
4. **Cell-disjoint is not neighbourhood-disjoint.** 19 of the 83 pool cells are one column from a training cell on the same row. Option S2 removes them (pool 64, 21 disjoint pairs against 16 needed). Saad's choice.
5. **Training never varies guards** (default two posts, world row 5). H7's unseen guard layouts therefore remain untrained; extra guard layouts are optional and not proposed in the same run as the start-row change.
6. **Old training pairs are closer than H7 pairs** (5 of 8 under 9 columns). Disclosed.

## Known limitations
The movement graph is the baseline's room model extended to the world, not the engine. It ignores plates closing gates and guard sight on routes. It is optimistic on traps and conservative on jumps. The proposal asks Step B for an in-engine load test of every pair. Frozen training cells were not re-verified in the engine here. The ledge tuning scenarios are a rule only; none were authored.

## Unresolved findings
- [Saad's choice] ledge share (50 %), pair mix, S2 keep-out, extra guard layouts, adding 8 ledge tuning scenarios.
- [Step B] items in proposal section 6.

## Requested next action
Tech Lead (Step B): branch `task/T28-prep` from this branch's report commit; take proposal sections 4 to 6 into the rule inputs and trainer start list. Orchestrator: no training; carry the choices table (proposal 9) to Saad with the final proposal.

## Student decision required
none

## Gate 2 headings
Leak findings: none (nothing observation-side touched; the scripts read maps and used-cell lists only).
Baseline fairness: unchanged; "baseline-4 (path margin 1)".
Reward and training method: unchanged. Last weights exported, no checkpoint chosen by score. Only the start list changes (Step B).
Checkpoint reproducibility: not applicable (no weights). The training-set rule is deterministic (`tr|` hashes) and reproduces `train_distribution.json`.
Train / held-out separation: T cells and H6 cells are disjoint; new cells are disjoint from every used cell; H6 hash and ledger unchanged; H7 not generated.
Evaluation validity and confounds: H7 almost entirely ledge; guard layouts not trained; neighbouring cells; effective n unchanged from the earlier review.
Local inference performance: not measured; nothing trained.
Replay and fallback: not touched.
Training-run readiness: not ready to run (Step B, Step C and Saad's explicit approval, #172). $0 API.

New training cells (room, row, col, facing), for the record:
- LL1 (3,0,0,+1) vs (6,0,0,+1); LL2 (4,1,9,-1) vs (3,1,5,-1); LL3 (2,0,0,+1) vs (5,1,0,+1); LL4 (6,1,4,-1) vs (5,0,6,-1)
- GL1 (1,2,2,+1) vs (2,1,9,-1); GL2 (3,2,6,-1) vs (4,0,8,-1); GL3 (2,2,6,-1) vs (1,0,4,-1); GL4 (6,2,6,-1) vs (1,1,5,+1)
