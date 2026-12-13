---
handoff_id: HO-LURK-SPK1-eval
task_id: LURK-SPK1-eval
date: 2026-12-08
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/LURK-SPK1-qa.md@c0a1c42 (branch gate/LURK-SPK1-qa); brief docs/final/orchestration/tasks/LURK-SPK1-eval.md@c69240f
source_branch: gate/LURK-SPK1-eval
source_commit: c0a1c42
reviewed_commit: c0a1c42 (code af62a9a / e609f2d)
verdict: ACCEPT WITH NOTES
scope: Gate 2 on baseline-lurk-spk1 as a TR-3 training opponent (no training, no heldout, no H7, no --live)
next_action: Orchestrator Gate 3
student_decision_required: no
---

# LURK-SPK1-eval: evaluation specialist report

Status: done

## Work completed
Found the engine mechanism behind QA F1, measured it, and compared lurk-spk1 with the historical lurk over the same 156 dev runs QA used (39 dev starts, both seats, vs baseline-4-spk1 and the stand-in, seed 0). Dev starts only. No training, no held-out, no H7, no paid call. I changed no gameplay code, bot, encoder or criterion.

## Paths
- `docs/final/evaluation/lurk_spk1/f1_push_probe.py` (traces every column change of the lurk kid; `PYTHONPATH=. uv run --all-extras python docs/final/evaluation/lurk_spk1/f1_push_probe.py tuning_ledge D1Lb B 77 82`, and `validation_b V7-2 B 185 190`)
- `docs/final/evaluation/lurk_spk1/profile.py`, `analyse.py`, `profile_rows.json` (per-run profile and the 156 rows)

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Find the engine mechanism for the 2 residual spike deaths | yes | Sword-hit knockback, below |
| 2 | Decide whether acceptable for a training opponent | yes, with notes | Below |
| 3 | Compare lurk-spk1 with historical lurk on dev starts | yes | Table below |
| 4 | No heldout, H7, training, `--live` | yes | None touched |

## F1 mechanism (measured, reproduced)
Not a step, climb, turn or landing. In both runs the lurk kid stands still, adjacent to an armed baseline-4-spk1 rival, with a spike cell directly behind it. The rival lunges (windup 2 frames, then active). `Game._contacts` resolves a `hit`, `_hit` calls `_push(r, d)` (`pop/versus.py` ~1148, R-V06 "pushed back 1 cell"), `_push` moves `kid.col` one cell back onto the spike (`versus.py:1049`), and `_spike_check` (R-V-PT6a, #258/#259: any grounded rival on a spike cell dies, "whatever route put it there ... push, recoil") kills it that frame.
- D1Lb B: kid (5,2,2) facing left, rival (5,2,1) lunges; frame 80 to 81 `COL CHANGE 2 -> 3` from `_contacts -> _hit -> _push`; spike at col 3; `died:spikes` at frame 81. QA's "RIGHT at 78" decision shows no column change by the kid's own move in the trace (the only column change is the push; the run records 1 stale input for the seat). I did not isolate what became of that input.
- V7-2 B: kid (4,2,7) facing right, rival (4,2,8) lunges; frame 188 to 189 `COL CHANGE 7 -> 6` from the same call chain; `died:spikes` at 189.
So the cause is the engine's documented knockback rule combined with the spike-death rule. The spk1 correction only changes what the planner predicts for its own step and climb, so it cannot prevent this. It is working as designed.

## Is it acceptable as a training opponent
Yes. 2 of 156 runs (1.3%), both against baseline-4-spk1 only (0 of 78 against the stand-in). It is a legal engine event that the learner can also cause or avoid (stand with a spike behind you versus an armed rival), not a planner bug or a leak. It is a small deviation from "zero spike deaths" and the opponent's own spike deaths vs the PPO seat remain 0, so it does not hand the learner free wins. Note for TR-3 methodology: the lurk bot will stand next to an armed rival with no retreat logic, so the residual is fixed behaviour, not noise. Do not claim "lurk-spk1 never dies on spikes"; claim "no spike death follows its own step or climb".

## Profile: historical lurk vs lurk-spk1 (156 runs, dev starts, seed 0)
| Measure | hist | spk1 |
| --- | --- | --- |
| Win / loss / draw(time_up), all 156 | 47 / 33 / 76 | 51 / 29 / 76 |
| vs baseline-4-spk1 (78) win / loss / draw | 23 / 27 / 28 | 27 / 23 / 28 |
| vs stand-in (78) win / loss / draw | 24 / 6 / 48 | 24 / 6 / 48 |
| Own spike deaths | 6 | 2 |
| Own stabbed / guard deaths | 14 / 13 | 14 / 13 |
| Mean frames per run (all) | 1151.7 | 1155.7 |
| Median frames vs baseline-4-spk1 | 390 | 485 |
| Runs with an adjacent engagement (same row, within 1 col) | 61 | 60 |
| Median first adjacent frame (all) | 58 | 58 |
| Mean adjacent frames per run | 21.4 | 22.2 |
| Mean "far" frames (more than 3 cols apart, same room) | 17.8 | 17.9 |
| WAIT share of decisions | 0.889 | 0.890 |
Opponent deaths: hist 47 (26 guard, 21 stabbed), spk1 51 (29 guard, 22 stabbed).

Profile is the same lurk: identical against the stand-in (all 78 equal), and 149 of 156 runs identical overall. All 7 differing runs are against baseline-4-spk1 and are the QA divergences (B2-c A, B2-c-B B, I3-a B, I3-b A, B2Lb A, I3Lb B, V7-8 A). 4 of them are historical spike deaths; spk1 converts 2 into wins (I3-b A, V7-8 A) and 2 into stabbed losses (I3-a B, I3Lb B); B2-c A and B2-c-B B flip a stabbed loss to a win. B2Lb A stays a draw at 1200 frames. Lurk time, engagement rate and the lurk character are unchanged; the only measured shift is a few more wins (+4) vs baseline-4-spk1, from spike deaths and stabbings avoided on the way. Wilson intervals are not reported: one seed, deterministic scripted bots, so there is no sampling spread; the 156 runs are not independent trials.

## Gate 2 headings
Leak findings: none found. Probed: lurk-spk1 is `MacroController(LurkBaseline)` plus a `SpikeAwareExecutor`; the view class swap reads only the seat's own `FieldView`; no change to observation, action mask or encoder. QA's diff shows no locked files touched.
Baseline fairness: same observation and macro affordances as the other scripted bots; the spike correction removes a planner mistake rather than adding power. Known fixed behaviour: no retreat from an armed adjacent rival (F1).
Reward and training method: not applicable, nothing trained. Not wired into training or the H7/dev opponent sets (QA criterion 4, `check_h7_opponent` and `check_dev_opponent` refuse it). Any future TR-3 use needs its own approved brief.
Checkpoint reproducibility: not applicable (scripted bot). Runs are seeded at 0; I did not rerun to compare traces.
Train / held-out separation: no held-out scenario read; only QA's dev start list.
Evaluation validity and confounds: one seed, 39 dev starts, deterministic opponents, two seats; confounds are that opponents are baseline-4-spk1 and a stand-in only, and that the starts are the tuning ones. A 1.3% residual is a count of 2, not a rate with an interval.
Local inference performance: not applicable (no PPO inference); not measured; the 312 profile runs completed in under 10 minutes on this machine, single process.
Replay and fallback: no change; fallback counts were not collected in the 156 runs; the two probed windows show only `controller` sources.
Training-run readiness: not a training run. The bot is suitable as a TR-3 opponent once approved, with the F1 note above.

## Tests run
No new tests (outside my write scope for engine behaviour; the probes above are scripts). QA's full-suite result (4173 passed, 65 skipped, 42 xfailed at 3e59804) is theirs; I did not rerun it.

## Findings
- [minor, confirmed by mechanism] F1 residual: sword-hit knockback onto a spike cell behind the lurk kid. Engine rule working as written; outside the bot's planner. Accept. No Bug Fix defect raised.
- [cosmetic] QA's report links D1Lb to a `RIGHT` at frame 78; the traced cause of the move is the push. QA's "cause not attributed" note is now resolved by this report.

## Known limitations
One seed; dev starts; baseline-4-spk1 and stand-in opponents only; "far frames" and "adjacent" are my own simple proxies for lurk time and engagement (same row, column distance), not engine states. My interval-free numbers should not be quoted as strength.

## Unresolved findings
None blocking.

## Requested next action
Orchestrator: Gate 3 on gate/LURK-SPK1-eval (this report) together with gate/LURK-SPK1-qa @ c0a1c42.

## Student decision required
none
