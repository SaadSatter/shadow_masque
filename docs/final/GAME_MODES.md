# Game modes (task T22)

Decisions: #91 and #92 (T22-fix1), #87 (all three front ends offer the same three modes), #88 (honest names),
#89 (against an AI the human plays seat A with WASD or the arrows), #90 (built from
`orch/reviewed` 74975e1, merged after T20), #3 (the PPO policy is the in-game AI), #43
(the AI rival does not rig traps), #45 (0.04 s online answer budget), #49 (online
fallbacks are logged, never shown), #41 and #46 (rematch), #55 (control sets).

There are three modes, listed once in `agents/modes.py`. Every front end reads that list.

**Update 2026-12-17 (G5-REL; the current state, delivered at development `851241a`; it supersedes the older
blocks and the table below wherever they differ, which stay as history).**

- **Tutorial.** A Tutorial button opens a solo guided practice room (TUT-1, with Skip and Back from TUT-1-c1). It has no rival
  and no duel result. Online: room mode `tutorial` (`server/tutorial.py`, `server/tutorial_room.py`); hosted page:
  `?play=tutorial`.
- **AI picker.** The AI button opens three choices: **Aggressive** (TR-4 Pressure, `ai-aggressive`), **Average**
  (TR-4 Tactics, `ai-average`) and **Easy** (TR-3, `ai-easy`) (`server/ai_trio.py`). The plain `ai` mode, the desktop
  `--mode ai` and the default AI rival are **TR-3** (decision #306), not TR-2; TR-2 is selectable with `SM_RIVAL=tr2`.
  The TR-4 styles are additional opponent styles, not claimed stronger than TR-3, and were not evaluated on the held-out set
  ([`RELEASE_NOTES_G5.md`](RELEASE_NOTES_G5.md) section 4).
- **Baseline picker.** The Baseline button opens **Default**, **Hunter**, **Skirmisher** and **Disarmer**
  (`server/baseline_trio.py`; ids `baseline-hunter`, `baseline-skirmisher`, `baseline-disarmer`). The lobby and HUD
  still say "Baseline (scripted)".
- **Default baseline.** The 2026-12-14 branch block below was merged (PR #105) but not as written: the playable
  Default is the guard-wary spike-aware controller from SPK-DEATH (`web/spike_backed.py`), named `default`. It is no longer
  `baseline-4-spk1`, which now names only the TR-3 and evaluation opponent.
- **Hosted page.** Since WEB-PARITY (PR #107) the browser-only page has the same lobby, Controls, both pickers,
  Human vs Human and the Tutorial, run in the browser with Pyodide; picks are addresses such as
  `?play=ai&choice=ai-aggressive`. The TR-4 weights load only after a pick.
- Replay and install instructions: [`G5_REPLAY_AND_INSTALL.md`](G5_REPLAY_AND_INSTALL.md).

**Playable Baseline update, 2026-12-14 (`fix/default-spike-safe-baseline`, unmerged at the time; superseded 2026-12-17, see above).**
The desktop, online server and hosted page now select existing
`baseline-4-spk1` for `baseline`. Its planner treats known spike cells as lethal
even after careful steps or climbs, routing around them or refusing an unsafe
route. Selection is in `web/bridge.py`, shared by desktop mode construction and
server matches; the hosted archive includes `agents/spike_aware.py`.
The menu/HUD name remains `Baseline (scripted)`.
The historical `agents.modes.make_controller("baseline")` evaluation factory,
TR2/TR3 controllers and training recipes remain unchanged.
This is not spike immunity: knockback/forced movement can still kill the rival.
The five-hour learner is running in a separate worktree and was not changed.
Evidence: [session 32](../agent-sessions/32-spike-safe-default.md),
[scoped audit](../audits/AUDIT-2026-12-14-spike-safe-default.md).
Local preview for this branch: `http://127.0.0.1:8795/`; older servers are not
automatically updated.

**Update 2026-12-05 (DOCS-TR2, #213 to #217, #225).** The current AI Model (trained) mode is TR-2
(scroll-run-3, last weights, single seed), not ppo-run-1. ppo-run-1 is history below: it was the AI Model
of the one-room builds (T22, T09) and is encoder-invalid on the scrolling line. The scripted baseline
("Baseline (scripted)") remains the fallback rival (#217; steps in `orchestration/proposals/INT-I-rollback.md`):
a wrong or missing TR-2 weights file stops the AI mode with an error and never switches to the baseline
quietly. No H7 result exists for TR-2 and no human has played it, so nothing below is a strength claim.

| Mode id | Name on the menu, HUD and end screen | Other seat |
| --- | --- | --- |
| `ai` | AI Model (trained) | the TR-2 PPO policy (`agents/rl/weights/ppo-scroll-run-3.json`, scroll-run-3, SHA-256 `254690a8...6ebab` checked at load, greedy, `RIG_TRAP` masked; INT-I, #213 to #216) |
| `baseline` | Baseline (scripted) | `baseline-4-spk1`, via `agents/spike_aware.make_spike_aware_baseline()` at runtime |
| `human` | Human vs Human | a second person |

`--neutral` (server) and `&label=neutral` (page) still show only "Rival", for blind tests.

## pygame (`play.py`)

```sh
uv run --extra play python play.py                        # the start menu: Up/Down, Enter, Esc
uv run --extra play python play.py --menu                 # the same, explicitly
uv run --extra play python play.py --classic              # the old single-prince level (S3)
uv run --extra play python play.py S2                     # a named situation, as before
uv run --extra play python play.py --mode ai              # straight into AI Model (trained)
uv run --extra play python play.py --mode baseline
uv run --extra play python play.py --mode human           # one keyboard: A = WASD, B = arrows
uv run --extra play python play.py ARENA --versus         # the same as --mode human
```

A bare `play.py` opens the menu (#92). Naming a situation, or `--classic`, `--versus`,
`--watch`, `--replay` (or scripted `--keys`/`--screenshot` without menu keys), keeps the
single-player behaviour. The mode flags play the arena (`ARENA`); they cannot be combined with `--watch` or
`--replay`. Against an AI (`ai`, `baseline`) you are seat A on **either** WASD/F/G/T/E/left
Shift **or** the arrows, `.`, `/`, `'`, `;`, right Shift, and see only your own panel. R restarts
(one press). In `human` the keyboard is split as before and both panels show.
A wrong or missing weights file stops `--mode ai` with an error (exit 2).

## Hosted page (`web/index.html`)

Open the page: it opens on a chooser with buttons for the three modes (`?play=ai`,
`?play=baseline`, `?play=human`) and starts nothing until one is picked (#92). An address that
already names a game (`play=`, `mode=` or `rival=`) skips the chooser. `human` is the local two-player page (one
keyboard, both panels); the link to online play is for two people on separate machines.
Details: `docs/final/WEB_BUILD.md`.

## Online server

```sh
uv run --extra online python -m server               # rooms; the creator picks the mode
uv run --extra online python -m server --rival ai    # the default (code-less) room is vs AI
```

On the page, click a mode (T25, #95). AI Model and Baseline start a private match at once with
the rival on seat B (no Create, Join or room code on the page); Human vs Human shows **Create
room** / **Join room** and waits for the second player's code join. The loading screen is
centred (#96) and the server logs unused browser connections as one quiet line (#97). The key
hints say that S (Down for the arrow set) kneels for the sword or the uniform, and to sheathe
first if the sword is drawn (#98). Details:
`docs/final/ONLINE_PLAY.md`.

## What the AI seat is, and what it is not

- **Timing.** The pygame and hosted-page AI seats are called synchronously, once per tick,
  with no time budget (measured per decision on the Mac: median 0.04 ms, p99 1.2 ms; not
  measured in Pyodide). Only the online server has the 0.04 s limit (#45), with a labelled
  `"source": "fallback"` when an answer is late (#49).
- **WAIT.** A decision tick that answers WAIT submits `"WAIT"`, as the evaluation runner does,
  and the ticks between decisions submit nothing. The game and the runner then play the
  playable rival identically (T22-fix1, EVAL-T22-1). A failed or illegal answer is no input and a
  labelled fallback.
- **The name is a label, not a claim.** "AI Model (trained)" says what the rival is. The
  policy was trained against scripted rivals, and nothing here shows how it fares against
  people. History: the T09 comparison of ppo-run-1 was not supported; TR-2 has no held-out (H7)
  result. No win rate or strength figure appears in
  the menu, the HUD or the end screen (EVAL-T22-5).
- **Fallbacks.** The hosted page writes the AI seat's labelled fallbacks to the browser
  console only; pygame prints one line at exit; the server keeps them in its trace and log.
  They never reach the other seat's screen.
- **Weights.** Loaded and hash-checked once per process and shared (the network is
  immutable); each game gets its own controller state.
