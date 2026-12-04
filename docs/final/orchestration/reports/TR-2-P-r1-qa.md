---
handoff_id: HO-TR-2-P-r1-qa
task_id: TR-2-P
date: 2026-12-04 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR-2-P-r1-qa.md@fa568fb; docs/final/orchestration/reports/TR-2-P-ml-agent.md@c4c2a34 (r1 section); docs/final/orchestration/proposals/TR-2-intervention.md@c4c2a34; reports/TR-2-P-eval.md@137868c; reports/TR-2-P-qa.md@1a99099; tasks/TR-2-P-eval.md@06401ff
source_branch: gate/TR-2-P-r1-qa
source_commit: see final message (this file is the head commit)
reviewed_commit: c4c2a34
verdict: ACCEPT WITH NOTES
---

# TR-2-P-r1: qa report (Gate 1, revised proposal)

Status: done

## Work completed
Read the r1 section of the ML Agent report, the full revised proposal, Gate 2 (E1-E7, D1-D8) and my earlier N1-N4. Diffed `1a99099..c4c2a34`: three files (proposal, ML Agent report, Gate 2 report), all under `docs/final/orchestration/`. Recomputed every game count, cost cell and Wilson bound. Re-ran the timed slice. No tests added: the change is documentation only, so there is no behaviour to test.

## Paths
This report only.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | E1 paired table by start, Wilson | yes | proposal intro to section 6 and 6.5: paired by start vs TR-1 `a6fac3c8...eb45`, Wilson on every rate. Bounds stated: 0/20 -> 16.1%, 0/40 -> 8.8%, "+-20 points near 50%". Recomputed: 0/20 upper 0.1611, 0/40 upper 0.0876, 10/20 = 0.299 to 0.701. Correct |
| 2 | E2 one-seed reading | yes | section 11: pass is mix-associated, one replicate; fail not retried; control and second seed named as options (section 9 item 5) |
| 3 | E3 (D1 to D3) | yes | 6.1: matched control is sampled TR-1 on identical fresh seeds; criterion needs at least 1 V7 start with headroom; training and V7 rows separate; greedy arm is a paired table, no rate from 2 games; no-headroom rule (<20% control draw rate) |
| 4 | E4 (D4, D5) | yes | 6.2: cell-count metric demoted to companion; (a) distance-closing, (b) WAIT-only probe, (c) distinct cells, (d) SEARCH share; lurker stratum diagnostic only, gate withdrawn. Metric (a) formula is coherent (mover vs held opponent); TR-1 value for (a) is stated as unknown, to be measured before freezing |
| 5 | E5 (D6, D8) | yes | 6.3: identical seeds, Wilson, at most 1 failing start with both intervals shown, hearts lost per win limit 25% above TR-1 |
| 6 | E6 (D7) | yes | 6.3 scope: gate is baseline-4; specialists on greedy 248 set; sampled specialist collateral a costed option (section 9 item 6) |
| 7 | E7 cost, timed slice, quoted approval | yes with notes | 6.5 and section 9; arithmetic reproduced below; see F1 (self-play-control count) and F2 (slice not on a quiet machine) |
| 8 | N1 (14 items, four questions) | partly verifiable, as before | Section 12 has 14 rows; titles match the 14 in `tasks/TR-2-P-eval.md@06401ff` one for one and in order (recommended intervention and alternatives; evidence; reward or config; scratch vs init; opponent distribution; command/seed/workers/cap; frozen commit; replay logging and storage; exploration and stalemate; combat non-regression; self-play diagnostics; matched comparison; candidate selection; QA and Gate 2 verdicts). The directive itself is still not in the repo, so the count rests on the brief's transcription (the proposal says so). Rollback gap closed (section 10) |
| 9 | N2 cost | yes | 0.1-0.3 s and "10 to 15 minutes" withdrawn; 0.30/0.39/0.43 s/game used |
| 10 | N3 wording | yes | sections 1 and 5 now say first contact must be learner-initiated, lurker keeps FOLLOW/STRIKE chase/CLIMB; grep for "never walks" and "impossible" finds nothing |
| 11 | N4 | n/a (cosmetic, unchanged, still disclosed in section 3) | |
| 12 | Cost arithmetic and Wilson bounds correct | yes, one exception | below |
| 13 | Timed slice reproduces approximately | yes | below |
| 14 | Section 12 table matches the 14 items | yes | row 14 notes both verdicts and that they are pending on r1 |
| 15 | Thresholds labelled post-hoc | yes | r1 header, intro to 6 ("every criterion below is a post-hoc proposal ... must be frozen with the seeds before the run"), 6.2, risk 9, section 11 last bullet |
| 16 | Diff documentation only | yes | `git diff --name-only 1a99099 c4c2a34`: proposals/TR-2-intervention.md, reports/TR-2-P-eval.md, reports/TR-2-P-ml-agent.md. Nothing under pop/, render/, agents/, server/, web/, tools/rl/, tests/, play.py, evaluate.py, `.github/`, `ci/`. Sections 2 to 4 of the proposal are unchanged (hunks start at lines 1, 8, 77, 103, 145 only) |

## Arithmetic (recomputed)
- Counts: 6.1 sampled = 4 x 2 x 3 x 20 = 480 per arm; collateral = 36 x 2 x 20 x 2 checkpoints = 2,880; WAIT-only = 80 x 2 = 160; lurker stratum 80 + 160 = 240; greedy set 248. Sum 4,488 (matches). Specialists extra 36 x 2 x 20 x 2 x 2 = 5,760; total 10,248 (matches).
- Minutes: 4,488 games = 22.4, 29.2, 32.2 min at 0.30, 0.39, 0.43 s (table says 22, 29, 32). With specialists 51.2, 66.6, 73.4 (table: 51, 67, 73). Every cell in the block table matches to rounding (e.g. 14.4/18.7/20.6, 28.8/37.4/41.3).
- Per-game times: 48.3/160 = 0.302, 62.3/160 = 0.389, 34.3/80 = 0.429. Correct.

## Timed slice
Reproduced with `sd1_replay.py@ef65746` (only its ROOT line changed to this worktree at c4c2a34, TR-1 checkpoint hash verified by `load_net`) and `lurk_sampled.py` with the seed loop cut to 50000:
```
sampled T=1 vs lurker W/D/L 22 56 2 n 80
conditions with at least one decisive replicate: 24 of 80
win frames median 1407
runtime s 22.5   (load average 6 to 10)
```
W/D/L, 24 of 80 and the 1407 median are identical to the report; the result is deterministic. Wall time 22.5 s = 0.28 s/game against the report's 34.3 s (0.43 s/game): inside the 0.28 to 0.43 spread, so the projections stand as ranges, but the per-game time varies 50% with load.

## Findings
No blocker or major finding. Nothing reproduced as a failure.

- **F1 [minor] self-play-only control evaluation count does not match its components.** `proposals/TR-2-intervention.md` section 9 item 5 says "about 19 to 27 minutes of evaluation (3,768 games: 6.1 both arms, 6.3 baseline-4, WAIT-only probe and the greedy set; no lurker stratum)" and "about 105 to 112 minutes in total". Components per the 6.5 table: 480 + 480 + 2,880 + 160 + 248 = 4,248 games, which is 21 to 30 minutes (0.30 to 0.43 s), about 106 to 115 minutes with the 85-minute run. 3,768 equals 4,248 minus 480 (one 6.1 arm dropped) with no stated reason. Reproduce: sum the five rows. Expected 4,248, written 3,768. Does not affect the recommendation, but Saad would quote the wrong approval time. Fix in the TR-2-I brief or a one-line edit.
- **F2 [minor] the timed slice is not "on a quiet machine".** E7 asked that a timed slice on a quiet machine replace the projection before Saad quotes an approval. The slice ran at load 8 to 10 and the proposal says it "only checks the per-game figure" and that a quiet-machine slice is still needed (6.5, section 9). That is honest and consistent, but E7 is not fully discharged: the quiet-machine slice remains to do before the approval is quoted. My run, also under load (6 to 10), gives 0.28 s/game, so the quiet figure may be lower than the lowest column.
- **F3 [cosmetic]** Metric 6.2(a) counts a game as learner-initiated only when `approach_learner > approach_opponent`; ties (both zero) count as not learner-initiated. State the tie rule when the metric is frozen. Also the formula needs a definition for cross-room distance; the ML Agent already lists this as unverified.
- Carried, not defects: N1 (directive absent from the repo; count and grouping rest on the brief's transcription); thresholds are post-hoc proposals; TR-1 values for 6.2(a) and hearts per win are unknown until measured; the WAIT-only probe and lurker need `MACROS.md` disclosure before any table includes them.

## Tests run
No test suite run: no production or test file differs from 8e35b97 and the diff is documentation. The one command run is the timed slice above. I added no tests (nothing testable in a documentation-only change).

## Not checked
The #210 directive text (still absent). Not re-run: the full 160-game scripts (the earlier QA reproduced them exactly and the proposal's sections 2 to 4 are unchanged). Did not re-trace source figures in sections 2 to 4 (unchanged since my first pass). Quiet-machine timing. Whether metric 6.2(a) is computable from the diagnostics replay (the tool does not exist yet).

## Unresolved findings
F1 to F3 for the ML Agent or the TR-2-I brief. None for the Bug Fix Agent.

## Requested next action
Orchestrator: correct F1 (3,768 -> 4,248) before quoting the approval to Saad, check the 14-item count against the directive (N1), then route the Gate 2 re-review of section 6 and the section 12 table.

## Student decision required
None from this gate. Section 9 decisions stay with Saad.
