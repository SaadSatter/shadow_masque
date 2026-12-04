---
handoff_id: HO-TR-2-P-ml-agent
task_id: TR-2-P
date: 2026-12-04 ET
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR-2-P.md@b8c850f; DECISIONS #210@c4c31e8; TR-1-CONSOLIDATED-REPORT.md@b8c850f; reports/TR-1A-eval.md@23535c0; reports/SD-1-ml-agent.md and backlog/ML_BACKLOG.md@ef65746; reports/TR-XP-results.md@06a3a95; reports/ML-SD1-3-ml-agent.md@21322d3 and ML-SD1-3-eval.md@e3308b5; reports/ML-SD1-6-ml-agent.md and ML-SD1-6-eval.md@8e35b97; tasks/TR-2-P-r1.md and tasks/TR-2-P-eval.md@9cb730f; reports/TR-2-P-qa.md@1a99099; reports/TR-2-P-eval.md@137868c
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

## r1 revision (brief `tasks/TR-2-P-r1.md@9cb730f`, base 137868c)

handoff_id: HO-TR-2-P-r1 · to: qa · reviewed_commit: n/a (the commit carrying this section is the head of `ml/TR-2-P`; its sha is in the final message)

### Work completed
Revised `docs/final/orchestration/proposals/TR-2-intervention.md` in place. No code, no training, no H7, no held-out file, no weights. One read-only timed slice (below).

### Conditions applied
| Condition | Where | What changed |
| --- | --- | --- |
| E1 paired table, Wilson | 6 intro, 6.5 | paired by start against TR-1, Wilson 95% on every rate, intervals stated (0 of 20: 16.1%, 0 of 40: 8.8%) |
| E2 one-seed reading | 11 | pass is mix-associated and one-replicate; fail not retried |
| E3 (D1 to D3) | 6.1 | sampled TR-2 against sampled TR-1 on identical seeds; at least one V7 start with headroom among the 3 of 4; greedy arm is a paired outcome table, no rate |
| E4 (D4, D5) | 6.2 | cell-count metric replaced by (a) distance-closing before first sight, (b) WAIT-only opponent probe, (c) distinct new cells, (d) SEARCH share; lurker stratum diagnostic only, former gate withdrawn |
| E5 (D6, D8) | 6.3 | identical seeds, Wilson intervals, hearts lost per win limit (25% above TR-1) |
| E6 (D7) | 6.3, 9 | gate is baseline-4; specialists on the greedy 248 set; sampled collateral over specialists is a costed option |
| E7 | 6.5 | corrected cost, timed slice, quoted-approval requirement |
| N3 | 1, 5 | "learner initiates first contact"; the lurker keeps FOLLOW, STRIKE chase and CLIMB |
| Rollback | 10 | new section |
| Risk 1 mechanism, V7 post-hoc | 7 | memoryless-mixture mechanism, mix share as the dial; new risks 8 and 9 |
| Self-play-only control | 9 item 5 | option with cost |
| 14-item table | 12 | each #210 item mapped to a section |

### Corrected evaluation cost
Measured 0.30, 0.39 and 0.43 s per game. Baseline-4 collateral total 4,488 games: about 22, 29 and 32 minutes. With specialists in the sampled collateral, 10,248 games: about 51, 67 and 73 minutes. Self-play-only control: about 85 minutes of training plus 19 to 27 minutes of evaluation. All over the 10-minute rule, so Saad's quoted approval is needed first. These are projections from per-game times; no full block was run.

### Timed slice (read-only)
`lurk_sampled.py` with the seed loop cut to seed 50000, harness `sd1_replay.py@ef65746` with only its ROOT line changed to this worktree (repo at 137868c), checkpoint SHA-256 verified by `load_net`:
```
sampled T=1 vs lurker W/D/L 22 56 2 n 80
conditions with at least one decisive replicate: 24 of 80
win frames median 1407
runtime s 34.3   (0.43 s per game; load average 8 to 10 at the time)
```
A timing check, a one-seed subset of the existing 160-game table, not a new result. The scratch scripts are outside the repo.

### Tests run
None beyond the slice. Documentation-only change (the proposal and this report); no production or test file touched, so the full suite was not run.

### Known limitations
Thresholds are post-hoc proposals. The TR-1 values for metric (a) and for hearts lost per win are not yet known and must be measured by the TR-2-I diagnostics tool before freezing. Metric (a) assumes the diagnostics replay exposes positions and handles cross-room distance; unverified until the tool exists. The WAIT-only probe is a new evaluation reference needing `MACROS.md` disclosure. The count and grouping of the 14 items follow the brief's transcription, not the directive (QA N1).

### Unresolved findings
None new. QA N1 (directive not in repo) stays with the orchestrator.

### Requested next action
QA: check sections 6 and 9 to 12 against E1 to E7 and N1 to N4, and the cost arithmetic. Then Gate 2 re-review of section 6 and the section 12 table. Orchestrator: take the recommendation and the section 9 decisions to Saad.

### Student decision required
Saad: as proposal section 9 (lever, mix, thresholds, approvals, optional self-play-only control, specialists in the sampled collateral).
