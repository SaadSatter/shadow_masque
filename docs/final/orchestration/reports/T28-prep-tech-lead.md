---
handoff_id: HO-T28-prep-tech-lead
task_id: T28-prep (Step B)
date: 2026-11-30 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/T28-prep.md@cb2ad0c (Step B and dispatch note); reports/T28-fix4-prop-eval.md@263ed10; proposals/T28-retrain.md@0e63b4a; proposals/T28-start-distribution.md and reports/T28-prep-dist-eval.md@2029fff
source_branch: task/T28-prep
source_commit: see "Commit to review" below (work commit; this report's own commit is the branch tip)
reviewed_commit: n/a
verdict: n/a
---

# T28-prep Step B: tech-lead report

Status: done. No training, no smoke run, no H6 run, no paid call, no H7 or validation start generated or sealed. No existing test edited.

## Work completed
1. Failing tests first (commit f730cd0), then the code (b963ce7, b6063ac) and the final proposal (cd50f82).
2. Five step-0 corrections applied (PROTOCOL.md 3.2, `T28-retrain.md` criterion 3, `tools/eval/h7_rule.py`, encoder-view test).
3. #164 to #168 applied: scratch only, 9/5 separations, tie-break kept, 50/50 mix, D1 on the figure-sight box.
4. Step A's distribution wired into the trainer start list; 12 new cells and 8 ledge scenarios added to the H7 rule inputs; eight ledge tuning scenarios authored.
5. `proposals/T28-prep-final.md`: consistency check, the H7 claim, and the section for Saad (command, budget, criteria, rollback).

## Paths
New: `tools/eval/h7_rule.py`, `evaluation/scenarios/tuning_ledge.json`, `docs/final/orchestration/proposals/T28-prep-final.md`, `tests/test_t28prep_{d1_sight,encoder_view,h7_rule,ledge_scenarios,train_starts}.py`, this report.
Changed: `evaluation/monitors.py`, `evaluation/spec.py` (D1), `tools/rl/env.py`, `tools/rl/train.py` (starts), `docs/final/evaluation/PROTOCOL.md` (new 3.2), `docs/final/orchestration/proposals/T28-retrain.md` (criterion 3, pointer).

## Acceptance criteria to evidence
| # | Criterion (brief, Step B) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Five step-0 corrections | Yes (5 is a guard test, see below) | PROTOCOL.md 3.2; retrain.md criterion 3; `test_t28prep_h7_rule.py`, `test_t28prep_encoder_view.py` |
| 2 | #164 to #168 | Yes | D1: `test_t28prep_d1_sight.py` (parity with `Duel.sees_figure` on every cell pair of four rooms); others unchanged or in rule text |
| 3 | Wire the distribution | Yes | `env.TRAIN_STARTS`, `TRAIN_COMBOS`; `test_t28prep_train_starts.py`, incl. all 16 pairs loaded in the engine, both seats, both orders |
| 4 | Consistency with #152 to #163, #170 | Yes, with one limit | `T28-prep-final.md` section 4; T38 code is not on this base, so #170 is argued, not checked |
| 5 | H7 claim stated | Yes | PROTOCOL.md 3.2 "Claim"; final proposal section 1 |
| 6 | Section for Saad | Yes | final proposal section 5 |

## Tests run
```
uv run --frozen --all-extras pytest -q -rfs      (clean committed tree at b6063ac, then docs-only commits)
2557 passed, 33 skipped, 6 xfailed, 2 warnings in 424.13s (0:07:04)
```
An earlier full run at cd50f82 gave `4 failed, 2552 passed, ...`: four existing tests pinned `env.COMBOS` as 32 combos over `TUNING_STARTS` (and one pinned the source text of `final_check`). I fixed it in the code, not the tests: `COMBOS` keeps its old meaning, the trainer uses `TRAIN_COMBOS`, and `final_check` still loops the old 32 and then the new pairs' distinct combos.

## Findings (things the reviewer should know)
- **Encoder change not applied.** It needs Saad's approval (CQ-1). The `obs["view"]` test therefore passes today (nothing reads `view`); it is a guard, not a failing-first test. Training on the current encoder would use stale inputs, so approval is a precondition in the final proposal.
- **Existing tests could not be edited, so two compatibilities exist:** the bare `DisguiseMonitor` keeps the #59 room reading as its class default; `spec.make_monitor` (the evaluator) passes `on_screen="sight"` for every D1 start. Existing `tuning.json` D1 text still cites #59.
- **`monkeypatch(env, "COMBOS", ...)` in `test_rl_t16_followups.py` and `test_rl_t17_withhold.py` no longer shortens the trainer's list** (the trainer reads `TRAIN_COMBOS`). Both still pass; their smoke runs now cycle the first combos instead of two. Worth a look in QA.
- **`final_eval_seeds` default 4 to 2** so the final check costs 128 episodes (64 distinct combos x 2) as before (32 x 4). A config value, not a tuned number; disclose it.
- **Ledge scenarios deviate from the proposal in two ways:** the two I3 decoy cells are not among the 12 new cells (a decoy must stand beside the subject), so they cost two pool cells; and there are no seat-B mirrors (8 starts). Pool after everything: 62 cells (upper 34, mid 25, ground 3), 19 guaranteed disjoint 9-column pairs against 16 needed (Step A said 21).
- The rule's `generate` was tested on a synthetic world only; `real_generate` is called by nothing. The real-input checks count and relate sets; none orders by hash.
- The 5-column-era D1 rows were scored by the room reading; not re-scored.

## Known limitations
Strong/connected is the baseline's room model, not the engine; every training pair ran 120 frames in the engine for both seats, which is the only engine evidence. Scenarios were checked to load and run 90 frames with their monitors, not for difficulty. #170 not verified in code (T38 absent). No timing measured; the budget is an estimate.

## Unresolved findings
- [Saad] encoder diff approval; acceptance of the two lost pool cells.
- [QA] t16/t17 monkeypatch note; confirm `final_check` covers all 64 distinct combos.

## Requested next action
Commit to review: the branch tip on task/T28-prep (work commit b6063ac; docs after it)
What changed: training start list is the 16-pair ledge-and-ground distribution (96-combo cycle); D1 uses the 4-column, 1-row sight box in the evaluator; PROTOCOL.md 3.2 holds the H7 rule with the five corrections; `tools/eval/h7_rule.py` counts the pool; eight ledge tuning starts in `tuning_ledge.json`; final proposal for Saad.
How to check it: `uv run --frozen --all-extras pytest -q tests/test_t28prep_*.py`; `python3 tools/eval/h7_rule.py` (counts only); read `proposals/T28-prep-final.md`.
What I am unsure about: the t16/t17 monkeypatch effect; the I3 decoy rule; whether keeping the room reading as the bare-class default is acceptable until Saad approves editing the old D1 test.
Touches the knowledge boundary or AI seat: yes (training start list and the policy's training distribution; no observation or action change). Gate 2 applies; Step C is the Evaluation Specialist.

Leak findings: none (no observation or hidden-state change; D1 reads true state in the evaluator only).
Training-run readiness: not ready; needs the encoder approval, Step C, the seal, and Saad's explicit go (#172). $0 API.

## Student decision required
none
