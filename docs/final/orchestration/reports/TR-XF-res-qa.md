---
handoff_id: HO-TR-XF-res-qa-qa
task_id: TR-XF-res-qa
date: 2026-12-04
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR-XF-res-qa.md@66748ca ; docs/final/orchestration/RUN-TR-XF-record.md@66748ca
source_branch: gate/TR-XF-res-qa
source_commit: 5ad4b04d8838660f16bb573858342e0b90735945 (base; tests and this report are in the commit that follows it)
reviewed_commit: 5ad4b04d8838660f16bb573858342e0b90735945
verdict: ACCEPT WITH NOTES
scope: Independent recompute of the TR-XF results from rows.jsonl (post-hoc criteria, #210/#211); no games re-run
next_action: Evaluation Specialist interpretation review, then orchestrator Gate 3
student_decision_required: no
---

# TR-XF-res-qa: qa report

Status: done

## Work completed
Verified the three SHA-256s on file, then recomputed every figure the brief lists from `rows.jsonl` with an
independent script (`tests/test_trxf_results_recompute.py`; it does not import `evaluation/`). Every recorded
number reproduces. No games were run. Output dir (read-only, outside git):
`/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-xp-runs/TR-XF-5ad4b04`.

## Paths
- `tests/test_trxf_results_recompute.py` (new; skips if the output dir is absent; `python tests/test_trxf_results_recompute.py` prints the tables below)
- this report

## Acceptance criteria → evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Three SHA-256s match the record | Met | rows.jsonl c6763584…1784, report.json 69f328e3…58c4, replay-full.json 97164b74…179d, all equal (`shasum -a 256`; `test_hashes`) |
| 2 | Per start/seat W/D/L recomputed | Met | 3,000 rows (S1 1,408, S05 1,408, G 184 incl. 80 repeats); draw-start table below; the draw-start cells match `report.txt`; collateral checked in aggregate (win rates, loss and draw totals, newly-failing starts), not cell by cell |
| 3 | Criterion (a) rates and pass count | Met (reproduces) | S1 passes 2 of 4, S05 0 of 4; need 3. Not met for either arm. Table below |
| 4 | Criterion (b) newly failing | Met (reproduces) | S1: p07f, p08l, p10l; S05: V7-3, p07f; of 35 starts with greedy bad rate 0 |
| 5 | Competitive cost | Met (reproduces) | collateral seat-equal win rate greedy 0.9861, S1 0.9592, S05 0.9705 |
| 6 | Aborts (E1) | Met | 0 aborted rows in all arms; non-win reasons only `draw:time_up` 335, `won:A` 31 / `won:B` 34 (loss rows) |
| 7 | SEARCH share, first-sight, WAIT-lock | Met (reproduces) | tables below |
| 8 | Wilson 95 % per draw-start seat (E6) | Met | table below |
| 9 | Starts excluded from (b) (E5) | Met | one: V7-6 (greedy lost its single seat-B game; seat-equal bad rate 0.5). 35 of 36 non-draw starts qualify |
| 10 | replay-full.json passed; F3 text | Met | `passed: true`, no failures or skips; rows_checkpoint, rows_complete (3000/3000), rerun, recorded_outcome, replay_without_policy, fresh_processes (PYTHONHASHSEED 1, 2) all true; 849 of 3,000 replayed; F3 text in report.txt reads "Outcomes of non-replayed rows were not independently re-derived; only replay-set rows had result, reason, status and fallback counts checked." |

## Draw starts (n per seat: greedy 4, S1 32, S05 32; seat-equal draw rate)
| Start | G | S1 | S05 | (a) pass S1 / S05 (< G/2) |
| --- | --- | --- | --- | --- |
| p04f | 1.000 | 0.859 | 1.000 | no / no |
| p11l | 1.000 | 0.594 | 0.875 | no / no |
| V7-1 | 0.500 | 0.203 | 0.297 | yes / no |
| V7-5 | 0.500 | 0.078 | 0.359 | yes / no |

Per seat W/D/L, draw rate, Wilson 95 % interval on the draw rate (E6), SEARCH share of no-figure picks,
first-sight frequency, WAIT-lock (macro = input in every case):

| Start seat arm | W/D/L | draw | Wilson 95 % | SEARCH | first sight | WAIT-lock |
| --- | --- | --- | --- | --- | --- | --- |
| p04f A G | 0/4/0 | 1.00 | .510-1.00 | 0.000 | 0.00 | 0/4 |
| p04f A S1 | 4/28/0 | .875 | .719-.950 | 0.027 | 0.34 | 0/32 |
| p04f A S05 | 0/32/0 | 1.00 | .893-1.00 | 0.005 | 0.00 | 0/32 |
| p04f B G | 0/4/0 | 1.00 | .510-1.00 | 0.000 | 0.00 | 0/4 |
| p04f B S1 | 5/27/0 | .844 | .682-.931 | 0.022 | 0.28 | 0/32 |
| p04f B S05 | 0/32/0 | 1.00 | .893-1.00 | 0.004 | 0.00 | 0/32 |
| p11l A G | 0/4/0 | 1.00 | .510-1.00 | 0.000 | 0.00 | 4/4 |
| p11l A S1 | 13/18/1 | .562 | .393-.718 | 0.043 | 0.50 | 0/32 |
| p11l A S05 | 3/29/0 | .906 | .758-.968 | 0.018 | 0.16 | 0/32 |
| p11l B G | 0/4/0 | 1.00 | .510-1.00 | 0.000 | 0.00 | 4/4 |
| p11l B S1 | 12/20/0 | .625 | .453-.771 | 0.041 | 0.56 | 0/32 |
| p11l B S05 | 4/27/1 | .844 | .682-.931 | 0.020 | 0.22 | 0/32 |
| V7-1 A G | 4/0/0 | 0.00 | .000-.490 | 0.000 | 1.00 | 0/4 |
| V7-1 A S1 | 25/1/6 | .031 | .006-.157 | 0.185 | 1.00 | 0/32 |
| V7-1 A S05 | 30/0/2 | .000 | .000-.107 | 0.103 | 1.00 | 0/32 |
| V7-1 B G | 0/4/0 | 1.00 | .510-1.00 | 0.005 | 0.00 | 0/4 |
| V7-1 B S1 | 20/12/0 | .375 | .229-.547 | 0.041 | 0.94 | 0/32 |
| V7-1 B S05 | 12/19/1 | .594 | .423-.745 | 0.025 | 0.94 | 0/32 |
| V7-5 A G | 0/4/0 | 1.00 | .510-1.00 | 0.000 | 0.00 | 4/4 |
| V7-5 A S1 | 26/5/1 | .156 | .069-.318 | 0.054 | 0.94 | 0/32 |
| V7-5 A S05 | 8/23/1 | .719 | .546-.844 | 0.016 | 0.28 | 0/32 |
| V7-5 B G | 4/0/0 | 0.00 | .000-.490 | 0.000 | 1.00 | 0/4 |
| V7-5 B S1 | 32/0/0 | .000 | .000-.107 | 0.294 | 1.00 | 0/32 |
| V7-5 B S05 | 31/0/1 | .000 | .000-.107 | 0.113 | 1.00 | 0/32 |

WAIT-lock on the four draw starts: greedy 12 of 32 draw-start games (p11l A and B, V7-5 A, all 4 of 4);
S1 and S05 0 of 256 each. Collateral: greedy 2 of 72 games, S1 0 of 1,152, S05 0 of 1,152. Aggregate
collateral SEARCH share of no-figure picks: greedy 0.004, S1 0.060, S05 0.042; first-sight frequency greedy
0.917, S1 0.939, S05 0.931.

Criterion (b) detail (greedy bad rate 0 on all three; rows are the sampled arm's 32 games):
- S1 p07f: 26 W / 6 D (seat A 16 W; seat B 10 W / 6 D).
- S1 p08l: 26 W / 2 D / 4 L (A 12/1/3; B 14/1/1).
- S1 p10l: 27 W / 1 D / 4 L (A 13/0/3; B 14/1/1).
- S05 V7-3: 27 W / 5 L (A 16 W; B 11 W / 5 L).
- S05 p07f: 23 W / 9 D (A 15/1/0; B 8/8/0).
The effect is concentrated in one seat in p07f (both arms) and V7-3 (S05).

Competitive cost: sampled losses over all 3,000 mains: S1 38, S05 25. Of these, collateral only: S1 30
(plus 17 draws), S05 19 (plus 15 draws); the remainder are on the draw starts.

## Tests run
```
python3 tests/test_trxf_results_recompute.py          (prints the tables above)
python3 -m pytest -q tests/test_trxf_results_recompute.py
2 passed in 0.09s
```
The full suite was not run: this task changes no production code and the brief asks only for the recompute.

## Findings
No blocker or major. Nothing in the recorded results fails to reproduce.
- [minor] `RUN-TR-XF-record.md`, cost line: "(38 sampled losses)" and "(25)" are totals over all starts
  including the draw starts, not collateral only (collateral: 30 and 19). Reproduce: `report.json`
  `competitive_cost.*.sampled_losses` counts every main row of the arm; my script gives collateral 30/19.
  Wording only; the win rates are collateral-only and correct.
- [minor] Greedy reference is thin on the collateral starts (one game per seat). "Previously successful"
  therefore rests on single games; V7-6 is the one start excluded (greedy lost seat B). The record does not
  state V7-6 as excluded. Criterion (b) fails or passes sampled arms against that single-game baseline.
- [minor, for the interpretation review] Criterion (a) is seat-equal and mixes seat asymmetries: for V7-1 and
  V7-5 greedy is a perfect win in one seat and a perfect draw in the other, so "half of greedy" (0.25) is
  met by S1 mainly through seat A/B patterns shown above. S1 V7-1 seat B (0.375, CI .229-.547) and S05 seat A
  V7-5 (0.719) remain drawn most of the time. S05 misses the V7-1 threshold by 0.047 (0.297 vs 0.25).
- [info] p04f: S05 draws 32 of 32 in both seats with first-sight 0.00, the same as greedy; S1 sight 0.28-0.34.
  The p04f and p11l thresholds fail with the S1 interval excluding the 0.5 line on p04f (upper .95 / .93
  against 0.5 for the seat rate) and straddling it on p11l seat-by-seat (A .393-.718, B .453-.771).

## Known limitations
- Replay covered 849 of 3,000 rows (F3 text says so); non-replayed outcomes were not re-derived here either:
  my recompute checks arithmetic over the recorded rows, not the games.
- One platform and Python build (macOS-26.5.2-arm64, Python 3.13.5).
- Post-hoc criteria, as labelled in report.txt; no H7 claim.

## Unresolved findings
None blocking.

## Requested next action
Evaluation Specialist interpretation review on rows at `/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-xp-runs/TR-XF-5ad4b04` (read-only) with this report; then orchestrator Gate 3.

## Student decision required
None.

## Not checked
No games re-run (brief). Full pytest suite not run. Harness code at 5ad4b04 not re-audited (that was TR-XF-qa).
