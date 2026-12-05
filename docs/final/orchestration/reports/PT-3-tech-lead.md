---
handoff_id: HO-PT-3-tech-lead
task_id: PT-3
date: 2026-12-05
from: tech-lead
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-3.md@c053b39
source_branch: task/PT-3
source_commit: 0c705c054d5f790e072f587c555279dc2a48417a
reviewed_commit: n/a
verdict: n/a
scope: Step 1 information-boundary check for the opponent health HUD; no code written
next_action: Saad decides the boundary proposal below; then re-dispatch PT-3 implementation
student_decision_required: yes
---

# PT-3: tech-lead report

Status: blocked (Step 1 found the opponent's hearts are NOT available to the client; per the brief I stopped and wrote the proposal)

## Work completed
Branched `task/PT-3` from `experiment/scroll` 0c705c0 (the brief's base). Traced every path that reaches a seat or client for the opponent's hp. Wrote no code and no tests. This report is the only change.

## Paths
`docs/final/orchestration/reports/PT-3-tech-lead.md` (this file).

## Step 1 evidence: the opponent's hearts are not in any seat or client message
- `pop/versus.py` `observe()` (line 1211): `obs["me"]` carries own `hp`/`max_hp` (from `observation.build`, `KID_KEYS`). The other rival appears only inside `obs["figures"]`, and only when `sees_figure` holds (within 4 columns and 1 row, inside the window). Its figure dict has `kind, row, col, facing, posture, stance, armed, motion` and no `hp`. A disguised rival is built with the same fields as a guard (R-V18). No hp field for the other seat exists anywhere in the observation.
- `render/draw_list.py` `hud()` (line 599) and `heart_draws()` (line 322) read only `obs["me"]`. `seat_payload` returns exactly `{"seat_view", "draw", "hud"}`.
- `web/bridge.py` `_seat_payload` and `payload()` add only `outcome`, `mode`, `seat`, `rival` (label). `server/match.py` `STATE_FIELDS = ("rival", "seat_view", "draw", "hud", "outcome")` is the whole server-to-client state message.
- Boundary tests pin these key sets, so any added field is a deliberate boundary change that fails them: `tests/test_online_boundary.py` (ALLOWED_STATE, line 19), `tests/test_t22_server.py:17`, `tests/test_eval_t18_rooms.py:207`, `tests/test_gate_t14_eval_boundary.py:13`, `tests/test_eval_t39_boundary.py:68`, `tests/test_web_bridge.py:110`.
- A human can infer the opponent's health today only by watching a visible duel. When the rival is out of sight, the seat cannot know it.

So implementing PT-3 needs new information to reach the client. The brief says stop here.

## Proposal for Saad (information-boundary change; not implemented)
Goal: fixed bottom-of-screen display of the opponent's three hearts, both seats, all modes, with no leak of location, disguise or other hidden facts.

1. Exact field. One new display-only integer pair in the HUD half of the client message, not in `seat_view`: `hud["opponent_hp"]` and `hud["opponent_max_hp"]` (for example 2 and 3). Nothing else about the opponent: no cell, room, distance, visibility flag, disguise, stance, armed state.
2. Who receives it. Each seat receives only the other seat's hearts, in its own payload. In `human_vs_ai` the human gets the AI's hearts; the AI's observation is not touched. In `local_two_players` both seat payloads carry it. In online human-vs-human the server puts each human's opponent hearts in that human's own state message only.
3. Where it is computed. In the bridge layer from the authoritative `Duel` (`duel.rivals[other].kid.hp` and `max_hp`), after `episode.observe(seat)` has returned, attached by `web/bridge.py` `_seat_payload` into `hud`. `server/match.py` `STATE_FIELDS` already forwards `hud`, so no new top-level key. `pop/` and `pop/observation.py` are unchanged. If the bridge cannot read the duel hp without an accessor on `VersusEpisode` (in `pop/`), the brief needs that one path added; to be confirmed at implementation time.
4. The AI encoder does not see it. The encoder (`agents/rl/**`) reads the seat observation passed to the controller (`ep.observe(seat)`), which is unchanged, so TR-2's observation space, action space, weights and combat are untouched. A test would assert `observe(duel, seat)` is identical with and without the change and that the new keys never appear in `seat_view`.
5. Leak tests. The value is a function of hearts only: a test would assert that moving or disguising the opponent with equal hearts leaves the payload identical, and that key sets change only by those two `hud` keys. The six pinned boundary tests above (existing tests) would be updated deliberately to allow exactly those keys.
6. Residual leak, named plainly. Hearts reveal that the opponent has been damaged even when the seat did not see it (a trap or guard hit out of view). That is the requested behaviour ("visible regardless of location"), but it is new hidden-information exposure under AGENTS.md ("no seat ever sees ... other rooms"; clients never receive other-seat data "even if the page would not draw it"). It does not reveal where, who, or disguise.
7. Reset on restart and rematch. The value is read live from the new duel on every payload, so it resets with the match; tests would cover restart and rematch.
8. Rendering (after approval). Three hearts with the existing 7x6 shape in a distinct colour (for example blue-grey instead of the player's red) and a small label, fixed on the `hud` layer at the bottom edge, in `render/draw_list.py`, `web/draw.js` if the client draws the HUD itself, and desktop `render/draw.py`/`play.py`. GDD HUD section and tracker row marked student-requested, playtest-driven.

Why this is Saad's call: it adds a field to the client message and shows a seat a hidden fact (the other rival's health) from outside its window. Decision #226 records the request but quotes no approval of a new message field, so I did not assume it.

## Acceptance criteria to evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Step 1: determine whether opponent hearts reach the client | Answered: no | traces above |
| 2 | If not, stop and write a proposal; do not implement | Yes | this report |
| 3 | Implementation, tests, screenshots, GDD, tracker | Not done by design | blocked on Saad |

## Tests run
None. No code changed, so no full suite run. Only reading and `git` commands were used.

## Findings
No defects. Reproduced fact: opponent hp is absent from `observe()` output and from the client message.

## Known limitations
Nothing was built.

## Unresolved findings
None.

## Requested next action
Orchestrator: take the proposal to Saad. If approved (field names, bridge-attached, deliberate update of the six pinned boundary tests), re-dispatch PT-3 with those paths permitted. I would then write failing tests first, then the HUD.

Commit to review: n/a (report only)
What changed: nothing in code
How to check it: read `observe()` in `pop/versus.py` near line 1211 and `hud()` in `render/draw_list.py` near line 599
What I am unsure about: whether the bridge can read the duel hp without a `pop/` accessor; whether hearts should still show once the opponent is dead or the match is over
Touches the knowledge boundary or AI seat: yes (Gate 2 would apply if approved and built)

## Student decision required
Approve or amend the boundary change in "Proposal for Saad": add `hud.opponent_hp` and `hud.opponent_max_hp` (display-only, bridge-attached, not in `seat_view`, not seen by the AI encoder), accepting that a seat learns the other rival's health regardless of where it is, and allow editing the six pinned boundary tests.
