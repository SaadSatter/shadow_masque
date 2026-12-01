---
handoff_id: HO-T38-evaluation-specialist
task_id: T38
date: 2026-11-30
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/T38-qa.md@3436466 (and T38-tech-lead.md@4d951a6)
source_branch: gate/T38-eval
source_commit: see the commit that holds this file (git log -1 gate/T38-eval)
reviewed_commit: 3436466 (code 2b966e8)
verdict: ACCEPT WITH NOTES
---

# T38 Gate 2: evaluation specialist

## Verdict
ACCEPT WITH NOTES. No leak reproduced, no change to the AI seat's action set. No training, no H6, no paid call, no production code edited.

## Checks
1. **Action set and legal actions unchanged for AI seats.** `git diff --name-only 31522d7 3436466 -- pop agents tools server evaluation` is empty (also pinned by a test). The change is front end only (`play.py`, `web/bridge.py`, `web/keys.js`, `web/online.js`). Macro vocabulary and encoder are untouched: `RESERVED == ("RIG_TRAP",)`, 9 `MACRO_SLOTS`, `RIG_TRAP` still masked in the encoder (`agents/rl/encoder.py:26`). The baseline file is unchanged. The key only produces the `RIG` string that the engine already accepted or refused; legality, the 4-trap limit and the kneel are the engine's. Measured: pass.
2. **Hidden information (trap ownership).** Existing byte-equal tests (observation, bridge payload, online messages; `tests/test_t38_rig_key.py`) pass (20 passed). I closed QA N3 with `tests/test_eval_t38_gate2.py::test_seat_b_in_sight_sees_the_same_draw_list_with_and_without_the_hidden_trap`: B placed 3 columns from A (B's observation confirmed to contain A as a `figures` entry), A rigs, and after the kneel B's whole `_seat_payload` (draw list, HUD, `my_traps`) is byte-equal frame by frame to the same game with the trap deleted. B's `my_traps` is `[]`. So the only thing B can see is A's visible kneel, which is behaviour any AI seat's RIG also shows (R-V43 sight), not ownership. Pass. Limit: this covers local two-player bridge payloads; online server payloads rely on QA's browser check and the Python online test.
3. **#55 own-seat rig in AI and online modes.** Code read: `bridge.to_seat_keys` renames either key into the sender's own seat; `human_vs_ai` reads both rig keys for the player seat; the AI seat never reads keys. `test_human_vs_ai_either_rig_key_rigs_the_players_seat` and `test_online_either_rig_key_rigs_the_senders_own_seat` pass; QA's headless browser run showed A pressing `;` rigs A and B unaffected (automated, QA's evidence). Pass.
4. **#171 guard-draw tell.** `VERSUS_SPEC.md` R-V15a and `RULE_SOURCE_MAP.md` R-V46 state it as an intentional behavioural tell, using only what both seats see within 4 columns (R-V43), and separate it from implementation leaks. Documentation only; no engine change. Pass.

## Tests run
```
uv run --frozen --all-extras pytest -q tests/test_eval_t38_gate2.py tests/test_t38_rig_key.py   -> 23 passed (3 new + 20)
uv run --frozen --all-extras pytest -q tests/test_baseline.py tests/test_eval_t19.py tests/test_t28_fix2_sight.py tests/test_t28_fix3.py -> 31 passed, 3 skipped
```
I did not rerun the full suite (QA ran it at 4d951a6: 2492 passed; only my one test file was added since).

## Findings
No defects. Notes:
- N1: the key takes priority over draw and attack in `versus_input`/`seat_input` (`take`, then `rig`). Human input only; an AI seat does not use this path. Holding E during a fight sends a refused RIG each frame instead of the attack. Intended per TL ("same as TAKE"); Saad may want the priority reviewed in playtest.
- N2: telemetry now records many refused RIGs from a held key; any analysis that counts refused actions as a skill signal must filter human-key refusals. Telemetry Analyst should know.
- N3: with human RIG now easy, hidden-trap matches may reach the PPO policy as opponent only if a human plays it; the policy's `RIG_TRAP` stays masked, so it cannot rig and cannot be evaluated against trap use. This is existing design, not a T38 regression, but trap-aware evaluation claims cannot be made.
- N4: QA's N2 (cocoa key codes for E and `;`) remains open.

## Required sections
Leak findings: none found. Probed: AI boundary file diff (empty), encoder slots and mask, seat-B payload with the trap removed in sight (byte-equal), `my_traps` for B, key renaming in `to_seat_keys`, no `rig`/owner field per QA's frames.
Baseline fairness: unchanged (`agents/versus_baseline.py` not in the diff); same observation and macros as before.
Reward and training method: not touched; no training run.
Checkpoint reproducibility: not touched; weights and encoder unchanged.
Train / held-out separation: not touched; `tools/` and `evaluation/` unchanged; no H6 read.
Evaluation validity and confounds: no comparative run made. Existing results stay valid because the AI path is byte-identical; human-vs-AI runs gain a new human input but the same engine action.
Local inference performance: not measured (no inference path changed).
Replay and fallback: unchanged; RIG keys feed the same `step`, and a refused RIG is logged as such. No fallback code touched.
Training-run readiness: not applicable to T38; no change to readiness.

## Requested next action
Orchestrator Gate 3.

## Student decision required
none
