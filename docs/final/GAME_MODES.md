# Game modes (task T22)

Decisions: #91 and #92 (T22-fix1), #87 (all three front ends offer the same three modes), #88 (honest names),
#89 (against an AI the human plays seat A with WASD or the arrows), #90 (built from
`orch/reviewed` 74975e1, merged after T20), #3 (the PPO policy is the in-game AI), #43
(the AI rival does not rig traps), #45 (0.04 s online answer budget), #49 (online
fallbacks are logged, never shown), #41 and #46 (rematch), #55 (control sets).

There are three modes, listed once in `agents/modes.py`. Every front end reads that list.

**Update 2026-12-12 (G4-DOCS, #300, #302, #306).** The current AI Model (trained) mode is **TR-3** (`rival_weights/tr3-run-1.json`, SHA-256 `7723bcee...7ab`, greedy, `RIG_TRAP` masked, vocabulary with `THROW` and `KICK`) and is the default since #306 (`sm_playtest.py:31`; `SM_RIVAL=tr2` selects TR-2); the menu, HUD and end screen name neither policy ("AI Model (trained)", or just "Rival" with `--neutral`). TR-2 stays as the immutable, selectable alternative policy (TR-2); WAIT, not TR-2, is the deterministic failed-decision fallback. **TR-3 did not pass its frozen evaluation** (C1 and C5 failed; 7 of the 9 numbered criteria C1 to C9 met) and is shipped by Saad's documented exception (#300); it is never described as passed. The two sentences above that say a wrong or missing weights file "never switches to the baseline quietly" still hold for TR-3. The single fallback taxonomy for the whole project:

**Fallback taxonomy (G4-DOCS, 2026-12-12; one table, the same text in the GDD, Configuration, RL policy, game modes and README).** The word "fallback" names seven different things. Rows 1, 2 and 5 are choices someone makes; row 3 is the only runtime fallback; row 4 is a refusal, not a fallback.

| # | What it is | When and what happens | Label, limit and locator | G4 role |
|---|---|---|---|---|
| 1 | **Trained rival** (mode `ai`, "AI Model (trained)") | The rival a player gets. TR-3 (`rival_weights/tr3-run-1.json`, SHA-256 `7723bcee...7ab`, greedy) is the default (decision #306): `sm_playtest.py:31` `DEFAULT = "tr3"`, installed by `play.py:611-612`, `server/__main__.py:164-166` and `web/__init__.py:8`, and bundled by `tools/web/build.py:141,191`. TR-3 failed its frozen evaluation (REJECT: C1 146 wins against 148, C5 186 time-up draws against a cap of 71) and ships by Saad's documented exception (#300, #302), not as a pass | Loaded by SHA-256 only: `agents/modes.py` `make_controller`, `agents/rl/tr3.py:186` `load_net_tr3`, `sm_playtest.py:52-68` `_tr3_rival` | The graded rival. Not a fallback |
| 2 | **Scripted baseline** as a chosen rival mode (mode `baseline`, "Baseline (scripted)") | A player or operator picks it; it is never substituted by itself. Decision #217 names it the rollback rival | `agents/versus_baseline.py` `make_baseline`, `kind: scripted`, listed in `agents/modes.py` | Selectable mode and manual rollback. Not the demonstration |
| 3 | **Model-unavailable, inference-error or too-slow fallback** | The seat's controller raises, answers illegally or answers late. Evaluation runner: that decision is replaced by `WAIT` with `"source": "fallback"` after 5.0 s, counted per seat; a seat over `max_fallbacks` ends the run as "aborted", never dropped. Game seat (pygame, page): no input for that decision, logged `{"source": "fallback", "reason": ...}`. Online: a 0.04 s answer budget, a late answer is no input, counted in `slow`, kept in the server trace and never sent to a client. Inside the policy an exception returns `WAIT` and counts one `policy_error` | `pop/versus_runner.py:48` `FALLBACK_ACTION = "WAIT"`, `:50` `DEFAULT_TIMEOUT_S = 5.0`, `:70` `max_fallbacks`; `server/rival.py:18` `DEFAULT_BUDGET_S = 0.04`; `agents/modes.py:207-242` `_answer` and `fallback_log`; `agents/rl/policy.py:148-152` and `agents/rl/tr3.py:229-233` | **The G4 "deterministic fallback" demonstration** (command below) |
| 4 | **Weights unavailable or wrong** | A missing file or a wrong SHA-256 raises `WeightsError`: the game, the server (exit 2) and the web build refuse to start. There is no quiet switch to the baseline or to TR-2 | `agents/rl/policy.py:91` `load_net`; `server/__main__.py:119-124`; `tools/web/build.py` | Fail-closed, by design. Not a fallback |
| 5 | **The immutable, selectable alternative policy (TR-2)** (decision #300) | TR-2 (`agents/rl/weights/ppo-scroll-run-3.json`, SHA-256 `254690a8...6ebab`, 8 macros plus the masked `RIG_TRAP`) stays byte-identical and selectable. An operator chooses it (`SM_RIVAL=tr2`, read by `sm_playtest.py:40-49` `active_rival`) or rebuilds the page with `python tools/web/build.py --rival tr2` (`tools/web/build.py:191`); it is not switched on inside a running duel | `agents/rl/policy.py:41-42` `RIVAL_WEIGHTS`, `RIVAL_SHA256`; pinned by `tests/test_int_i_pin.py` | Rollback if TR-3 must be withdrawn. Not the demonstration |
| 6 | **Legacy midterm LLM runner** (`play.py --watch model-history --live`, `evaluate.py --live`) | A timed-out, failed or unparseable model call is replaced by `WAIT` with `"source": "fallback"`. The midterm text said "scripted-baseline action" and "5 s"; the code says `WAIT` and 20 s | `pop/runner.py:37` `DEFAULT_CALL_TIMEOUT_S = 20.0`, `:38` `FALLBACK_ACTION = "WAIT"`; provider client 15.0 s and 0 retries (`agents/providers.py:97,106`) | Not the final rival. No live-model trial exists in G4 |
| 7 | **Release-level rollback** (not game code) | The previous official snapshot (official `main` 939a445, the G2/G3 build) if the G4 push must be withdrawn (#217) | `docs/final/RELEASE_ALIGNMENT.md` | A repository state, not a runtime behaviour |

**Which row satisfies the G4 "deterministic fallback" demonstration:** row 3, the labelled `WAIT` fallback. Forced failure, no network, no key, no paid call, and no tight timing bound (an injected clock for the runner; wide margins elsewhere):

```sh
uv run --frozen --extra online --extra train --extra play pytest -q \
  tests/test_versus_runner.py::test_slow_decision_on_injected_clock_is_a_labelled_timeout_fallback \
  tests/test_t22_server.py::test_the_default_budget_is_forty_milliseconds_and_a_slow_ai_seat_is_a_logged_fallback \
  tests/test_t22_modes.py::test_a_policy_error_is_a_labelled_fallback_too \
  "tests/test_qa_T22_probes.py::test_server_ai_seat_gets_only_seat_b_and_a_slow_policy_is_a_logged_fallback_never_sent" \
  tests/test_tr3_default.py::test_pygame_ai_seat_recovers_from_a_tr3_inference_error \
  tests/test_qa_FB_COUNT_c1.py::test_f1_seat_rival_unique_failed_decisions_is_one \
  tests/test_qa_FB_COUNT_c1.py::test_f1_server_trace_failed_decisions_is_one_and_log_keeps_both
```

The first test forces a 6 s decision against the 5.0 s limit and checks every answer is `WAIT`, `"source": "fallback"`, reason `timeout`. The second forces an online seat that sleeps 0.5 s against a 0.01 s budget and checks the fallbacks are logged and never sent to the client. The third forces a policy error in the game seat. The fourth (`tests/test_qa_T22_probes.py`, the "slow policy" probe) blocks the policy and checks that the tick never waits for it. On this base that probe has no wall-clock bound (T28-fix4 item 3, comment at the test); the timing failure the G4-AUDIT-2 report saw (`worst advance() 0.153 s vs 0.15 s`) was on `main` e6e22d9, which has the older version. The game-seat policy-error test builds the default rival, so it exercises TR-3 (`sm_playtest.py:31`). `tests/test_tr3_default.py` adds forced-failure tests for the TR-3 rival at the pygame seat, the online server seat and the versus runner. One failed decision is one counted fallback in every front end: `trace["fallbacks"]` lists diagnostic entries (about 2 per failed TR-3 decision: `controller_failed_no_input` and `policy_error`), and `trace["failed_decisions"]` is the count of failed decisions (`web/fallback_count.py`, `server/match.py`, `play.py:414-415`). The TR-3 policy error path itself is `agents/rl/tr3.py:229-233`.

**Superseded 2026-12-12 (marker added 2026-12-13): the default is TR-3 (#306); TR-2 is the selectable alternative policy; the fallback is `WAIT`. The 2026-12-05 block below is kept as history.** **Update 2026-12-05 (DOCS-TR2, #213 to #217, #225).** The current AI Model (trained) mode is TR-2
(scroll-run-3, last weights, single seed), not ppo-run-1. ppo-run-1 is history below: it was the AI Model
of the one-room builds (T22, T09) and is encoder-invalid on the scrolling line. The scripted baseline
("Baseline (scripted)") remains a selectable rollback mode (#217; steps in `orchestration/proposals/INT-I-rollback.md`), never substituted automatically; the failed-decision fallback is the labelled `WAIT`:
a wrong or missing TR-2 weights file stops the AI mode with an error and never switches to the baseline
quietly. No H7 result exists for TR-2 and no human has played it, so nothing below is a strength claim.

| Mode id | Name on the menu, HUD and end screen | Other seat |
| --- | --- | --- |
| `ai` | AI Model (trained) | **TR-3** (see the 2026-12-12 update; default since #306, `sm_playtest.py:31`); with `SM_RIVAL=tr2`: the TR-2 PPO policy (`agents/rl/weights/ppo-scroll-run-3.json`, scroll-run-3, SHA-256 `254690a8...6ebab` checked at load, greedy, `RIG_TRAP` masked; INT-I, #213 to #216) |
| `baseline` | Baseline (scripted) | `agents/versus_baseline.make_baseline()` |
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

*2026-12-12 (#304):* the online default is a public Cloudflare Tunnel (`cloudflared` required, a new `trycloudflare.com` URL on every start; `server/__main__.py:96-110,159-161`); add `--lan` to keep LAN play (`:139-141`). The server's `--rival` chooses the mode of the code-less room (`ai`, `baseline`, ...), not TR-2 or TR-3: `--rival ai` serves whichever trained rival the process installed (TR-3 by default, TR-2 with `SM_RIVAL=tr2`, chosen once at start, see `ONLINE_PLAY.md`, "Which trained rival the rooms use").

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
