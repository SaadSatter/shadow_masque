# P02 launch record (agent-prepared; decision #324)

Prepared 2026-12-13 by the Tech Lead worker (G4-DRAFTS-r3) from the local launch records of the P02 playtest build. It is a record of files and hashes, not an interpretation and not a student statement. Saad's own P02 observations and interpretation are in `docs/final/orchestration/PLAYTEST-P02-2026-12-11.md` (signed, #324). No player identity, no raw images and no raw telemetry content are included here.

## Verified from launch records

Source location (local, outside this repository): worktree `../sm-play-rc4-tr3` and the two log files beside it.

| Item | Value | How verified |
| --- | --- | --- |
| Build commit | `e7a3145a1ced376304ccfddbfc2f6643ce5a8ce5` ("P02-TR3-BUILD: tech-lead report", 2026-12-10 13:05:38 -0500) | `git rev-parse HEAD` in the worktree (detached HEAD); clean apart from git-ignored files |
| Rival weights | `rival_weights/tr3-run-1.json`, SHA-256 `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab` | `shasum -a 256`; equals `TR3_SHA256` in `sm_playtest.py` at that commit and the TR3-EVAL weights hash |
| Rival selection | `SM_RIVAL=tr3` via `sm_playtest.py` (no `rival.json` in the worktree) | source at `e7a3145`; `ls rival.json` fails in the worktree |
| Server banner | `Playtest telemetry ON ...`, `Shadow Masque online, build d4d9b110`, listening on port 8791 | `../sm-play-rc4-tr3.server.log` (first lines); the build id `d4d9b110` also appears in every telemetry header |
| Engine seed | 0 | header line of each telemetry file below |
| Duel length | 3,600 frames, 12 ticks per second | same headers |
| Rival mode | `"rival": "ai"` | same headers |
| Telemetry client versions | Pyodide 0.27.7, Phaser 3.88.2, Playwright 1.49.1 | same headers |

Source files read (SHA-256 as of 2026-12-13):

| File | SHA-256 | What it holds |
| --- | --- | --- |
| `traces/playtest/2026-12-11-TLTB-001-A.jsonl` | `6bc5bed9334a7ea7c90c0f1bde70bf0a9255341c3359d7be56eeb24b20c3f4ab` | duel 1, seat A: 371 lines; ends `duel_end` result "lost", reason "won:B", 813 frames |
| `traces/playtest/2026-12-11-TLTB-001-host.json` | `695278d8f8d12b9afb14319645112e222d354a43c222a41ae8958e4ae8acedb2` | duel 1 summary |
| `traces/playtest/2026-12-11-TLTB-002-A.jsonl` | `d91f2f513b2f2254ac0c60650b42acdfe7b3b071d99a8a6b781e76fed8ccd5e3` | duel 2, seat A: 162 lines; ends with a disconnect, 257 frames, engine reason "won:B" |
| `traces/playtest/2026-12-11-TLTB-002-host.json` | `b0d86e08dc8ed22d913be729aa99ef1207eb1df2016afad56803c1f758a87127` | duel 2 summary |
| `../sm-play-rc4-tr3.server.log` | `248c1ebcebc347b7c40d2190fae9998cdcc5e510ee9993f7d0eb0b3806b34270` | server stdout/stderr from 2026-12-10 (banner plus a websocket handshake traceback from a HEAD request) |
| `../sm-play-rc4-tr3.tunnel.log` | not hashed: it is still being appended to (modified 2026-12-13 02:48 local) and is not a stable record | quick-tunnel log from 2026-12-10T20:10:07Z; may contain remote addresses and is not copied or quoted here |

The telemetry files have local modification times 2026-12-11 00:17 and 00:25, and the host summaries name room `TLTB`, duel numbers 1 and 2, `"ended_by": "outcome"`.

How to reproduce the build (the command is the one decision #301 recorded for this build; the server log confirms port 8791 and telemetry on, but no file records the full command line as typed):

```sh
git worktree add ../sm-p02-repro e7a3145a1ced376304ccfddbfc2f6643ce5a8ce5
cd ../sm-p02-repro
shasum -a 256 rival_weights/tr3-run-1.json     # expect 7723bcee...7ab
SM_RIVAL=tr3 uv run --frozen --extra online python -m server --host 127.0.0.1 --port 8791 --rival ai --playtest --neutral
```

## Not recorded

- Whether the two telemetry duels belong to P02. The duels are both losses for seat A and contain no win, whereas Saad's record says P02 eventually defeated TR-3; no record ties either duel to P02, so they are not attributed to P02. They may be a smoke test or part of a session whose winning duel was not logged.
- The full command line as typed, and who launched it.
- Session start and end times for P02, number of rounds P02 played, and outcomes by round.
- Which telemetry file, if any, is P02's winning duel. Not recorded.
- Consent option read (a or b), who read it, and when.
- Questionnaire R1 to R5 and the E-part; observer notes on encounter frequency, time to first encounter, pursuit, non-engagement and stalling (his record has only the avoidance finding).
- Player start cells and any time limit other than the 3,600-frame duel limit.
- Whether the P02 session ran over the tunnel or on the local network (the tunnel log shows activity on 2026-12-11 but is not an attribution).
