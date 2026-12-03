---
handoff_id: HO-TR-1-ml-agent
task_id: TR-1
date: 2026-12-03 ET
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: reports/TR-1-eval.md@7fda35f; docs/final/orchestration/tasks/TR-1.md@1ddc619; DECISIONS-2026-11-28.md #196-#204 (origin/main f424454); reports/M3-F-eval.md, M3-F-ml-agent.md, M5-eval.md, M5-ml-agent.md; PROTOCOL-E1-revised.md; RL_POLICY.md; T28-prep-final.md
source_branch: ml/TR-1
source_commit: 1ff9361 (spec r1; first version 706aa22)
reviewed_commit: n/a
verdict: n/a
---

# TR-1: ml-agent report

Status: done (documents plus timing measurement; no training)

## Work completed
Created `ml/TR-1` from dfdfa23 and merged locally `origin/gate/M4-FA-c2-qa` (e09a88b) and `origin/gate/M5-eval` (53f83f6) (merge c1f7389, no conflicts). Wrote the specification covering the six items of the brief, each with a source and `[A]/[P]/[M]` labels. Measured rollout timing with an untrained, never-updated learner (no `ppo.update`, no training run, no H7, no `--live`).

## Paths
- `docs/final/orchestration/proposals/TR-1-training-spec.md` (706aa22)
- Scratch only, not committed: timing script and a `max_iters=0` trainer output in the session scratchpad.

## Revision r1 (after TR-1-eval.md@7fda35f)
Spec changed: seed 0 relabelled [A] (#183), only the folder name is [P]; learning-signal caveat (about 75% baseline-4 in updates 1 to 5, about 25% after) with the constant-opponent greedy series required beside it, labelled diagnostic; final check stated not comparable with run 1's 120/128, and ledge pairs checked in code (training starts from `train_distribution.json`, not validation or held-out); about 5,000 updates restated as about 4,600 with the broad pass, an upper bound; cap checked between updates, broad pass and final check outside it, 300 s margin to 5,400 s, recommendation to keep 5,100 s; `git status --short` record step before and after the run. Documents only.

## Key results
Exact command (proposal [P] for seed and folder):
```
uv run --frozen --extra play --extra train python -m tools.rl.train --out tools/rl/logs/scroll-run-2 --seed 0 --seconds 5100 --workers 2 --opponent-mix baseline=25,baseline-disguise=15,baseline-weapon=10,snapshot=50 --broad-eval-every 25 --broad-eval-seeds 1
```
Measured (2 workers, load 3.6 to 8, untrained learner, rollouts only): 0.78 s per 16 training episodes + 0.22 s per 8 eval episodes, about 1.0 s per update excluding the optimiser (lower bound); broad pass 2.85 s per 64 duels (0.11 s per update amortised); `max_iters=0` export plus 128-duel final check 9.5 s. Updates within 5,100 s: about 5,000 at 1.0 s (lower bound); about 1,500 to 1,670 at run 1's 3.06 s per update; about 660 to 730 at the M3 estimate of 7 s. All clear the 100-update floor. The optimiser step cost is not measured.

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Exact command, defaults listed from code | yes | spec section 1 (`TrainConfig`, `config.json` of a zero-update call) |
| 2 | Throughput from zero-update/timing only | yes, partial | spec section 2; optimiser not measured by design |
| 3 | Floor and validation criteria, new ones marked | yes | section 3; three [P] proposals |
| 4 | Selection and export rules consistent with E1 | yes | section 4 |
| 5 | #204 item 2 summary contents | yes, with a gap | section 5: `summary.json` lacks these fields; `log.jsonl` has them; reporter script proposed |
| 6 | Provenance and rollback | yes | section 6 |

## Tests run
None. Full suite not run (orchestrator holds the slot). Only `tools.rl.train.train(max_iters=0)` and a rollout timing script ran.

## Findings
- [minor] `tools/rl/logs/` is not git-ignored (`git check-ignore` empty); a run's output could be committed by accident. Spec says to keep it uncommitted.
- [minor] `summary.json` records `commit` but not whether the tree was dirty; cleanliness has to be checked by hand.
- [minor] `summary.json` does not hold the #204 item 2 fields; they must be derived from `log.jsonl`.
- Time figures are lower bounds from an untrained learner under a loaded machine; they are not a forecast of a real run.

## Known limitations
Optimiser cost, trained-policy episode length and trained-policy broad-pass cost are unmeasured. The run commit will differ from c1f7389; section 6 requires a diff check.

## Unresolved findings
The three minor findings above; none blocks the spec.

## Requested next action
QA, then evaluation-specialist, then Gate 3: read `docs/final/orchestration/proposals/TR-1-training-spec.md` at the commit this report names under `consumed`. Check section 1 against `build_parser` at c1f7389 and section 2 arithmetic.

## Student decision required
none from this report. Open items for Saad are listed at the end of the spec (seed and folder, cap, reporting proposals, an optional timing run with optimiser steps).
