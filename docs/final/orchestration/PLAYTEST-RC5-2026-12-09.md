# RC5 personal playtest (Saad), 2026-12-09

Checks RC4 issues 1/1a (killing throw, heart timing) and 2 (dive kick) under #289 and #290-RC4.
Playtest only: no gameplay code changed, no training, no H7.

## Build
- Worktree `../sm-play-rc5`, detached HEAD `d312a56597a16cc47e847f241de5a4313e8b926c`
  (gate/RC4-INT-qa: int/RC4-on-scroll + harness rename, on experiment/scroll 1d2583d incl. PR #80).
  Server build id `220174c9`.
- TR-2 `agents/rl/weights/ppo-scroll-run-3.json` SHA-256 `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab` (verified).
- Scripted rival `baseline-weapon-spk4` (unchanged).
- Dive-kick art: OLD 6-frame strip in the `DIVE_KICK_STRIP` slot (frames 1–4); new PixelLab art pending.
- Gates: RC4-DK and RC4-THROW Gate 1 + Gate 2 + Gate 3; integration Gate 1 gate/RC4-INT-qa d312a56 ACCEPT (4370/71/49/0).

## Servers (127.0.0.1, telemetry on, logs in `../sm-play-rc5/traces/rc5/`; RC4 on 8471–8473 left running)
| Mode | URL | Command (from `../sm-play-rc5`) |
| --- | --- | --- |
| Human vs Human | http://127.0.0.1:8481/ | `uv run --extra online python -m server --host 127.0.0.1 --port 8481 --rival none --playtest --telemetry-dir traces/rc5/none --trace-dir traces/rc5/online-none` |
| Human vs TR-2 | http://127.0.0.1:8482/ | same with `--port 8482 --rival ai` |
| Human vs spk4 | http://127.0.0.1:8483/ | same with `--port 8483 --rival baseline-weapon-spk4` |

Human vs Human: create and join the room on the same port (8481).

## Issues reported by Saad (for triage; not acted on)
| # | Mode | What Saad reported (his words) | Triage |
| --- | --- | --- | --- |

## Result (Saad, 2026-12-10, decision #295)

"I have completed RC5 human playtesting and am satisfied with the gameplay. Mark the human playtest gate as passed and record my approval."
Human playtest gate: **PASSED** for RC5 (d312a56). No issues reported. Played with the old dive-kick strip (new PixelLab art not generated).

Re-opened at Saad's request 2026-12-10 (same build d312a56). Saad: "It's approved". #295 stands.
