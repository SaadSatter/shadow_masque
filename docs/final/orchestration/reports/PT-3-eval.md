---
handoff_id: HO-PT-3-eval
task_id: PT-3
date: 2026-12-05
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/PT-3-qa.md@a4d441e
source_branch: gate/PT-3-eval
source_commit: a4d441e
reviewed_commit: a4d441e (work 4804f20)
verdict: ACCEPT
scope: PT-3 knowledge boundary for hud.opponent_hp / opponent_max_hp
next_action: Gate 3
student_decision_required: no
---

# PT-3: evaluation-specialist report

Status: done. No new files besides this report. evaluation/heldout/** not opened.

## Work completed
Read the QA report, then checked the boundary from the code diff rather than from tests alone.

## Paths
This report only.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Only the two hud keys added per seat | Yes | `with_opponent_hearts` (render/draw_list.py) adds `opponent_hp`, `opponent_max_hp` (ints) to `hud`, plus draw rects and a text suffix. Called only at web/bridge.py:329 (display payload) and via `episode_hearts` at play.py. |
| 2 | Absent from seat_view, AI observation, encoder; TR-2 encoded obs identical | Yes | `git diff 0c705c0..4804f20 -- pop agents tools` is 0 lines. No module under `agents/`, `pop/`, `tools/rl/` imports `render` or `web`. The new keys exist only in the display payload built after `observe()`, so AI seats and the encoder cannot receive them. Encoder and leak tests (rl_encoder, t41_encoder, t28prep_encoder_view, TR2I_eval, leakage) pass. |
| 3 | No disguise/location/trap-ownership leak | Yes | Fields are hp and max_hp of the other rival, read via `episode._duel.rivals[seat].kid` (read-only; no writes, no engine call). QA's disguise-flip test shows the wire byte-identical with rival B disguised or not. Hearts do disclose the other rival's damage state, the intended PT-3 design (#226); max_hp is constant. |
| 4 | b030b8a edits allow exactly those keys | Yes | Consistent with QA's line audit; I confirmed the three probe edits blank only those two key names. |

## Tests run
```
python -m pytest -q -p no:cacheprovider tests/test_pt3_opponent_hud.py tests/test_pt3_qa_probes.py tests/test_rl_encoder.py tests/test_t41_encoder.py tests/test_t28prep_encoder_view.py tests/test_TR2I_eval.py tests/test_leakage.py
88 passed in 2.00s
```

## Findings
No blocker or major.
- minor (note): `render.draw_list.episode_hearts` reads the private `episode._duel`. Display layer only; no AI path imports render. If a future change makes an AI seat consume a web payload, this becomes a leak path. Suggest a guard test that agents/, pop/ and tools/rl/ never import `render` or `web` (Tech Lead, outside my paths).
- minor (carried from QA): the three edited probes would not notice non-heart data under the two key names; int-typed key-set tests cover it.
- Disclosure: in local two-player mode one page holds both seat payloads (existing design), so each human can see the other panel by design; unchanged by PT-3.

## Leak findings
none found. Probed: diff of pop/agents/tools (empty), import graph from AI code to render/web (none), encoder and observation tests, disguise-flip wire equality, seat swap.

## Baseline fairness
n/a: no change to baseline or observation/macro affordances.
## Reward and training method
n/a: no trainer or reward change.
## Checkpoint reproducibility
n/a: no weights or encoder change; encoded observation unchanged.
## Train / held-out separation
Unaffected; no change under tools/rl; heldout not opened.
## Evaluation validity and confounds
n/a: no comparative run; no new evidence claimed.
## Local inference performance
not measured: no inference-path change.
## Replay and fallback
Unaffected: no pop/runner change (0-line diff).
## Training-run readiness
not assessed; PT-3 does not touch training.

## Known limitations
Not run: full suite, live play.py, browser.

## Unresolved findings
The two minors above.

## Requested next action
Orchestrator Gate 3.

## Student decision required
No.
