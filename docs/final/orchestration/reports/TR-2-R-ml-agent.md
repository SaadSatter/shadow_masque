---
handoff_id: HO-TR-2-R-ml-agent
task_id: TR-2-R
date: 2026-12-05 ET
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR-2-R.md@32c67e6; RUN-scroll-run-3-record.md@32c67e6; DECISIONS-2026-11-28.md row 212 @32c67e6; TR-1-CONSOLIDATED-REPORT.md@32c67e6; reports/TR-2-I-ml-agent.md and proposals/TR-2-intervention.md at d046f33
source_branch: ml/TR-2-R
source_commit: the commit that holds this file (head of ml/TR-2-R after TR-2-R-r1; the original handoff was 4b7b441, base d046f33)
reviewed_commit: n/a (QA reviewed 4b7b441; Gate 2 reviewed e2019b7)
verdict: n/a
---

# TR-2-R: ml-agent report

Status: done. No training, no H7/H6/held-out file, no weights written, no threshold changed, no merge. The full report is `reports/TR-2-consolidated.md` (same folder). This file is the handoff header and the QA checklist.

## Work completed
- Verified every artifact hash first (all equal the run record; unchanged afterwards).
- Recomputed the six criteria from raw rows with independent code (`reports/tr2r/cmp_an.py`); every number equals `report.json`.
- Wrote `reports/TR-2-consolidated.md` with every #212 item 7 and item 3 element.
- Read-only re-plays (about 2.5 minutes in total): 320 greedy evaluation games (160 per checkpoint) with a guard-sight probe, 27 training-game replays, 45 evaluation-game replays. Every replay matched its stored hashes.

## Headline (no performance claim)
- Claim (#213): "the TR-2 training configuration produced a substantially improved candidate in this single-seed experiment". **Disclosure: 3,018 updates for TR-2 against 324 for TR-1 (9.3x); every TR-1 comparison is confounded with about nine times more training.**
- Overall #212 verdict: **PASS on the pre-registered pooled point estimates** (descriptive start-clustered intervals are weaker: D2 clustered lower bound 36.3% < 38.5%; combat upper bounds 0.144 to 0.148 hearts, 4.6 to 4.7 points, just inside the limits; discovery probes partly trained against; PASS is not deployment or H7 authorisation) (all six criteria pass; measured: D1 33 of 36 starts improved, V7 7 of 8; D2 48.3% vs TR-1 29.6%, Wilson 45.8 to 50.8 vs upper 32.0; draws at p04f, p11l, V7-1 each 0 of 40; greedy losses train 0, V7 1; one failing previously-successful start, p02f; combat hearts +0.008, share>=2 +0.6 points, length 0.68x).
- Wording: improvement associated with the TR-2 opponent distribution in a single training run. Confounds: one seed, self-play 50 to 30, 3,018 vs 324 updates.
- Storage: section 12a of the consolidated report (pointer to `RUN-scroll-run-3-record.md` on `main`).
- Remaining: self-play stalemates after contact (5,416 of 5,471 time-ups, adjacent standing duel in 12 of 12 replays), WAIT lock after finding a passive rival, p02f.

## Paths
- `docs/final/orchestration/reports/TR-2-consolidated.md`, `TR-2-R-ml-agent.md`
- `docs/final/orchestration/reports/tr2r/`: analysis scripts and their outputs (`*.py`, `*.out.txt`, `guard_probe.json`, `standoff_replays.json`, `eval_stalemates.json`)

## Acceptance criteria -> evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Hashes verified first | yes | section 1 |
| 2 | Runtime, updates, macro decisions; completion and integrity | yes | sections 2, 3 |
| 3 | Actual opponent distribution; learning curves; broad greedy; per-opponent W/D/L | yes | sections 4 to 7 |
| 4 | Six criteria with values, overall verdict | yes | section 8 |
| 5 | Matched comparison; absolute discovery beside improved-start counts; rival vs guard; first contact conditional and over all games; start-clustered uncertainty; greedy stalemates; V7-5; common-win n | yes | section 9 |
| 6 | Self-play timeouts before/after sighting; replay analysis of stalemates; >= 10 verified training-game replays incl. self-play | yes | sections 10, 11 (27 of 27) |
| 7 | Weights SHA and provenance (#209) | yes | section 13 |
| 8 | Weaknesses, next action, confounds, wording | yes | sections 0, 12, 15 |
| 9 | No thresholds changed; no training; no H7; replays <= 10 min | yes | about 2.5 min |

## Tests run
```
uv run --frozen --all-extras pytest -q -rfs   (once, on the clean tree at 206b129; not re-run at 4b7b441 or later, the diff since is documents only)
3448 passed, 33 skipped, 7 xfailed, 21 warnings in 875.44s (0:14:35)
```
The change is documents and analysis scripts only; no source or test file changed.

## Findings
- [minor] The stored comparison rows hold only the rival sight; the guard-sight contrast is greedy-only (160 games per checkpoint re-played with an extra read-only probe, all hashes matched). The sampled arm has no guard data.
- [minor] The start-clustered lower bound of the learner-initiated share for TR-2 (36.3%) is below the 38.5% criterion; the criterion applies to the pooled point estimate and passes (48.3%). QA/Gate 2 should decide how to read this.
- [minor] Sampled combat criterion passes on point estimates; start-clustered upper bounds are 0.148 (limit 0.15) and 4.6 points (limit 5).
- [minor] 26% of training games repeat another game's trace hash (policy entropy 0.15); sampled replicates are not independent games (p02f: 9 of 40 are one identical game).

## Known limitations
Single seed; TR-2 trained 9.3x more updates than TR-1; V7 and training starts are development starts; no H7; guard sight greedy-only; the quartile and bootstrap intervals are descriptive.

## Unresolved findings
none from this task.

## Requested next action
QA: verify `reports/TR-2-consolidated.md` against `RUN-scroll-run-3-record.md`, the run folder and `TR2-cmp` (re-run `reports/tr2r/cmp_an.py`, `log_an.py`, `log2.py`; optionally re-run `standoff.py`, `guard_probe.py greedy-wait greedy-b4`, `eval_stalemates.py`). Then Evaluation Specialist (Gate 2), then orchestrator (Gate 3).

## Student decision required
none.
