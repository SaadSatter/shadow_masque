---
handoff_id: HO-BL3-qa
task_id: BL3
date: 2026-12-15
from: qa
to: evaluation-specialist
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/BL3-tech-lead.md@a3753e3 (work commit 12f5c2b)
reviewed_commit: 12f5c2b
source_branch: gate/BL3-qa
source_commit: see git log
verdict: ACCEPT WITH NOTES
student_decision_required: no
---

# BL3 QA (Gate 1)

## Full suite (clean worktree at 12f5c2b, command as briefed)
`4836 passed, 72 skipped, 49 xfailed, 30 warnings in 841.96s (0:14:01)`

The worktree was clean at start. My own untracked `tests/test_bl3_qa.py` appeared after collection began, so it is not in that count. Alone: `tests/test_bl3_qa.py` gives `70 passed, 2 xfailed in 44.28s`.

## Browser
No browser was used. The web panel was checked only by reading `web/keys.js` and `web/online.js` and by the TL's node and parity tests. The websocket protocol was driven for real (below).

## Acceptance criteria
| Point | Met? | Evidence |
| --- | --- | --- |
| Client can only send the 3 ids; else `bad_mode` | met | `server/modes.py` ROOM_MODE_IDS, `server/app.py:312`. Real localhost websocket (`OnlineServer`, `join create`) probe: each of the three ids creates a room whose state stream runs; 13 malformed modes (trailing space, upper case, `baseline-4`, `baseline-weapon-spk4`, newline, empty, long string, `../agents`, int, list, dict, bool) all return `bad_mode`. `Match(rival=unlisted)` and `make_match(unlisted)` raise. |
| Each bot sees only its own observation and legal list | met | built on `MacroController`; no engine import (AST test by TL); `GuardWatchView.standing` is built from `obs["figures"]`; no `GameState`, seed or owner access in the file; state messages to the client carry none of the forbidden keys (seed, trace, owner, source and so on). The hello carries only the caller's own token. |
| Deterministic | met | fresh instances, same trace on seeds 11 and 12 (my probe) plus the TL's. |
| `agents/`, `pop/`, default baseline, TR-3 pins unchanged | met | `git diff --name-only ddb6320..12f5c2b` is 7 paths (server x3, web x3, one test); no `agents/` or `pop/`. TR-3 tests are inside the full suite. |
| Styles behave as named | met with notes | traces below. |
| Survive-the-opening test is real | met, with a caveat | mutation: removing `_clear_of_spikes` alone leaves 0 deaths, but removing it and the `GuardWatchView._spiked_beside` planner watch gives 12 deaths (Hunter and Skirmisher as seat B, frame 225); control `baseline-4-spk1` as seat B dies at frame 87 on seeds 0 to 3. So the test fails when the fix is removed. Caveat: against an idle rival the four seeds give identical traces (the seed does not matter), so the 24 tests are 6 distinct traces. |

## Style evidence from traces
- Hunter: wins 6/6 against an idle rival across rooms from the arena starts, both seats. Against the default baseline in the arena (seeds 5 to 10, both seats): 11 wins, 1 loss.
- Disarmer: opens with SWEEP before any LUNGE in the traces when the rival is 3, 5 or 6 cells away (SWEEP 2 to 4 times per duel, then LUNGE once the sword is gone). Arena vs default baseline: 11 wins, 1 loss. Never throws.
- Skirmisher: THROW fires from range 4 and no throw at an unarmed rival; after the throw it moves, fetches (traces show RIGHT, RUN_JUMP, STANCE_UP then LUNGE). Arena vs default baseline (seeds 5 to 10, both seats): 4 wins, 8 losses.

## Findings
- BL3-QA-1 (minor, reproduced). Standoff. Hunter and Disarmer each take 0 wins in 1800 frames against the default baseline (and `baseline-weapon-spk4`) when placed in the Gatehouse facing four cells apart: `place={"A": (2,0,1,+1), "B": (2,0,5,-1)}`, seed 1. Both cross over once (JUMP_RIGHT and JUMP_LEFT), then turn LEFT 107 times and RIGHT 107 times, WAIT 191 times. Hunter is supposed to "press combat", so this is a gap. At gap 3 and 6 it fights. Test: `tests/test_bl3_qa.py::test_no_standoff_at_four_cells_against_the_default_baseline` is `xfail(strict=True, reason="BL3-QA-1")`. Both parametrisations fail today as expected. The default baseline does the same, so this is a mutual stall, and it is rare in the real arena starts (0 draws in 12 arena duels each).
- BL3-QA-2 (minor, reproduced). Skirmisher is weak against the default baseline in the arena starts: 4 wins, 8 losses (seeds 5 to 10, both seats), though it is above half on the tuning scenarios (TL: 57/27/8). Hunter and Disarmer are 11/1. "Very capable" is not shown for the Skirmisher. For the Evaluation Specialist.
- BL3-QA-3 (minor, reproduced). Idle-rival deaths on tuning starts (seed 9, 900 frames, both seats): 14 of 138 runs the bot dies to an idle opponent (hazard starts I3, B2). Disarmer dies at B2-b (frame 116) and I3-c (frame 90), where Hunter does not. The default baseline dies in 24 of 92 of the same runs, so this is an improvement, not a regression.
- BL3-QA-4 (cosmetic). `server/baseline_trio.py` `SkirmisherBaseline.choose` has dead code `if False and disarmed(...)`. Docstring says the keep-away band is 3 to 6 cells but the code uses 2 to 4. The unused import `disarmed` is only reached by the dead branch.
- Note: the three styles are not in `agents.modes.RIVAL_IDS`, so they exist only in the online server. This matches the TL's disclosed deviation.

## Not covered
No browser run; no hosted Pyodide build (the styles are not in it); no held-out H6/H7 run (not touched, as required).

## Next action
Evaluation Specialist (Gate 2). No blocker found.
