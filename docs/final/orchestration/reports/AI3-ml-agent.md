---
handoff_id: HO-AI3-ml-agent
task_id: AI3
date: 2026-12-16
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/AI3.md@d0c6623
source_branch: ml/AI3 (pushed also to training/tr4-five-opponent-rl)
source_commit: e6a30725fd598e204a98fd086ba4d52b5b1bca3a
reviewed_commit: n/a
verdict: n/a
scope: three selectable AI policies (Aggressive, Average, Easy) behind the online AI button, built per room
next_action: QA, then Evaluation Specialist Gate 2 (new policies on the AI seat), then orchestrator Gate 3
student_decision_required: no
---

# AI3: ml-agent report

Status: done

## Work completed
- Tests first: `tests/test_ai3_difficulty.py` (22 tests) written and seen failing, then the code.
- `server/ai_trio.py`: ids `ai-aggressive` (TR-4 Pressure: tr4-run-1 + tr4-pressure + tr4-throw), `ai-average` (TR-4 Tactics: tr4-run-1 + tr4-melee + tr4-throw), `ai-easy` (TR-3: tr3-run-1). Builds the policy per room from explicit path and SHA-256 pairs (the constants already in `sm_playtest.py`), by calling Saad's loaders (`sm_playtest._tr3_rival`, `sm_tactics`, `sm_pressure`). It reads and changes no process-wide state, so `agents.modes` and `agents.rl.policy` stay as the SM_RIVAL pin left them. The plain `ai` mode still follows that pin.
- `server/modes.py` and `server/match.py`: the three ids join `ROOM_MODE_IDS` (anything else gives `bad_mode`) and `Match._new_game` builds the chosen policy behind the same 0.04 s `TimeLimitedRival`, in the BL3 pattern.
- Client: `web/keys.js` (`AI_CHOICES`, `opensAiChoice`, `aiChoiceId`; `lobbyView` untouched), `web/online.js` (`showAiChoice`), `web/online.html` (`#ai-pick`). Clicking AI shows Aggressive / Average / Easy; a click sends only the fixed id.
- Labels: picker "Aggressive", "Average", "Easy"; in-game rival label "AI Model (Aggressive)" etc. (honest mode name, #88).
- Fallbacks: the same `ModeRival` and `TimeLimitedRival` as every AI room. A failed, illegal or slow answer is no input and is logged `"source": "fallback"`. Pins are checked on every build; a wrong or missing file raises, with no substitute policy.
- Hosted Pages build: not changed. The picker is **online-server only**. The TR-4 navigation net is 2.79 MB (TR-3 is 0.45 MB) and I did not measure Pyodide runtime, so I did not touch `tools/web/build.py`.

## Paths
New: `server/ai_trio.py`, `tests/test_ai3_difficulty.py`, this report. Changed: `server/modes.py`, `server/match.py`, `web/keys.js`, `web/online.js`, `web/online.html`. Unchanged (a test diffs them against d0c6623): `agents/`, `pop/`, `rival_weights/`, `sm_*.py`, `tools/web/build.py`, `evaluation/`, and every existing test (additions only).

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | AI click opens the three, labels Aggressive/Average/Easy | yes | `test_page_list_matches_python_list_and_ai_opens_the_choice`, `test_online_client_sends_only_a_fixed_id` (node-evaluated keys.js). Not clicked in a real browser by me. |
| 2 | Client sends a fixed id; anything else `bad_mode` | yes | `test_create_refuses_unlisted_and_accepts_listed`, `test_server_offers_exactly_these_and_refuses_others` |
| 3 | Policy built per room; plain AI and Easy path keep working | yes | `test_choices_are_per_room_and_do_not_touch_process_globals` (SM_RIVAL=tr3, three rooms, globals unchanged, plain `ai` still ppo-tr3) |
| 4 | Pinned SHA-256 per weights file, labelled fallbacks, 0.04 s budget, own observation only | yes | `test_pins_on_disk_and_in_the_module`, `test_tampered_or_missing_weights_are_refused_with_no_fallback`, `test_a_failing_controller_is_a_labelled_fallback_not_a_replacement`, `test_slow_answer_is_replaced_by_wait_and_counted`, `test_a_room_plays_labels_honestly_and_sends_only_the_seat_payload`, `test_ai_trio_reads_no_engine_state_and_does_not_import_the_engine` |
| 5 | TR-3 weights, agents/, pop/, pins, eval set, existing tests unchanged | yes | `test_frozen_files_and_existing_tests_are_unchanged` |
| 6 | Hosted build only if size and runtime allow | not included | online-server only, see above |
| 7 | No training, no H6/H7, no performance claims | yes | none run, none made |

## Tests run
```
uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider   (clean committed tree at e6a30725fd598e204a98fd086ba4d52b5b1bca3a)
4889 passed, 72 skipped, 49 xfailed, 30 warnings in 885.66s (0:14:45)
```
Targeted: `tests/test_ai3_difficulty.py` 22 passed.

Inference timing (measurement only, two short arena duels vs the scripted baseline, one idle machine, ~38 decisions per policy): Aggressive median 0.73 ms, p95 3.35 ms, max 3.36 ms; Average median 0.72 ms, p95 3.31 ms, max 4.41 ms; Easy median 0.02 ms, p95 0.32 ms. Small sample, not a latency guarantee, and no strength claim.

## Findings
No blockers. Notes:
- [minor] The runner-level duel tests use a 240-frame window against the scripted baseline. They check legality, determinism and zero fallbacks, not strength. Strength and Saad's pasted results are his and unverified by us.
- [minor] Saad's `Pursuit.decide` computes the `TacticalPursuit`/`PressurePursuit` state per seat; I did not audit it beyond what the tests exercise. Gate 2 should check the hidden-information boundary of sm_tactics.py and sm_pressure.py (his audit file states it reviewed them).
- [minor] After a room starts, `#ai-pick` / `#baseline-pick` visibility on a return to the lobby follows the existing Baseline behaviour (not reset in `showLobby`); I kept parity rather than change it.

## Known limitations
- Online server only; hosted page unchanged. Browser click-through was not run, only node checks on keys.js and Python room tests.
- No WebSocket loopback test of the three ids; `_create` and `Match` are exercised directly.

## Unresolved findings
None beyond the notes.

## Requested next action
QA: review `ml/AI3` at e6a30725fd598e204a98fd086ba4d52b5b1bca3a; Evaluation Specialist: Gate 2 on the three policies as seat B (boundary, fallbacks, label honesty). Orchestrator: Gate 3.

## Student decision required
None.
