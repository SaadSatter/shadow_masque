---
handoff_id: HO-AI3-qa
task_id: AI3
date: 2026-12-16
from: qa
to: evaluation-specialist
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id)
consumed: docs/final/orchestration/reports/AI3-ml-agent.md@2c31b21 (brief docs/final/orchestration/tasks/AI3.md@d0c6623)
source_branch: gate/AI3-qa
source_commit: see the commit that adds this file
reviewed_commit: 2c31b2140187a22b24063d996a47ecee5f1f1f46 (code commit e6a30725fd598e204a98fd086ba4d52b5b1bca3a)
verdict: ACCEPT WITH NOTES
scope: Gate 1 of AI3, three selectable AI policies (Aggressive, Average, Easy) on the online AI button
next_action: Evaluation Specialist Gate 2, then orchestrator Gate 3
student_decision_required: no
---

# AI3: QA report (Gate 1)

Verdict: **ACCEPT WITH NOTES**. No blocker or major finding.

Browser: **not used.** No Playwright, no real click-through. The picker was checked only through the ML Agent's node-evaluated `web/keys.js` tests, which I ran as part of the suite. Criterion 1 (UI click) is therefore not verified in a browser.

## Results
- Full suite, clean worktree at 2c31b21: `uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider` finished with
  `4889 passed, 72 skipped, 49 xfailed, 30 warnings in 878.23s (0:14:38)`. This count equals the ML Agent's, so my new file was not collected in that run (I added it after the run began).
- My new file alone: `tests/test_ai3_qa_gate1.py`, `24 passed in 1.41s`. Run separately, not part of the 4889.
- Scope: `git diff --name-only d0c6623..2c31b21` lists only `server/ai_trio.py`, `server/match.py`, `server/modes.py`, `web/keys.js`, `web/online.html`, `web/online.js`, `tests/test_ai3_difficulty.py` (new) and the handoff. Nothing in `agents/`, `pop/`, `rival_weights/`, `sm_*.py`, `tools/web/build.py`, or any existing test. Yes, unchanged.

## Criteria
| Point | Met? | Evidence |
| --- | --- | --- |
| Only the three ids; anything else is `bad_mode` | met | `server/app.py:312` checks `ROOM_MODE_IDS`; my loopback test sends 12 bad values (wrong case, trailing space, underscore, path, non-strings, empty, list, dict) and gets `bad_mode` with no room made. The extra ids over the old list are exactly the three. |
| Websocket loopback creates each room on the real server | met | `test_loopback_creates_each_of_the_three_rooms_on_the_real_server`: real localhost sockets, each room starts on one join with `Match.rival` equal to the id, 30 ticks, state labels "AI Model (Aggressive/Average/Easy)". |
| Right weights per room, pins enforced, no substitute | met | On-disk SHA-256 of all five files equals the pins in `sm_playtest.py`. Appending one byte to any of the combat or navigation files, or a wrong pin with a right file, raises (6 cases plus 1). Classes: Aggressive is `PressurePursuit`, Average `TacticalPursuit`, Easy the TR-3 net; each call builds a fresh controller. |
| Plain `ai` and process pin unchanged | met | Building all three and a plain `ai` match leaves `agents.rl.policy.RIVAL_WEIGHTS`, `RIVAL_SHA256` and `modes._rival_class` equal; `rival_for("ai") == "ai"`. |
| 0.04 s budget, labelled fallbacks | met by code and existing tests | `Match` wraps the seat in `TimeLimitedRival` at `DEFAULT_BUDGET_S == 0.04`; fallbacks go through the same `ModeRival` log (`source: fallback`). I confirmed the wiring and the constant; the slow-answer and failing-controller behaviour rests on the ML Agent's tests, which passed. I did not re-time inference. |
| No hidden information to the client | met | Loopback state messages only contain keys from the seat payload set; none of seed, token, trace, owner, rng, fallback, source, sha256, weights, policy appear in any nested key. `sm_tactics.py`, `sm_pressure.py`, `sm_tr4.py` import no engine or `GameState`; they take the observation dict. |
| Frozen paths and existing tests unchanged | met | Diff above; the ML Agent's diff test also passes. |

## Findings
- [minor] `docs/.../AI3-ml-agent.md` says "No WebSocket loopback test of the three ids". Closed by my tests, no action.
- [minor] Not verified: the browser picker (`#ai-pick`) in a real browser, including visibility after returning to the lobby, which the handoff says follows Baseline parity.
- [minor] The ML Agent's handoff names `source_commit` e6a3072 and the prompt named 2c31b21; both are consistent (2c31b21 is the report-only child).
- [note, for Gate 2] The hidden-information claim about the `sm_*` loaders rests on import and key checks. I did not audit `Pursuit.decide` line by line, and the ML Agent did not either. Gate 2 should.
- No performance or strength claim is made or tested. No training, H6 or H7 run. No image evidence was taken.

## Requested next action
Evaluation Specialist Gate 2 on the three policies as seat B. Optionally a browser click-through of the AI picker before Gate 3.
