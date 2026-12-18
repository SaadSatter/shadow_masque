---
handoff_id: HO-G5-FPT-telemetry
task_id: G5-FPT
date: 2026-12-17
from: telemetry-analyst
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/G5-FPT.md@04c90f8
source_branch: gate/G5-FPT-telemetry
source_commit: 04c90f80a1cef3a99c8968a5d6ea941bd26f39ad
reviewed_commit: n/a
verdict: n/a
scope: counted facts from the 14 duel input traces of the final external playtest, 2026-12-17
next_action: orchestrator checks the facts against the Playtest Log and relays; Saad interprets
student_decision_required: no
---

# G5-FPT: telemetry-analyst report

Status: done. All numbers below are **counted from logs** (the traces) unless marked otherwise. This report states what the traces show, not what it means.

## 1. The sample

- Input: `traces/playtest/final-2026-12-17/` in Saad's main checkout, read-only. SHA256SUMS verified: 18 of 18 lines `OK` (`shasum -a 256 -c SHA256SUMS`).
- **14 trace files, 10 of them real duels, 4 of them zero-frame forfeit stubs** (reconciliation in section 5).
- **No per-seat telemetry exists** (no `*.jsonl`, no `*-host.json`). The server ran without `--playtest`, so `tools/telemetry/summarize.py` has no input and was not run. The schema 1/2 grouping of the telemetry procedure does not apply. Nothing in this report is a telemetry `idle`, `room`, `move` or `heart_lost` row. Everything is **re-derived by me** from the traces by replaying them through the engine (below).
- Trace format: one JSON object on one line per file (so a "line number" is always 1; the locator is the JSON field, for example `duel-GKTY-012-seed0.json: ticks[325..387]`). Fields: `seed`, `rival`, `ticks` (per frame, the resolved `[seat, action]` inputs), `releases`, `fallbacks`, `failed_decisions`, `forfeit`, `outcome`, `state_hash`. There is no build, commit, timestamp, wall clock, pause or disconnect field in a trace.
- Build: not in the traces. `server.log` line 1, `verify.py` and `local-manifest.json` (`build`) say `0378fa32`. The brief gives course commit 291978a. Not independently confirmed by me.
- Replay method: script in the scratchpad (not committed), run at coordination commit 04c90f8 with `pop.versus.arena_episode(seed)`, the same replay `server/trace.py` does, plus `started_move(seat)` and `observe(seat)` after every tick. **All 14 replays reproduced the recorded `state_hash` and `outcome`** (including the 10 duels' inputs, stale and replaced counts). Two runs of the script gave byte-identical output (`cmp`). That shows the engine at 04c90f8 plays these inputs to the same end; it does not prove the played build was 04c90f8.
- Rate: 12 frames = 1 second (`pop/versus.py` `TICKS_PER_SECOND`). Seconds below are frames/12, a game-time figure, not wall-clock.
- Seed is 0 in all 14 files. Room labels in this report are the traces' own opaque labels, shortened to the last six characters. They are not mapped to the arena here.

### Per duel (counted from logs)

Seat B in `rival` != null files is driven by the named rival (the `rival` field). Seat A is the other seat in every file. In `rival: null` files both seats are keyboard-driven (VSVY). The traces do not say who is a person; "human seat" below is inferred from `rival`, as the telemetry procedure does.

| # | file | seat modes (`rival`) | outcome (`outcome.reason`) | winner | frames / game-s | loser's hearts | invalid / stale / replaced (A; B) |
|---|---|---|---|---|---|---|---|
| 005 | VSVY-005 | two keyboard seats (null) | won:B | B | 908 / 75.7 | A 3 -> 0 (ticks 568, 764, 908) | 0,0 / 1,2 / 241,111 |
| 006 | VSVY-006 | two keyboard seats (null) | won:A | A | 68 / 5.7 | B 3 -> 0 in one tick (68) | 0,0 / 0,1 / 16,15 |
| 007 | VSVY-007 | two keyboard seats (null) | won:A | A | 856 / 71.3 | B 3 -> 0 (ticks 591, 834, 856) | 0,0 / 4,0 / 197,118 |
| 008 | RNRH-008 | A vs `baseline-skirmisher` | won:B | B (rival) | 603 / 50.2 | A 3 -> 0 (441, 538, 603) | 0,0 / 0,1 / 112,17 |
| 009 | RNRH-009 | A vs `baseline-skirmisher` | won:B | B (rival) | 482 / 40.2 | A 3 -> 0 in one tick (482) | 0,0 / 0,1 / 114,7 |
| 010 | RNRH-010 | A vs `baseline-skirmisher` | won:A | A | 527 / 43.9 | B 3 -> 0 (330, 511, 527) | 0,0 / 0,2 / 163,16 |
| 011 | GKTY-011 | A vs `ai-easy` | won:B | B (rival) | 166 / 13.8 | A 3 -> 0 (157 -1, 166 -2) | 0,0 / 1,0 / 56,4 |
| 012 | GKTY-012 | A vs `ai-easy` | won:B | B (rival) | 459 / 38.2 | A 3 -> 0 (184, 220, 459) | 0,0 / 0,0 / 69,10 |
| 013 | GKTY-013 | A vs `ai-easy` | won:B | B (rival) | 398 / 33.2 | A 3 -> 0 (366, 382, 398) | 0,0 / 0,0 / 32,9 |
| 014 | GKTY-014 | A vs `ai-easy` | won:B | B (rival) | 282 / 23.5 | A 3 -> 0 (250, 266, 282) | 0,0 / 2,0 / 57,6 |

Evidence for every row: `<file>:outcome` (reason, frames, inputs, invalid_inputs, stale_inputs, replaced_inputs) and `<file>:state_hash`; hearts from my replay (`observe(seat)["me"]["hp"]`). All 10 duels ended `status: terminal` before the 3600-frame limit (longest 908). All `fallbacks` are empty and `failed_decisions` is 0 in all 14 files. Hearts lost in one tick (VSVY-006 B, RNRH-009 A, 3 hearts at once): the cause is not identified by me.

Duels per room code: VSVY 3, RNRH 3, GKTY 4 (the numeric part of the file name, 001 to 014, is in file-time order; file mtimes 15:13 to 15:19 local for the 10 duels, mtimes are file metadata, not trace data).

Win tally from `outcome.reason`: **seat A won 3 of 10, seat B won 7 of 10** (A: VSVY-006, VSVY-007, RNRH-010; B: VSVY-005, RNRH-008, RNRH-009, GKTY-011 to 014). Of the 7 duels with an automated rival (RNRH 3, GKTY 4), seat A won 1 (RNRH-010), the rival won 6. Confidence high (direct fields, replay matches hash).

## 2. Findings

### 2.1 Quit (kind: quit)

| field | content |
|---|---|
| kind | quit |
| what | In all 10 duels `forfeit` is `null` and `outcome.status` is `terminal`, with a `won:A`/`won:B` reason. Nothing in these 10 traces records a forfeit, a timeout, or a pause. (Four other files do carry `forfeit`, see 2.2.) |
| where | `outcome.status`, `outcome.reason`, `forfeit` in each of the 10 duel files |
| how many (counted from logs) | 10 of 10 duels with frames > 0 reached a game outcome; 0 of 10 have a forfeit. 10 of 10 seat-A logs; the same 10 duels. |
| evidence | `duel-VSVY-005..007`, `duel-RNRH-008..010`, `duel-GKTY-011..014`: `forfeit: null`, `outcome.status: "terminal"` |
| confidence | high for "each of these 10 duels ended by the engine's own result". It does not show that nobody left afterwards (see Not shown by logs). |

### 2.2 Recorded forfeits in 4 zero-frame files (kind: quit)

| field | content |
|---|---|
| kind | quit |
| what | Four files have `forfeit` set to a seat, `ticks: []`, `outcome.status: "ongoing"`, `frames: 0`, no inputs. They never played a frame. |
| where | whole file |
| how many (counted from logs) | 4 of 14 files; 0 of 10 duels with frames. By file: KLKJ-001 `rival` null, `forfeit` A; NMTZ-002 `rival` "ai", `forfeit` A; NHEL-003 `rival` null, `forfeit` B; PJNW-004 `rival` "ai", `forfeit` A. Each room code appears once. |
| evidence | `duel-KLKJ-001-seed0.json`, `duel-NMTZ-002-seed0.json`, `duel-NHEL-003-seed0.json`, `duel-PJNW-004-seed0.json` (349 bytes each; NMTZ-002 and PJNW-004 are byte-identical, same sha256) |
| code locator | `server/match.py:317-321` and `:394-398`: `forfeit` is set when a seat that disconnected during `playing`/`paused` stays gone 15 s (`FORFEIT_GRACE_S`, line 42) |
| observation, not a cause | The shape (a human-vs-human room and an AI room, twice, files at 14:57 and 15:07) matches the two room checks `verify.py` in the same folder performs (host creates a human room, a guest joins, both close; then an AI room is created and closed). I could not confirm from the traces that these four files came from that script. |
| confidence | high that the four files exist and carry a forfeit with 0 frames; low on what produced them (small sample, no log of who connected). |

### 2.3 Stall (kind: stall), approximate

Method: a "gap" is the number of frames between two frames that carry an accepted input for that seat (or the duel start or end). A held key is one accepted input per frame, so a gap means no accepted input at all. Telemetry's own idle threshold is 36 frames (3 s, `server/telemetry.py` `IDLE_TICKS`); I list only gaps of 36 frames or more. Gaps count while a long move may be running, so they are not proof of waiting.

| file | seat | gap (frames, from-to tick) | game-seconds | room at that time (my replay) |
|---|---|---|---|---|
| GKTY-012 | A | 58 (105-163) | 4.8 | `0e0f0e` (entered tick 101, left at 230) |
| GKTY-012 | A | 62 (326-388) | 5.2 | `0e0f0e` (entered tick 259, stayed to the end) |
| GKTY-013 | A | 51 (82-133) | 4.3 | `0e0f0e` (entered tick 71, stayed to the end) |
| RNRH-008 | A | 36 (0-36), before the first input | 3.0 | `8c0174` |
| VSVY-005 | A | 41 (711-752) | 3.4 | `f65719` (from 689 to 777) |
| VSVY-007 | B | 42 (62-104) | 3.5 | `f65719` (entered 51) |
| VSVY-007 | B | 76 (438-514) | 6.3 | `f65719` (from 337 to 581) |

Counted from logs: 7 gaps of 36+ frames in the 10 duels. Seat A has one or more in 4 of 10 duels (GKTY-012 two, GKTY-013, RNRH-008 at the start, VSVY-005); seat B has two, both in VSVY-007 (1 of the 3 two-keyboard duels). The automated rival seat has none in the 7 rival duels. The longest gap in any seat is 76 frames (6.3 s, VSVY-007 B); the longest for a seat A is 62 frames (5.2 s, GKTY-012). Shorter gaps (under 36) are in the JSON, not listed.

Time per room, seat A, all 10 duels, counted from logs (frames in each room label by my replay; the label is the seat's own `observe` room; 12 frames = 1 s):

| duel | rooms visited in order (frames in room) |
|---|---|
| VSVY-005 | 8c0174 317, 0e0f0e 19, f65719 559, 02e162 13 (16 room visits) |
| VSVY-006 | 8c0174 34, f65719 34 |
| VSVY-007 | 8c0174 69, f65719 253, 02e162 534 |
| RNRH-008 | 8c0174 106, f65719 120, 02e162 137, ff0d63 20, 374ad6 220 |
| RNRH-009 | 8c0174 70, 0e0f0e 116, f65719 92, 374ad6 91, ff0d63 113 |
| RNRH-010 | 8c0174 56, f65719 70, 02e162 161, ff0d63 24, 374ad6 130, 0e0f0e 86 |
| GKTY-011 | 8c0174 29, 0e0f0e 85, 374ad6 52 |
| GKTY-012 | 8c0174 29, 0e0f0e 343, 374ad6 87 |
| GKTY-013 | 8c0174 26, 0e0f0e 348, 374ad6 24 |
| GKTY-014 | 8c0174 40, f65719 47, 02e162 19, ff0d63 156, 374ad6 20 |

Longest single room share for seat A: GKTY-012 `0e0f0e`, 343 of 459 frames; GKTY-013 `0e0f0e`, 348 of 398 frames; VSVY-007 `02e162`, 534 of 856 frames. In VSVY-005 seat A's room label changed 15 times. For the AI seat B in GKTY (4 of 4) the room label stays `02e162` the whole duel; in RNRH-009 B alternates between `02e162` and `f65719` from tick 91 to 473. Full per-room visit tick lists are in the replay JSON (scratchpad `fptout/a.json`, not committed).

| field | content |
|---|---|
| kind | stall (approximation) |
| what | Seat-A gaps of 36+ frames with no accepted input exist in 4 of 10 duels; long single-room stays (more than 340 frames) exist in 2 of 10 duels (GKTY-012, GKTY-013) |
| evidence | `ticks[...]` of the named files, tick ranges above; room labels from replay |
| confidence | low to medium: the traces carry no `idle`, no room events, a held dead key counts as input, and a duel may be only 68 frames. They cannot tell stuck from waiting from a rejected input (rejections are not in a trace: `invalid_inputs` is 0 in all 10 duels, and a refused input is never written to `ticks`). |

### 2.4 Mechanics started (kind: ignored mechanic), seat A and the VSVY seat B

Method: "started" = `started_move(seat)` rows from my replay (the engine's actually started moves, schema-2 telemetry's own definition). "Inputs" = accepted `[seat, action]` entries in `ticks`. A held key makes one input per frame, so inputs far exceed starts. Counts are starts (inputs in brackets only where they differ materially). `UP`, `DOWN`, `LEFT`, `RIGHT` (walk, climb) omitted from the table; full lists are in the replay JSON. "Never started" below means zero starts and zero accepted inputs unless noted.

| duel / seat | DRAW | SHEATHE | LUNGE | SWEEP | KICK | THROW | RIG | TAKE | stance inputs (up/down) | jump starts (JUMP_*, RUN_JUMP_*, hop flip) |
|---|---|---|---|---|---|---|---|---|---|---|
| VSVY-005 A | 2 | 1 | 0 | 0 | 4 | 1 | 0 | 0 | 1/0 | 5+11, 2+3, 3 hop flips |
| VSVY-005 B | 7 | 6 | 5 | 0 | 4 | 0 | 1 (2 inputs) | 0 | 1/0 | 7+14, 0, 1 |
| VSVY-006 A | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0/0 | 1, 1, 0 |
| VSVY-006 B | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0/0 | 1 (JUMP_LEFT), 0, 0 |
| VSVY-007 A | 4 | 3 | 6 | 0 | 0 | 3 | 1 (9 inputs) | 0 | 5/1 | 5+4, 1+1, 0 |
| VSVY-007 B | 3 | 2 | 8 | 0 | 1 | 1 | 0 | 0 | 6/4 | 9+8, 0+1, 0 |
| RNRH-008 A | 1 | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 1/0 | 4+4, 1, 1 |
| RNRH-009 A | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0/0 | 3+4, 1, 1 |
| RNRH-010 A | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 1/0 | 3+5, 0, 0 |
| GKTY-011 A | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 1/0 | 1+1, 0, 0 |
| GKTY-012 A | 1 | 0 | 2 | 0 | 0 | 2 | 0 | 0 | 3/1 | 0+4, 0 (1 input, grace-cancelled), 0 |
| GKTY-013 A | 1 | 0 | 13 | 14 | 0 | 0 | 0 | 0 | 6/6 | 0, 0, 0 |
| GKTY-014 A | 1 | 0 | 7 | 3 | 0 | 0 | 0 | 0 | 3/2 | 3+0, 1, 0 |

Table column "jump starts" is `JUMP_RIGHT + JUMP_LEFT starts`, then `RUN_JUMP_*` starts, then `_HOP_FLIP_*` starts. Replay JSON has the exact breakdown. Note: a held jump key is not repeated starts, but a grace-cancelled direction is dropped (`rewrites.grace` in the replay JSON, 1 to 3 in several duels), and a running jump that bumps counts as a jump (known limit).

Counts across all 10 duels, counted from logs, seat A (and VSVY seat B where stated):
- `TAKE`: 0 inputs in all 14 files, either seat. Disguise: 0 changes in any seat of the 10 duels (my replay of `observe(seat)["me"]["disguised"]`, never true).
- `RIG`: started in 2 of 10 duels: VSVY-007 seat A (1 start, 9 accepted inputs, my replay shows `traps_left` falling at tick 146), VSVY-005 seat B (1 start, 2 inputs, `traps_left` falls at tick 639). 0 rigs in the 7 duels with an automated rival, 0 in VSVY-006.
- `SWEEP` started by seat A: 2 of 10 duels (GKTY-013 14 starts, GKTY-014 3). `LUNGE` by seat A: 4 of 10 (GKTY-012 2, GKTY-013 13, GKTY-014 7, VSVY-007 6). `KICK` by seat A: 4 of 10 (VSVY-005 4, RNRH-008/009/010 1 each); seat B in VSVY-005 4 and VSVY-007 1. `THROW` by seat A: 4 of 10 (GKTY-011 1, GKTY-012 2, VSVY-005 1, VSVY-007 3).
- `SHEATHE` by seat A: 3 of 10 (VSVY-005 1, VSVY-007 3, RNRH-008 1). `DRAW` by seat A: 8 of 10 (not in VSVY-006, RNRH-009). Seat A draw with 0 sheathe: GKTY-011 to 014, RNRH-010 (5 duels). Weak evidence only that nobody sheathed; a zero-gap draw then sheathe reads as one hold.
- No-sword duels for seat A: VSVY-006 and RNRH-009 (zero DRAW inputs and `armed` never true).

| field | content |
|---|---|
| kind | ignored mechanic |
| what | In the 10 duels no seat started `TAKE`, no seat was ever disguised, and `RIG` was started by one seat in each of 2 duels (VSVY-007 A, VSVY-005 B); `SWEEP` only in 2 duels for seat A |
| where | whole duels; replay of `ticks` |
| how many (counted from logs) | `TAKE` 0 of 10 duels; disguise 0 of 10; `RIG` 2 of 10 duels (both two-keyboard rooms); `SWEEP` seat A 2 of 10 |
| evidence | `duel-VSVY-007-seed0.json` (A inputs `RIG`: 9, ticks in `ticks[...]`), `duel-VSVY-005-seed0.json` (B `RIG` 2); no `TAKE` string in any of the 14 files (`grep -c '"TAKE"' *.json` all 0) |
| confidence | high that the engine's started-move counts are right (replay hash-checked); medium that this is "not used", because a refused input is not recorded, so an attempt the engine refused cannot be seen here |

## 3. Per-seat input counts (counted from logs)

Accepted inputs (`outcome.inputs`, equal to my replay count in 14 of 14 files) and engine-started moves (my replay), per seat.

| duel | A accepted | B accepted | A moves started | B moves started | A frames with an input | A longest gap |
|---|---|---|---|---|---|---|
| VSVY-005 | 413 | 279 | 111 | 106 | 413 | 41 |
| VSVY-006 | 25 | 25 | 7 | 8 | 25 | 17 |
| VSVY-007 | 358 | 274 | 95 | 91 | 358 | 25 |
| RNRH-008 | 221 | 99 | 79 | 81 | 221 | 36 |
| RNRH-009 | 196 | 81 | 59 | 73 | 196 | 26 |
| RNRH-010 | 267 | 88 | 80 | 69 | 267 | 23 |
| GKTY-011 | 86 | 28 | 23 | 24 | 86 | 12 |
| GKTY-012 | 132 | 77 | 37 | 66 | 132 | 62 |
| GKTY-013 | 137 | 67 | 42 | 57 | 137 | 51 |
| GKTY-014 | 116 | 47 | 32 | 41 | 116 | 33 |

Seat B in the 7 rival duels is automated; its WAIT/STEP_* inputs are the rival's, not a person's. No frame has two accepted inputs for one seat. Accepted-but-replaced inputs (`outcome.replaced_inputs`) are large for seat A (16 to 241), e.g. GKTY-011 A 56 of 86: a held key's inputs queued behind a running move, which the engine replaces. Not counted as uses.

## 4. Not shown by logs

- Why any seat stopped moving, whether it was stuck, waiting on purpose, or trying an input the game refused. Refused inputs are not written to `ticks`; `invalid_inputs` is 0 in all 10 duels but an input refused for the current posture is a different count and is not recorded.
- When anyone left. No disconnect time, no pause, no reconnect and no post-duel (rematch or leave) event is in any trace. The traces show only that each of the 10 duels ended by the engine's own result (section 2.1). Saad's statement "they never quit because each duel reached the end" is consistent with the 10 traces' fields; whether anyone left after the final duel in a room, or between duels, is not in the traces.
- Wall-clock: no timestamps in a trace. Game seconds only (frames/12). Gaps between duels are visible only as file mtimes.
- Who the persons were, how many persons, and which seat was the same person across duels. Not asked, not inferred.
- Build or commit per duel: not in the traces; `0378fa32` comes from `server.log`, `verify.py` and `local-manifest.json`.
- Anything about what a seat saw or why it acted: the trace holds resolved inputs only (no `observe`, no `heart_lost` cause; my room and heart figures are replay derivations of the engine, not a seat's log).
- Rematch use: three room codes hold 3, 3 and 4 consecutive duels, so repeat duels in a room are recorded as separate files; whether a rematch was pressed, or a new room code was made, is not in a trace.

## 5. Reconciling "10 duels" and 14 files

The relayed finding says 10 duels. The folder holds 14 files: 10 duel traces with `outcome.status: terminal` and frames from 68 to 908 (VSVY 3, RNRH 3, GKTY 4), and 4 stubs with `frames: 0`, `ticks: []`, `forfeit` set (KLKJ-001, NMTZ-002, NHEL-003, PJNW-004; section 2.2). The count of 10 is correct for duels that played; the line "no recorded forfeit" is correct for those 10 but not for the folder, where 4 files record one. Both facts are counted from the files.

## 6. Scope, commands, limits

Commands run (outputs checked in session):
```
shasum -a 256 -c SHA256SUMS            # 18/18 OK
python3 -I <scratchpad>/fpt_analyze.py <log-dir> <scratchpad>/fptout/a.json   # run twice, cmp: identical
python3 -I <inline gap script>          # frames carrying an input per seat; gaps >= 36
```
The replay script and its JSON are in the session scratchpad, not in the repository. I did not run `tools/telemetry/summarize.py`, any test suite, or any paid call. I did not read `LOG.md` section 6 (and did not need `LOG.md` or `TELEMETRY.md`: no player codes, no names, no participant text used or linked). I did not edit the input folder.

Every number is counted from logs (the traces) or is a replay derivation, as stated. Sample sizes: 14 files, 10 duels with frames, 4 empty forfeit stubs, 7 rival duels (10 minus 3 VSVY), 3 two-keyboard duels.
