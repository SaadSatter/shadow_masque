---
handoff_id: HO-PT-1-fix-eval
task_id: PT-1-fix
date: 2026-12-05 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/PT-1-fix-qa.md@dd26a68
source_branch: gate/PT-1-fix-eval
source_commit: dd26a68
reviewed_commit: dd26a68 (code 794939d)
verdict: ACCEPT
scope: Gate 2 for PT-1-fix, render-only exit extrapolation (O1) and unseen-column band (O4), #228
next_action: orchestrator Gate 3
student_decision_required: no
---

# PT-1-fix: evaluation-specialist report

Status: done

## Work completed
Read the render diff 5e7be78..794939d (`render/versus_view.py`, `render/draw_list.py`, `play.py`, `web/draw.js`) and the QA report. Checked what each new input is derived from and whether anything reaches the wire or the AI. Re-ran the targeted tests. No training, no live call, no held-out use.

## Paths
Only this report. No code or tests changed by me.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Exit extrapolation derives only from the seat's own observation | yes | `_exit_target` reads `view["col"]`, `view["facing"]`, `motion.effect/frames/to` of a figure already in `obs["figures"]`; `sight_edges` reads only `obs["me"]["col"]`. No engine, state or other-seat read. `to is None` is already what R-V43 puts in the observation, so the picture adds no fact. |
| 2 | Unseen-column band derives only from own observation | yes | `unseen_columns` is a function of `obs["me"]["col"]` and the window width. Independent of any figure position (QA `test_unseen_band_is_pure_function_of_own_column`, re-run). |
| 3 | Disguised (R-V25) and out-of-sight rivals leak nothing via draw list or wire | yes | Disguised figures go through the same guard path as guards; the new `sight` arg is not passed for `me`. The cut-off returns None (no draw) only for an extrapolated flip of an already-observed figure. Out-of-sight figures are not in `obs["figures"]`, so nothing is drawn for them. The new band adds only a `#rrggbbaa` colour on an existing rect key (no new key; QA test). QA tests for disguised identity and key sets re-run and pass. |
| 4 | Web/bridge payload | yes | `seat_draws(obs, ...)` takes only the seat's observation; `web/draw.js` change is opacity parsing only. `test_web_bridge`, `test_online_boundary`, `test_web_js` pass. |
| 5 | AI and encoder paths untouched | yes | `git diff --stat 5e7be78 dd26a68 -- pop agents server tools evaluation` is empty. Diff lists only `play.py`, `render/`, `web/draw.js`, GDD, tests, reports. Inference sees no draw output. |

## Tests run
```
PYTHONPATH=. uv run --extra play --extra online pytest -q tests/test_qa_pt1_fix.py tests/test_pt1_fix_render.py tests/test_pt1_scroll_visibility.py tests/test_web_js.py tests/test_online_boundary.py tests/test_web_bridge.py tests/test_leak*.py
90 passed, 1 xfailed in 3.01s
```
The xfail is the entry-flight case accepted by #228. Targeted only; full suite not run.

## Findings
No blocker, major or leak finding. Probed: derivation of every new input (source read), disguised and plain-rival draw equality (QA tests), draw-key sets, the bridge payload signature, and the AI/encoder diff (empty).
- [cosmetic, unverified] A flip shortened by a wall or gate is drawn at nominal span until cut off (QA note). It reads only observed fields, so it is a look issue, not a leak.
- Observation: a seat that sees a flip leave and is then cut off learns nothing beyond the existing `to: None`.

## Leak findings
none found; probed as above.
Baseline fairness: not affected (no AI or baseline change).
Reward and training method: not affected.
Checkpoint reproducibility: not affected; no weights touched.
Train / held-out separation: not affected; `evaluation/` and `tools/` untouched.
Evaluation validity and confounds: no evaluation was run; this is a render-only review.
Local inference performance: not measured (no inference path changed).
Replay and fallback: not affected (no `pop/` or runner diff).
Training-run readiness: not applicable to this task.

## Known limitations
Not checked: hosted browser page, a real on-screen flip screenshot, full suite.

## Unresolved findings
None blocking. Saad's three choices from the QA report (cut-off versus hold, 0.45 opacity, left-side dimming on clamped windows) remain his.

## Requested next action
Orchestrator Gate 3.

## Student decision required
None.
