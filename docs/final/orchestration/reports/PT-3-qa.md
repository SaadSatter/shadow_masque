---
handoff_id: HO-PT-3-qa
task_id: PT-3
date: 2026-12-05
from: qa
to: evaluation-specialist
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/PT-3-tech-lead.md@4804f20
source_branch: gate/PT-3-qa
source_commit: see git log (this branch head; tests in tests/test_pt3_qa_probes.py)
reviewed_commit: 4804f2059f876d115c3037e4ae498b0be8e8bf2a
verdict: ACCEPT WITH NOTES
scope: PT-3 opponent hearts HUD (hud.opponent_hp, hud.opponent_max_hp), desktop, web bridge, online
next_action: Evaluation Specialist (knowledge boundary), then Gate 3
student_decision_required: no
---

# PT-3: qa report

Status: done. Targeted tests only (brief); no full suite run by QA (TL reported 3487 passed).

## Work completed
Reviewed 4804f20 (work 2f0ff7c). Ran targeted tests, scope and `pop agents` diff, audited b030b8a line by line, wrote 4 independent probes, ran a real online server and two websocket clients, and rendered the desktop hearts.

## Paths
`tests/test_pt3_qa_probes.py` (new), this report. Screenshots (outside git): `/private/tmp/claude-501/s/244113509349/scratchpad/qa/desktop.png` SHA-256 `f1affb39ecc64db341d27569a8f98ff2bd6de20da27482b07878efd98ae3bd59`: desktop placeholder Renderer at 3x, hearts panel drawn with hp 1 of 3 for the opponent (blue-grey at bottom right). No browser screenshot (no browser run).

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Only the two hud keys added | Yes | `git diff --name-only 0c705c0..4804f20` is within permitted paths; live ws message has exactly `opponent_hp`, `opponent_max_hp` as ints added to `hud`; `test_only_two_int_hud_keys_added_and_not_in_seat_view` |
| 2 | Absent from seat_view, observation, encoder; TR-2 encoded obs identical | Yes | `git diff 0c705c0..4804f20 -- pop agents` is 0 lines; TL test `test_never_in_seat_view_and_ai_observation_is_unchanged` passes |
| 3 | Each seat gets only the other seat's hearts | Yes | `test_seat_swap_each_seat_sees_the_other` (A/B), TL server test |
| 4 | Immediate update on damage | Yes | TL test passes (next-tick payload) |
| 5 | Reset on restart/rematch | Yes | `test_rematch_restores_full_hearts` passes |
| 6 | AI, baseline, human-vs-human | Yes (by tests) | TL tests for human_vs_ai, baseline, local two players, server pass |
| 7 | Disguise/location not revealed | Yes | `test_disguise_flip_changes_nothing_on_the_other_seats_wire`: full serialized payload byte-identical with rival B disguised vs not; TL in/out-of-sight test passes |
| 8 | b030b8a edits only allow the two keys | Yes | see below |
| 9 | Desktop and online paths run | Partly | Real `python -m server` on free port 48123 plus two ws clients: state message carries the keys, allowed top-level fields only. Desktop renderer drawn headless (dummy driver). `play.py` live session not run |
| 10 | Screenshots | Partly | desktop only (above); no browser |
| 11 | Determinism | Yes | `test_determinism_same_seed_same_wire` |

## b030b8a audit (six existing tests edited; not the six named in #227)
- `test_eval_t39_boundary.py`, `test_t39_camera.py`, `test_web_bridge.py`: one added line each, rebuilding the expected draw list via `with_opponent_hearts(..., episode_hearts(episode, other seat))`. The comparison of the page draw list to an independent rebuild is kept; it now also pins the extra hearts to the true other-seat hp. Nothing weakened.
- `test_gate_w3_eval_T14fix1_probes.py`, `test_qa_T22_probes.py`, `test_qa_T25_probes.py`: wire text now `.replace("opponent_max_hp","x").replace("opponent_hp","x")` before the substring "ppo" search. Only those two exact key names are blanked; any other "ppo" or other leak word is still caught. A leak using those key names with other content is not caught by these three, but the values are ints and the key-set tests cover `hud` structure. Minor residual: if the key names ever carry non-heart data, these probes would not notice.
- The four named top-level key-set tests were unchanged and pass (218 passed incl. T44 frozen-file tests).

## Tests run
```
218 passed in 116.71s   (pt3 hud 11 + my 4 + the 11 edited/named boundary files incl. t44_qa, t44c1_qa)
load average 6.12 (timing not relevant)
```

## Findings
No blocker or major.
- minor (unverified live): `tests/test_pt3_opponent_hud.py:160` `test_play_py_versus_panel_draws_them` only greps `play.py` source for strings; it would pass if the call were dead code. `play.py:370-371` does call it. Desktop session not run live.
- minor: no browser run; web `.js` unchanged and untested by QA for the right-side hearts and the longer `hud.text`.
- note: TL's deviation (no `pop/versus.py` accessor; `render.draw_list.episode_hearts` reads `episode._duel`) is honoured by diff; the render layer reading a private attribute is a design choice for the orchestrator.
- note: an unrelated process already listens on 127.0.0.1:8765; use another port when reproducing.

## Not checked
Full suite, live `play.py` session, browser/Playwright smoke and screenshot, restart/rematch over the live server.

## Requested next action
Evaluation Specialist for the knowledge boundary, then Gate 3.
