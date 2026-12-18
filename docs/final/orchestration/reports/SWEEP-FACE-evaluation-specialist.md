---
handoff_id: HO-SWEEP-FACE-eval
task_id: SWEEP-FACE
date: 2026-12-17
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/SWEEP-FACE-qa.md@1519d7d1; docs/final/orchestration/reports/SWEEP-FACE-tech-lead.md@6df17609
source_branch: gate/SWEEP-FACE-eval
source_commit: see git log (report commit)
reviewed_commit: 6df17609
verdict: ACCEPT WITH NOTES
scope: Gate 2 of decision #347 (a low-stance sweep block needs facing the sweeper)
next_action: Gate 3
student_decision_required: no
---

# SWEEP-FACE: Gate 2 evaluation

Verdict: **ACCEPT WITH NOTES**. No leak, no fallback, no abort, replays match. The rule change is
**not exercised at all** by any shipped or scripted controller on the tuning starts, so no behaviour
shift exists to measure; all 4,000 games are bit-identical to the old engine.

Pending Saad (decision #9, unchanged by this task): B2 "low" threshold, D1 "on screen". No H6/H7 set was read or run; no training; no paid call.

## 1. Baselines and shipped TR-3 on the new engine
Harness `evaluation/results/SWEEP-FACE-eval/run.py` (read-only; adds a counter wrapper around `Duel._contacts`, no gameplay edit).
Controllers: default (`make_baseline`), hunter, disarmer, skirmisher (`server/baseline_trio.py`), shipped TR-3 (`agents.rl.tr3.make_tr3_rival`, `rival_weights/tr3-run-1.json`, SHA-256 `7723bcee...7ab`, verified with shasum, greedy).
Design: every ordered pair of the 5 (25), the 8 `TUNING_STARTS` pairs, both seats, both start assignments (32 combinations), 5 seeds (20000 to 20004): 160 games per pair, 4,000 games per engine. Fresh controllers per game. Tuning starts only; no held-out.

| Measure | New engine 6df17609 | Old engine origin/main 4d6b6ac6 |
| --- | --- | --- |
| games | 4,000 | 4,000 |
| aborted | 0 | 0 |
| fallbacks (both seats, all games) | 0 | 0 |
| outcomes | won:A 1982, won:B 1850, draw:time_up 168 | identical |
| replay of 50 sampled games (`pop.versus_runner.replay`, final snapshot digest) | 50 of 50 match | 50 of 50 match |

Replays are a fidelity check, not new evidence.

## 2. Behaviour shift from #347
Method: before each `_contacts` call I classify every active, unresolved sweep that reaches a standing defender, with the same variables as the engine (`armed`, `stance`, `facing_me`, `_airborne`). On the old engine the same classification gives the sweeps that were blocked and are now swept, so the two columns are comparable.

Sweep contacts: 11,120 per engine (identical). Breakdown by defender (counts are the same on both engines):
- rival, armed, mid stance: 7,666 (7,132 facing, 334 back turned, 200 airborne subsets in the airborne rows)
- rival, armed, high stance: 120 (all facing)
- guard, armed, mid stance: 2,520; guard, armed, high stance: 24
- rival, unarmed: 790
- **armed defender in low stance, any direction: 0.** `armed_low_stance_frames` never fired across 3,289,400 rival-frames (all five controllers). So **sweeps that hit a low-stance defender from behind: 0 new, 0 old.**

Win-rate comparison, same seeds, point estimates with Wilson 95 percent intervals (n=160 per pair, intervals are wide; no significance claim): every one of the 25 pairs has the same win, draw and loss counts on both engines, and the final-snapshot hash is identical in 160 of 160 games for every pair (full table: `evaluation/results/SWEEP-FACE-eval/analysis.out`). Examples (focal win rate): TR-3 vs default 90.6 percent [85,94], vs hunter 69.4 [62,76], vs disarmer 48.8 [41,56], vs skirmisher 70.6 [63,77], TR-3 vs TR-3 6.2 percent with 87.5 percent time-up draws; identical on both engines. These numbers describe the tuning starts only and are not strength claims (TR-3 still ships under Saad's documented exception #300; this task does not change its record).

Reading: the scripted bots and TR-3 never hold low stance while armed (the baselines' stances are mid or high; the RL macro vocabulary has no stance-low choice that persisted in these games). So the new clause can change play only for a human (or another seat) who uses the low stance. The Tech Lead's "gameplay shift (not measured)" is now measured as zero for these controllers; for a human, QA's 15 probe and unit tests cover the rule itself (QA N4 closed from the AI side, not for humans: no human-play data was collected and I make no claim about it).

## 3. Hidden information
`git diff 851241a 6df17609` over `pop/observation.py`, `pop/interface.py`, `pop/seats.py`, `pop/runner.py`, `pop/versus_runner.py`, `agents/`, `server/`, `web/`: empty; the only `pop/` change is the one line in `Duel._contacts`. No observation field, legal-action list, snapshot key or log field changed. Ran `tests/test_sweep_face.py test_leakage.py test_t28_leaks.py test_traps_leaks.py test_TR3_WIRE.py test_TR3_FINAL.py test_qa_T22_probes.py`: 115 passed in 44 s. No leak found; probed the diff and the leakage and TR-3 pin suites.

## Gate 2 headings
Leak findings: none found. Probed the diff of every seat-visible file and the leakage tests above.
Baseline fairness: unchanged by this task (same observation and macro affordances); all four scripted baselines completed with 0 fallbacks.
Reward and training method: not touched; no training run. TR-3 weights file hash matches the pinned value.
Checkpoint reproducibility: SHA-256 verified `7723bcee...7ab`; the TR-3 pin tests pass (TR3_FINAL, TR3_WIRE).
Train / held-out separation: not touched; the held-out set was not read or run.
Evaluation validity and confounds: tuning starts only (8 pairs), 5 seeds, seat-swapped, fresh controllers, deterministic engine so seed repeats are not independent samples; intervals are indicative. Because the rule never triggers, the identical results are expected and say only "no change for these controllers". Not a TR-3 re-run on the frozen protocol (the ENGINE_CHANGE_NOTE already says so); the stored TR-3-EVAL rows still describe engine 888172a.
Local inference performance: not re-measured (policy and encoder unchanged). Wall time of the harness is 175 s for 4,000 games with TR-3 in 1,440 of them (measured, this machine); no per-decision latency claim.
Replay and fallback: 50 of 50 replays match on both engines; 0 fallbacks, 0 policy errors surfaced as fallbacks, 0 aborted. The fallback path is untouched.
Training-run readiness: not applicable (no training requested). Retraining would not be forced by this rule for the current policy, since TR-3 never uses the low stance; a policy that learned to use it would be a new evaluation.

## Notes
- N1: the 4,000-game result being fully identical is evidence of no effect on these controllers, not evidence the rule is balanced for people. Saad's playtests are the only source for that.
- N2: QA's merge note stands: keep 82af510 (merge commit or fast-forward, no squash), or the TR3_WIRE and T44 pins break.
- N3: `task/SWEEP-FACE` is based on 851241a; origin/main (4d6b6ac6) differs only in `web/` and CI files from the review base, with `pop/` and `agents/` identical, so the old-engine control is equivalent.

## Commands and files
- `python3 evaluation/results/SWEEP-FACE-eval/run.py evaluation/results/SWEEP-FACE-eval/new_6df17609.json 5` (4000 games 175 s); the same file on a detached worktree at 4d6b6ac6 wrote `old_main_4d6b6ac6.json`.
- `python3 evaluation/results/SWEEP-FACE-eval/analyse.py new_6df17609.json old_main_4d6b6ac6.json` writes `analysis.out`.
- Tests: `uv run --extra train --extra online --extra play pytest -q` on the files listed in section 3: `115 passed`.
- Not run: the full suite (QA ran it: 4947 passed), any training, the held-out set, any `--live` call, in-browser latency.
