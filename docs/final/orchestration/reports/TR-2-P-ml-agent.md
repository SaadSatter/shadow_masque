---
handoff_id: HO-TR-2-P-ml-agent
task_id: TR-2-P
date: 2026-12-04 ET
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR-2-P.md@b8c850f; DECISIONS #210@c4c31e8; TR-1-CONSOLIDATED-REPORT.md@b8c850f; reports/TR-1A-eval.md@23535c0; reports/SD-1-ml-agent.md and backlog/ML_BACKLOG.md@ef65746; reports/TR-XP-results.md@06a3a95; reports/ML-SD1-3-ml-agent.md@21322d3 and ML-SD1-3-eval.md@e3308b5; reports/ML-SD1-6-ml-agent.md and ML-SD1-6-eval.md@8e35b97
source_branch: ml/TR-2-P
source_commit: 8e35b97a2437a81a9d2a5a3bed8675dd2b8204af
reviewed_commit: n/a
verdict: n/a
---

# TR-2-P: ml-agent report

Status: done

## Work completed
Read-only proposal for the second training iteration, written to `docs/final/orchestration/proposals/TR-2-intervention.md`. Recommends one primary intervention: a new scripted training opponent, the lurker (baseline-4 with SEARCH replaced by WAIT), from scratch, TR-1 command with only the opponent mix changed. The exploration/first-sighting reward, the roaming opponent and the entropy floor are evaluated separately (4.1 to 4.3) and not selected. Two cheap read-only checks (no training) support it: the TR-1 checkpoint drew 78 of 80 greedy games against a lurker (40 of 40 starts), and 111 of 160 sampled games.

## Paths
- `docs/final/orchestration/proposals/TR-2-intervention.md`
- `docs/final/orchestration/reports/tr2p/lurk_check.py`, `lurk_sampled.py`, `lurk_checks.out`

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | One primary intervention, candidates compared separately (#210) | yes | proposal sections 1, 4, 5 |
| 2 | Demonstrated vs hypothesis, file@sha | yes | section 2 |
| 3 | Cost, storage under N-2, runtime within 5,400 s | yes (runtime is an estimate, labelled) | 5.2 |
| 4 | Risks, D = 0.5 mismatch, contract changes | yes | 2c, 4.1, 7; contract changes deferred per #210 |
| 5 | Validation with units, four draw starts, dev only | yes (thresholds are proposals) | section 6 |
| 6 | 10-snapshot-game replay condition; versioning provenance | yes | 6.4; 5.2 table |
| 7 | #210: exact command, seed, workers, cap, freeze commit, scratch vs init, mix, code needed, matched comparison, selection rules | yes; freeze commit is a to-be-created commit on `ml/TR-2-I` | 5.1, 5.2, 6.5 |

## Tests run
No suite run: documentation and scratch-script only on the branch (no production file changed). Read-only game runs, development conditions only, no optimiser step:
```
uv run --frozen --extra play --extra train python <scratch>/lurk_check.py     runtime s 64.8
uv run --frozen --extra play --extra train python <scratch>/lurk_sampled.py   runtime s 48.3
```
Results in `reports/tr2p/lurk_checks.out`. The scripts need `sd1_replay.py@ef65746` beside them with its ROOT line pointed at a checkout of 8e35b97.

## Findings
No defects found in the code read. Observed, one checkpoint, no performance claim: greedy TR-1 vs lurker 2/78/0 (n 80); baseline-4 vs lurker 16/30/34; sampled T=1 vs lurker 47/111/2 (n 160, seeds 50000 and 50001).

## Known limitations
The lurker mechanism's effect on the greedy argmax is a hypothesis. Runtime and update-count estimates are projections. Thresholds are post-hoc proposals. One training seed. The mix confounds self-play share. The checks used a scratch lurker class; the repo lurker does not exist yet.

## Unresolved findings
None.

## Requested next action
QA: check the proposal's numbers against `reports/tr2p/lurk_checks.out`, rerun the two scripts (about 2 minutes) and verify the cited sources at their shas. Evaluation Specialist: review the thresholds and the confounds (section 6.5, 7). Orchestrator: take the recommendation to Saad.

## Student decision required
Saad: lever choice, mix and scratch-versus-init, thresholds, and separate approvals for the implementation brief, the training run and any evaluation over 10 minutes (proposal section 9).
