---
handoff_id: HO-M4-T-ml-agent
task_id: M4-T
date: 2026-12-03 ET
from: ml-agent
to: evaluation-specialist
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/M4-T.md@45367f5; reports/M4-ml-agent.md@55dd346; proposals/M4-stalemate.md@55dd346; reports/M4-eval.md@8e1e447; backlog/ML_BACKLOG.md@55dd346 (ML-D11 and related entries; file lives on ml/M4); proposals/E1-revised.md@f05a7ab; decision #202 (DECISIONS-2026-11-28.md@45367f5)
source_branch: ml/M4-T
source_commit: 852d1d7 (base; documents only, this report's own commit is recorded by the next reader)
reviewed_commit: n/a
verdict: n/a
---

# M4-T: ml-agent report

Status: done. Read-only proposal. No code, weights, reward, architecture, action-interface or gameplay change; no training or optimiser step; nothing read or run under `evaluation/heldout/**`; no H7; no scratch script written.

## Work completed
- Read the five consumed documents at their commits and decision #202.
- Wrote `proposals/M4-decision-table.md`: a demonstrated-versus-hypothesis summary, a ranked table for options A to G (evidence with file@sha, benefit, cost, risks, validation, retrain yes/no, what ships), a controlled stochastic-inference experiment spec (matched dev conditions, pre-fixed seeds 30000 to 30015, separate greedy reporting, seeded stateless sampler, seven-item replay verification), and a recommended order.
- No new measurement: every number is quoted from M4-R, M4-E or E1-R with its conditions.

## Paths
- `docs/final/orchestration/proposals/M4-decision-table.md`
- `docs/final/orchestration/reports/M4-T-ml-agent.md` (this file)

## Ranked table (summary)
| Rank | Option | One-line basis | Retrain | Changes shipped |
| --- | --- | --- | --- | --- |
| 1 | F, per-opponent greedy and sampled logging | Demonstrated blind spot (ML-D2, ML-D11); no policy change | No | No |
| 2 | A, seeded sampling | Demonstrated cycle and same-weights gap; draws 24 to 6 to 14 of 384 for 1 to 6 added losses; net points within noise | No | Inference if adopted (conflicts with #202 D5) |
| 3 | C, loop-breaking sampling | Targets the cycle; no trustworthy evidence (detector unconfirmed, E4) | No | Inference |
| 4 | G, last-seen memory, loop feature, pursue macro | Limits demonstrated; causal link hypothesis; contract change | Yes | Weights/contract (CQ-1) |
| 5 | D, entropy floor | Hypothesis; draw games show top-probability 0.87 | Yes | Weights |
| 6 | E, victory-over-draw reward | Hypothesis with partial counter-evidence; rewards frozen (#189) | Yes | Weights |
| 7 | B, epsilon-random | Measured no effect (22 vs 24 draws of 384) | No | Inference |

## Acceptance criteria -> evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | One row per option A to G with evidence (demonstrated vs hypothesis, file@sha), benefit, cost, risks, validation, retrain, shipped change | Yes | proposal sections 1 and 2 |
| 2 | Ranked by directness to a demonstrated weakness | Yes | section 2, ranking rule |
| 3 | Sampling experiment: matched dev conditions, pre-fixed seeds, separate from greedy, replay verification | Yes | section 3.1 to 3.7 |
| 4 | Never H7; no inference mode chosen with H7 | Yes | sections 3.7, 4 |
| 5 | No code outside optional scratch; no reward/architecture/action/gameplay change; no training | Yes | header; only two docs added |

## Tests run
None. Documents only; no code changed, so the full suite was not run (#190). Nothing in the proposal was executed.

## Findings
- [note] The consumed ML_BACKLOG.md is not on the `experiment/scroll` base (`852d1d7`); it was read at `55dd346` on `ml/M4`. The orchestrator may want ML-D11 and ML-S10 to S12 carried to the integration branch.
- [note] Under #202 D5 (sampled "not deployable"), options A to C are experiments only; the table says so and does not propose shipping any.
- [note] Seed disjointness of 30000 to 30015 from the sealed seed key ids is asserted for the Evaluation Specialist to check; I did not read any held-out file.
- No factual correction to M4-R was needed beyond M4-E's E1 and E2 (wording), which I did not edit here.

## Known limitations
- All quantitative claims come from one checkpoint on an obsolete line (run-1 weights at `f08c1a8`), dev tuning scenarios, one scripted opponent; the table cannot say how a scroll-line checkpoint behaves.
- The sampler spec is untested design; cross-platform float determinism is flagged, not checked.
- B and C rows rest on single parameterisations and one seed set (M4-E E4).

## Unresolved findings
None blocking.

## Requested next action
Evaluation Specialist: review `proposals/M4-decision-table.md` at the commit of this report on `ml/M4-T` (demonstrated/hypothesis labels, the ranking, the experiment design, seed disjointness). Orchestrator: Gate 3, then take sections 4 and 5 of the proposal to Saad.

## Student decision required
Yes, unchanged from M4: whether to pursue any of A to G, whether to reverse #202 D5 for any sampled mode, and whether to approve an implementing brief for the sampler experiment. Not answered here.
