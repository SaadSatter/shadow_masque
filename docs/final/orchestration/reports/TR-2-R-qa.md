---
handoff_id: HO-TR-2-R-qa
task_id: TR-2-R
date: 2026-12-05 ET
from: qa
to: evaluation-specialist
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/TR-2-R-ml-agent.md@4b7b441 (with reports/TR-2-consolidated.md and reports/tr2r/ at 4b7b441); RUN-scroll-run-3-record.md and DECISIONS-2026-11-28.md row 212 at origin/main a20d6ab; tasks/TR-2-R.md and TR-2-R-qa.md; proposal r2 section 6 at d046f33
reviewed_commit: 4b7b4412845116490a8b84e6ec3a97759eb51fb4
source_commit: head of gate/TR-2-R-qa (the commit holding this file)
verdict: ACCEPT WITH NOTES
---

# TR-2-R: QA report (Gate 1)

**Verdict: ACCEPT WITH NOTES.** No blocker, no major finding. Every number I recomputed equals the ML Agent's. Four minor notes below. No training, no H7, no weights written, no production code or existing test edited.

## What I did
- Branch `gate/TR-2-R-qa` from 4b7b441 (`git rev-parse HEAD` confirmed). Scope: `git diff --name-only d046f33 4b7b441` lists only `reports/TR-2-R-ml-agent.md`, `reports/TR-2-consolidated.md` and `reports/tr2r/*` (documents and analysis scripts; no `pop/`, `agents/`, `tools/`, `evaluation/` or test file).
- Re-hashed all eight run artifacts and `TR2-cmp/report.json` with shasum, after my replays: all equal the run record and section 1 of the report; `snapshots/` holds 3,018 files. Replays did not change them.
- Wrote my own analysis, `reports/tr2r-qa/qa_recompute.py`, which reads only the `TR2-cmp` row files (no import of `evaluation/` or `tr2r/`). Output: `reports/tr2r-qa/qa_recompute.out.txt`. Run: `python3 qa_recompute.py <path>/sm-xp-runs/TR2-cmp`.
- Recomputed training-side figures from `games.jsonl` and `log.jsonl` with inline code (results below).
- Replayed training games with `python -m tools.rl.replay` (read-only, from this worktree at 4b7b441, whose engine and agent code equal 88e9978): see Replays.
- I added no test under `tests/`: the checks need the external run and comparison folders, which CI does not have, so a test there would skip or fail in CI. The script and its output are the evidence.

## Independent recomputation of the six criteria (#212; thresholds from proposal r2 section 6)
| # | Criterion | My value | Match with report |
| --- | --- | --- | --- |
| 1 | D1 testable starts improved (unaided: p02f, p03f, p05l, p06l) | 33 of 36 (train 26 of 28, V7 7 of 8), 0 worse; threshold 27 and 6 | yes |
| 2 | D2 learner-initiated, sighted sampled baseline-4 | TR-2 764 of 1,582 = 48.3% (Wilson 45.8 to 50.8); TR-1 427 of 1,442 = 29.6% (27.3 to 32.0); needs >= 38.5% and lower bound > 32.0 | yes |
| 3 | Draw rate p04f / p11l / V7-1 (cuts 0.4625 / 0.3125 / 0.1125) | 0.925 to 0, 0.625 to 0, 0.225 to 0 (0 of 40 each) | yes |
| 4 | Greedy losses | TR-2 train 0 of 64, V7 1 of 16 (V7-4 seat A); limit 1 and 2 | yes |
| 5 | Previously successful starts (35) | 1 failing start: p02f 2 to 9 of 40 (+17.5 points); next largest rise +5.0; allowance 2 | yes |
| 6 | Hearts, share >= 2, length, paired wins | sampled n 1,433: 0.529 to 0.537 (+0.008), 7.9% to 8.5% (+0.63 pt), length ratio 0.681; greedy n 72: 0.458 to 0.444, 4.2% to 5.6%, 0.688 | yes |

**Overall per #212 ("PASS: all six criteria pass"): PASS.** The tool's six verdicts in `report.json` are all "pass" and agree. This applies the pre-registered rule to development starts; it is not an acceptance of the policy (see confounds). Thresholds are unchanged: the report's table equals the proposal text, and no `evaluation/` file is in the diff. No MARGINAL case arises (V7-1 passes at 0 of 40).

## #212 item 3 extras (independent recomputation)
| Item | My result | Match |
| --- | --- | --- |
| Absolute discovery, WAIT-only | rival sighted in 2 of 80 games (Wilson 0.7 to 8.7) to 63 of 80 (68.6 to 86.3); V7 2 to 11 of 16; seats sighted per start (0/1/2): TR-1 38/2/0, TR-2 6/5/29; TR-2 wins 61 (53 with a sight, 8 unaided); improved-start Wilson 78.2 to 97.1 | equal |
| Start-clustered WAIT-only | +1.53 sighted seats per start; my bootstrap 95% +1.27 to +1.75 (report +1.28 to +1.75) | equal within bootstrap noise |
| First contact, conditional / all games | 29.6% to 48.3% / 26.7% (24.6 to 28.9) to 47.8% (45.3 to 50.2); never sighted 158 to 18; opponent 967 to 759; tie 48 to 59 | equal |
| Greedy baseline-4 conditional | 8 of 68 to 43 of 80 | equal |
| Start-clustered intervals (10,000 draws, starts resampled) | difference conditional +9.5 to +27.9 (report +9.3 to +28.2); all games +11.3 to +31.0 (+11.1 to +31.4); sighted fraction +2.4 to +16.6 (+2.4 to +16.8); TR-2 conditional share 36.5 to 60.1 (36.3 to 59.8) | equal within bootstrap noise (different seed) |
| Matched greedy stalemates | TR-1 baseline-4 draws: p04f A and B, p11l A and B, V7-1 B, V7-5 A (6); specialists 8; TR-2 0 and 0 | equal |
| V7-5 | baseline-4, disguise, weapon each: TR-1 36/3/1, TR-2 37/0/3; V7-1 weapon 28/9/3 to 34/0/6 | equal |
| Common-win n | greedy 72, sampled 1,433 | equal |
| Combat, start-clustered | sampled hearts -0.127 to +0.144, share -3.15 to +4.72 points; greedy hearts -0.28 to +0.26, share -7.5 to +10.8 | equal within noise |
| C3 determinism | TR-1 baseline-4 80 vs 80, 0 differing; TR-2 80 vs 80, 0 differing; fallbacks plus policy errors over 4,896 rows: 0 | equal |
| Row counts and block W/D/L | 4,896 rows (2,448 per checkpoint); all blocks equal section 9.1 | equal |

Rival-vs-guard discovery (section 9.4) needs engine re-play of 320 games, which I did not repeat (Not checked).

## Training-run figures from games.jsonl and log.jsonl
- 3,018 updates; 48,288 episodes; `macro_decisions` summed over games.jsonl 2,082,275 (equals the last `steps`); 26 snapshot draws substituted by baseline-4.
- Opponents played: baseline 12,125; disguise 7,257; weapon 4,678; lurk 9,752; self-play 14,476 (section 4).
- W/D/L from `outcome` against `learner_seat`: baseline 11,509/82/534; disguise 6,931/59/267; weapon 4,452/42/184; lurk 8,928/364/460; self-play 4,442/5,471/4,563; draws 6,018 in total (section 7).
- **Self-play timeout split:** 5,471 of 14,476 self-play games are `draw:time_up`; the per-update `diag` entries sum to 55 with no rival sight and 5,416 after a sight (1.0% and 99.0%), as in section 10.
- Distinct traces 35,579 of 48,288 (73.7%); maximum repeat 292 (section 11.2; 26.3% of games repeat another trace).
- Broad greedy checks: 120; 7,188 W / 278 D / 214 L; 41 with zero draws; 21 at 64/0/0; at most 10 draws and 20 losses in a check; update 25 is 36/8/20 and update 3,000 is 64/0/0 (section 6).

## Replays (read-only, against `sm-run-88e9978/tools/rl/logs/scroll-run-3`)
| Command | Result |
| --- | --- |
| `--n 10` | 10 of 10 replayed to the logged hashes (update 1, scripted opponents) |
| `--only-snapshot --n 10` | 10 of 10 (self-play, updates 7 to 8) |
| `--update 3000` | 10 of 10 (late; self-play and scripted opponents) |
| `--update 2000 --only-snapshot` | 1 of 1 (late self-play) |

31 of 31 matched, `mismatch: []` each; a few minutes in all (cap 10). Requirement of at least 10 including self-play: met. The ML Agent's own 27, 45 and 320 replays were not repeated.

## Acceptance criteria (brief) -> evidence
| Criterion | Met? | Evidence |
| --- | --- | --- |
| Handoff read first; consumed sha recorded | yes | `consumed:` above; see N1 |
| Artifact hashes equal the run record | yes | eight artifacts plus report.json re-hashed |
| Six criteria recomputed independently | yes | table above, 6 of 6 equal |
| Overall PASS/MARGINAL/FAIL per #212 | yes | PASS |
| #212 item 3 extras recomputed | yes, except the rival-vs-guard probe | table above |
| Self-play timeout split from games.jsonl | yes | 55 and 5,416 |
| At least 10 training-game replays incl. self-play | yes | 31 of 31 |
| Every #212 item 7 element present | yes | runtime, updates, decisions s2; completion and integrity s3; opponent distribution s4; learning curves s5; broad greedy s6; per-opponent W/D/L s7; six criteria and verdict s8; matched comparison s9; timeouts before/after sight s10; stalemate replays s11; verified replays s11.1; weights SHA and provenance s13; weaknesses and next action s12, s15 |
| Confounds stated | yes | section 0: one seed, self-play 50 to 30, 3,018 vs 324 updates (9.3x), logging and development-start caveats |
| No causal claim | yes, with N3 | section 0 wording "associated with ... in a single training run"; hypotheses labelled in s12; s14 and s15 repeat it |
| No threshold change | yes | thresholds equal proposal r2 section 6; no `evaluation/` change |
| No training, no H7 | yes | diff is documents only; I read no H7, H6 or held-out file |

## Findings (all minor, reproduced)
- **N1** `reports/TR-2-R-ml-agent.md:7-11` — header says `source_commit: d046f33 (base ...)`, `reviewed_commit: n/a`, and the "3448 passed" line was run "at 206b129", not at the handoff commit 4b7b441. Reproduce: `git show 4b7b441:docs/final/orchestration/reports/TR-2-R-ml-agent.md | head -15`. Expected: the commit that holds the report. No effect on results (documents-only diff); I did not re-run the suite.
- **N2** `reports/TR-2-consolidated.md` sections 8 and 9.5 — D2 passes on the pooled point estimate (48.3%) but the start-clustered TR-2 lower bound is 36.3% (mine 36.5%), below 38.5%; the combat criterion passes with start-clustered upper bounds 0.144 to 0.148 (limit 0.15) and 4.6 to 4.7 points (limit 5). The ML report states and labels all of this. Gate 2 should decide how to read it. I apply the pre-registered rule as approved in #212 (pooled point estimates): PASS. Not a defect.
- **N3** `reports/TR-2-consolidated.md` section 10 (about line 233) and 12.1 — "TR-2 nearly eliminated self-play stalemates that happen before the rivals meet (232 of 976 to 55 of 5,471)" compares counts from runs with 2,604 and 14,476 self-play games and 9.3x different budgets, and uses an active verb; 12.1 says "Cause in the replays" for the adjacent standing duel. Both read as mildly causal against section 0. Suggested: "was lower in TR-2 (24% to 1% of self-play time-ups)" and "Observed in the replays". No number changes.
- **N4** The ML report's own limits stand and I confirm them: the guard-sight contrast is greedy-only; 26% of training games repeat a trace, so sampled replicates are not independent games; clustered intervals are descriptive.

No blocker or major finding; no unverified concern beyond Not checked.

## Not checked
- Full `uv run pytest -q` at 4b7b441: not run (documents-only diff, about 15 minutes; the ML Agent's line is from 206b129). The orchestrator may ask for it.
- Rival-vs-guard probe (9.4): the 320-game engine re-play not repeated; I only confirmed `guard_probe.json` has 320 entries. Also not repeated: the ML Agent's 27 standoff and 45 evaluation-stalemate replays and the position statistics in 11.2 and 11.3.
- TR-1 reference figures (training-side) come from `TR-1-CONSOLIDATED-REPORT.md` and were not re-derived; the TR-1 control rows were recomputed from the stored rows.
- Section 5 window-by-window values: I verified only the totals and the broad-greedy aggregates, not each 250-update window.
- Storage overrun (1.3 GB vs 500 MB): the orchestrator's record; I only confirmed 3,018 snapshot files.
- Browser build and CI workflows: not applicable.

## Requested next action
Evaluation Specialist (Gate 2): decide the reading of N2 and the open design questions (one seed, 9.3x budget, no matched-budget control), then the orchestrator for Gate 3. An optional wording touch-up for N3 would be a documents commit by the ML Agent.

## Student decision required
none.
