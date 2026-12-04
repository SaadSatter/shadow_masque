---
handoff_id: HO-TR-XF-qa
task_id: TR-XF
date: 2026-12-04 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: reports/TR-XF-plan.md@5ad4b04 (eval/TR-XF); tasks/TR-XF-qa.md@f5fb698; DECISIONS-2026-11-28.md #210@f5fb698
source_branch: gate/TR-XF-qa
source_commit: the gate branch head holding tests/test_TRXF_qa.py and this report (see the final message)
reviewed_commit: 5ad4b04d8838660f16bb573858342e0b90735945
verdict: ACCEPT WITH NOTES
scope: Gate 1 on the TR-XF follow-up harness and plan against #210
next_action: orchestrator may execute the plan under the 600 s cap on a quiet machine; read note N2 first
student_decision_required: no
---

# TR-XF: QA report

Status: done. The full experiment was not run, no fresh-seed game was played (the slice rerun used shifted seeds 41000+), no H7, no paid call.

## Work completed
Read the plan and `evaluation/greedy_vs_sampled_xf.py`, diffed against base 8e35b97, ran the full suite, reran the timed slice, and added `tests/test_TRXF_qa.py` (16 tests, independent of the worker's, all pass). No production code or existing test touched.

## Paths
`tests/test_TRXF_qa.py`; this report. Reviewed diff vs 8e35b97: only `evaluation/greedy_vs_sampled_xf.py`, `evaluation/xf_plan/{gate,slice}.json`, `tests/test_TRXF_harness.py`, the plan report. `evaluation/greedy_vs_sampled.py` (TR-XR) and `tests/test_TRXR_runner.py` are byte-unchanged (empty diff; also asserted by a test).

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Start = unit, seats = conditions, seeds = replicates | Met | `build_report` selects by start, rates are seat-equal (`_seat_equal`); test `a_rate_is_seat_equal_not_pooled_even_with_unequal_seat_samples` |
| 2 | Draw rate criterion: sampled < half greedy, strict, seat-equal | Met | `test_a_exactly_half_fails_and_just_below_passes` (0.5 vs 1.0 fails, 15/32+16/32 passes); zero-greedy flagged not evaluable |
| 3 | At least 3 of 4 draw starts | Met | `test_a_needs_three_of_four...`; primary arm S1, S05 reported |
| 4 | Draw starts p04f, p11l, V7-1, V7-5, both seats, >=20 (32) per seat per sampled arm, not pooled | Met | `test_every_condition_has_exactly_the_decided_replicates`: 8 draw conditions x 32 distinct seeds per sampled arm; cells in the report are per start, seat, arm |
| 5 | Collateral: every other start, both seats, >=16 | Met | same test: 72 conditions x 16 |
| 6 | 10-pp combined draw+loss rule, previously successful starts only, draws and losses separate | Met | `test_b_ten_point_boundary_is_inclusive...` (exactly 10 pp counts; 3.1 pp does not; loss-only and draw-only both count; `sampled_draw`/`sampled_loss` reported apart); draw starts excluded |
| 7 | Post-hoc label; F3 wording | Met | `test_label_and_f3_text_are_in_the_report` |
| 8 | Fresh seeds 40000-40031, disjoint from 30000-30015, training logs, public seeds | Met, public seeds by key only | exactly range(40000,40032) used; no overlap with known ranges; no other tracked .py/.json uses 400xx; check refuses a clash (test). Public seeds are not enumerable (disclosed by the worker; unverifiable here) |
| 9 | Six measures present | Met | `Probe.summary` and `_metrics`: W/D/L per start/seat/arm; SEARCH share of no-figure picks; first-sight frequency and mean frames; WAIT-lock (macro and input, last 600 frames); new failures (b); competitive cost (collateral win rate, mean frames, losses, aborts) |
| 10 | Instrumentation does not change trace hashes | Met | worker's test (instrumented = plain = TR-XR for G, S1, S05) plus my probe test: answer returned unchanged, observation not mutated; gate item `same_process` passed on the real checkpoint (gate.json) |
| 11 | TR-XR unedited | Met | empty diff, test |
| 12 | No experiment-seed games played | Met | slice seeds are 41000+ and a test proves disjointness from 40000-40031; my slice rerun used the same shifted plan; rows.jsonl never produced |
| 13 | Slice projection reproducible; 600 s refusal works | Met | I reran `slice` on the real checkpoint: 29.6 s wall, parallelism 6.51, projected 412.3 s (stored: 413 s), non-win shares identical (0.631 / 0.028), ideal 335.6 s. Projection re-derives exactly from the stored measurements (test). `run` returns 2 for no gate, other-weights gate, no slice, and projected 600.01 s, with no rows written (test) |
| 14 | Worker additions acceptable | Accepted | see below |

Worker additions: (1) 4 greedy seeds per draw-start seat: accepted. #210 compares rates and a one-game greedy "rate" is degenerate; it adds 24 games and repeats are excluded from rates (tested). (2) Pooled replay rerun: accepted as a disclosed departure; same comparisons per the plan and the gate and 115-game slice verify passed; I did not independently re-audit `verify_replay_set` line by line (see Not checked). (3) Public-seed disjointness by key: accepted as disclosed, cannot be verified further.

## Tests run
```
uv run --all-extras pytest -q        (reviewed commit 5ad4b04; load average 4.95 at start; run began before my test file was added)
3419 passed, 33 skipped, 7 xfailed, 21 warnings in 914.06s (0:15:14)
uv run --all-extras pytest -q tests/test_TRXF_qa.py
16 passed in 0.34s
```
The play extra was installed, so the worker's 5 `pygame` failures do not occur. The 33 skips and 7 xfails are existing ones.

## Findings
No blocker or major finding reproduced. Notes, all unreproduced as defects (design observations):
- [minor, N1] `evaluation/greedy_vs_sampled_xf.py` `_is_draw/_is_bad`: a sampled game that aborts counts as neither draw nor loss, so aborts can only help criterion (a) and are invisible to (b); they appear only in the cost block (`sampled_aborted`). Expected: the report should state aborts beside the draw rates. Check the abort count before reading a pass.
- [minor, N2] `_main` `run`: the cap check reads only `slice.json` `projected_s` (central CPU estimate, 412 s). It does not bind the slice to the weights or the current plan, and nothing stops a run that overruns during play; the worker's loaded upper estimate is about 540 s, and a quiet machine is needed (my slice rerun saw load 3 before and 24 after, i.e. the machine is easily loaded). The cap on total time is therefore a projection, not an enforcement. Start only on an idle machine and time `run` and `verify` themselves.
- [minor, N3] "previously successful" is greedy bad-rate 0 on one game per seat; a start where that single game was a draw or loss is excluded from "newly failing" (worker disclosed).
- [minor, N4] The gate's 22 games replay seeds 40000/40001 of plan conditions (worker disclosed); they are not data.

## Known limitations
Tests use synthetic rows and random-weight networks apart from the real-checkpoint slice rerun; no real greedy or sampled outcome was examined (by design).

## Not checked
Line-by-line audit of `verify_replay_set` and `_fresh_digest` beyond the passing gate and the tests; behavior of the real run's 8-worker pool beyond the slice; CI workflow files (unchanged by this diff); public-suite seed values.

## Unresolved findings
None blocking; N1 and N2 are for the orchestrator's execution notes.

## Requested next action
Orchestrator: execute section 4 of `reports/TR-XF-plan.md` on an idle machine; include the abort count with the criterion (a) reading.

## Student decision required
None.
