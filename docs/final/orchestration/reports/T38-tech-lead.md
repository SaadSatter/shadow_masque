---
handoff_id: HO-T38-tech-lead
task_id: T38
date: 2026-11-30
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/T38.md@5ad7597
source_branch: task/T38
source_commit: 2b966e89d98e0c831680f1b2db6feb705358e630
reviewed_commit: n/a
verdict: n/a
---

# T38: tech-lead report

Status: done

## Work completed
Added a trap key per seat that sends the existing `RIG` through the same per-frame input path as every other key: seat A **E**, seat B **;** (Semicolon). Against an AI and online either key rigs the player's own seat (#55). No engine (`pop/`) change. Documented the guard-draw tell (#171) as R-V15a / R-V46. Failing tests were committed first (1e17c1c).

## Paths
play.py (RIG_KEYS, versus_input, rig_key_names), web/bridge.py (RIG_KEYS, seat_input, to_seat_keys, ALL_KEY_NAMES, _held), web/keys.js (RIG_CODE_TO_KEY, hints), web/online.js (comment), tests/test_t38_rig_key.py (new, 20 tests), docs/RULE_SOURCE_MAP.md (R-V45, R-V46), docs/final/VERSUS_SPEC.md, WEB_BUILD.md, GAME_MODES.md, ONLINE_PLAY.md.

Key choice: E and ; clash with no binding (WASD F G T lshift, arrows . / ' rshift, R/Enter). ; is added to `shouldPrevent` (Firefox quick find). Server accepts them via ALL_KEY_NAMES (now 18 names; MAX_KEYS 16 counts held keys only).

Design note: to avoid editing existing tests, the rig keys are in separate maps (`RIG_KEYS`, `RIG_CODE_TO_KEY`) rather than inside `VERSUS_KEYS`/`KEY_MAP`/`CODE_TO_KEY`, which existing tests pin to exact contents (test_t19_controls, keys.test.js count 16, test_t22_pygame). No existing test edited; old->new list: none.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | key -> RIG in pygame, local web, online | yes | test_t38: play_py, pygame spy (local + AI), bridge (both modes), online (both seats) |
| 2 | hints and docs | yes | keys.js hints; docs listed above; README change below |
| 3 | illegal RIG refused as for an AI seat; other seat byte-equal | yes | test_illegal_rig_..., trap-limit test, byte-equal tests (key vs direct RIG; with vs without hidden trap, observation, bridge payload, online messages) |
| 4 | #171 documented | yes | VERSUS_SPEC R-V15a; rule map R-V46 |

## Tests run
```
uv run --frozen --all-extras pytest -q -rfs   (clean committed tree at 2b966e8)
2492 passed, 33 skipped, 6 xfailed, 2 warnings in 526.71s (0:08:46)
```
An earlier run (before 2b966e8) had 3 failures from my first keys.js version altering CODE_TO_KEY count and the "work too" hint text pinned by web/keys.test.js and others; fixed by the separate-map design.

## Findings
No findings. Not run: real browser, cocoa pygame, two-seat online headless browser (QA's job per brief); only dummy-driver pygame and node unit checks done.

## Known limitations
- The pygame test spies `versus_input` with a faked `get_pressed`; it does not drive real OS key events.
- Holding the key after a rig retries RIG each frame and is refused (same as holding TAKE); telemetry logs these as refused.
- Online/AI hint mentions the other set's trap key as a trailing sentence.

## Unresolved findings
None.

## README change for Saad (protected file, not edited)
In the controls section add: seat A **E**, seat B **;** rig the floor ahead as a trap (same rules as the RIG action: 4 traps, one-shot).

## Requested next action
Commit to review: report commit on task/T38 (source 2b966e8)
What changed: a human key (E / ;) that submits RIG through the normal key path in pygame, local web and online; hints; docs; guard-draw tell documented as intentional.
How to check it: `uv run --frozen --all-extras pytest -q tests/test_t38_rig_key.py`; manually in `play.py ARENA --versus` stand facing plain floor, press E (A) or ; (B); browser local and two-seat online (use ports other than 8000/8765).
What I am unsure about: key choice (Saad may prefer others); whether the trailing hint wording suits; headless-browser and cocoa checks not done.
Touches the knowledge boundary or AI seat: yes (action set / legal actions input path; no engine or observation change), so Gate 2 applies.

## Student decision required
none
