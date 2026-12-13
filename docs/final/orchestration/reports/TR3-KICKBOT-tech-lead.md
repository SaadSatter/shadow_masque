---
handoff_id: HO-TR3-KICKBOT-tech-lead
task_id: TR3-KICKBOT
date: 2026-12-09 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR3-KICKBOT.md@03fd736
source_branch: task/TR3-KICKBOT
source_commit: 226f4d82777eb618d393b00ff38d8be8851a691e
reviewed_commit: n/a
verdict: n/a
scope: scripted kicking opponent baseline-kick-v1 (agents/kick_bot.py), registered by name only
next_action: QA reviews the bot, then Gate 2 (Evaluation Specialist) on its knowledge boundary
student_decision_required: no
---

# TR3-KICKBOT: tech-lead report

Status: done

## Work completed
Added `baseline-kick-v1` (`agents/kick_bot.py`), a new, separately named and versioned scripted bot for
the TR-3 training pool (#291). It is `baseline-weapon-spk4` (unchanged) plus two executor behaviours: it
flips (JUMP_x or RUN_JUMP_x) at a rival 2 to 4 cells ahead, and presses KICK in the air when its own model of
R-V10 (#290-RC4) says the kick would hit the rival's cell. Throw is spk4's (when armed and a throw cannot be
blocked, and no kick is on). Registered in `agents/modes.py` `EXTRA_RIVALS` only: not in `MODES`, `MODE_IDS` or
the manifest. Tests were committed first (52f59c8, 14 failed and 1 passed, the passing one being the
legacy-untouched check), then the bot. TR-2, `agents/rl`, `agents/macros.py` and every legacy bot are untouched.

## Paths
- new `agents/kick_bot.py`
- `agents/modes.py` (one `Mode` row and one factory branch)
- new `tests/test_tr3_kickbot.py`
- this report

## Acceptance criteria → evidence
| # | Criterion (from the brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | New, separately named and versioned scripted bot in agents/ | yes | `agents/kick_bot.py`, `NAME = "baseline-kick-v1"`, `VERSION = "v1"` |
| 2 | Flips and dive-kicks at early/mid/late presses when a rival is in reach under R-V10 (#290-RC4) | yes, with a limit | `plan_flips` offers early, mid and late (`test_the_planner_offers_early_mid_and_late_presses`); the model of where a kick hits equals the engine for every legal press frame (`test_the_hit_model_agrees_with_the_engine`, 2 flips x 24 cases). In real duels only early and late presses occurred (see Known limitations) |
| 3 | Otherwise plays like the existing baseline; may throw when holding a sword | yes | subclass of the spk4 policy and executor; spk4's `_can_throw` path is reached when no flip is on |
| 4 | Own seat observation and legal list only, no engine access | yes | `test_the_bot_imports_no_engine_module` (AST check: no `pop.versus`, `pop.engine`, runner, render, web, pygame). Imports only `agents.*` and `pop.seats.WAIT` |
| 5 | Selectable by name (EXTRA_RIVALS), not a menu mode | yes | `test_selectable_by_name_and_not_a_menu_mode`; `MODE_IDS == ("ai","baseline","human")` still holds |
| 6 | Legacy bots and TR-2 untouched | yes | `test_legacy_bots_and_tr2_do_not_import_the_new_file`; `git diff --name-only` below |
| 7 | Failing tests first | yes | commit 52f59c8 (tests only) precedes the implementation |
| 8 | Actually kicks (counts) against TR-2 and spk4 across seeds, no crashes or fallbacks | yes | 32 duels each (8 ground start pairs x 2 seats x 2 ways round, 1800-frame cap, seed 10000; a greedy duel is seed-independent, so starts are the variation): vs TR-2 `ai`: 24 kicks started, 22 knocked a body down, 0 fallbacks, 0 aborted. vs spk4: 20 started, 20 landed, 0 fallbacks, 0 aborted. "Landed" counts a kicked rival or a kicked guard (the baseline's suspects include guards that show a tell) |
| 9 | Determinism | yes | `test_same_seed_same_trace` (traces, outcome, final snapshot hash) and `test_two_instances_do_not_share_state` |
| 10 | Full suite | 1 caused by this task, 3 not | see Findings F1 and F2 |

## Tests run
```
uv run pytest tests/test_tr3_kickbot.py -q
18 passed (before the full run; the file is unchanged since)
uv run --all-extras pytest -q
4 failed, 4389 passed, 71 skipped, 49 xfailed, 10 warnings in 953.54s (0:15:53)
```
`uv run pytest -q` without extras stops at collection on 47 files that import numpy (the `train` extra), on
the base commit too. The full run therefore used `--all-extras`.

## Findings
- F1 [major, needs the orchestrator, existing-test edit not permitted by the brief]
  `tests/test_pt_dk_qa.py::test_dk3_no_controller_macro_or_baseline_can_emit_kick` fails because
  `agents/kick_bot.py` contains the string `KICK` (the test greps every `agents/**/*.py` for it and also
  asserts `"KICK" not in MACROS`). That test pins "no controller can emit KICK"; #291 approves exactly a kicking
  opponent, so the pin is stale for this bot (and will be for TR3-ACT's `agents/rl` change too). I did not edit
  the test (existing tests need Saad's approval quoted in the brief) and did not hide the literal to get past it.
  Reproduce: `uv run --all-extras pytest -q tests/test_pt_dk_qa.py::test_dk3_no_controller_macro_or_baseline_can_emit_kick`.
  Suggested edit for whoever has the approval: allow `agents/kick_bot.py` (and the TR-3 files) in the scan, keep
  `"KICK" not in MACROS` for the TR-2 eight.
- F2 [not caused by this task, unverified on the base] 3 other failures:
  `tests/test_eval_suite.py::test_a_real_heldout_run_is_claimed_once_per_frozen_policy`,
  `tests/test_qa_T08_probes.py::test_the_ledger_is_not_bypassed_by_seed_key_scenario_subset_trials_or_seed_base`,
  `tests/test_qa_T08_probes.py::test_the_ledger_line_is_written_before_the_first_trial`. Each calls the
  evaluation CLI with `--split heldout` and gets exit code 2 (not 0). They touch none of my files; I did not run
  them on the base commit, so I cannot say they predate this branch. They look like the "3 unrelated failures" of
  #290-RC4.

Reproduced observations about the bot, for QA and Gate 2:
- Most flips started do not end in a press (vs TR-2: 94 flips initiated, 24 kicks started): the rival moves or
  the flip is interrupted, and `flips` counts initiations. The bot never presses a KICK the model says
  misses, except on the last chance within one cell.
- Early and late presses occur in real duels; mid never did in the 64 duels. Mid needs a flip queued with 4 or 5
  frames left in the current move, which the planner supports and tests (`plan_flips`), but which real approaches
  did not produce.
- When the rival stands on a flip's landing cell the room model counts it as a wall, so the bot checks that
  floor directly (`_lands_safely`); a running flip whose landing is occupied behaves differently in the engine
  (the model test therefore covers bodies up to the dist <= 4 the bot uses).

## Known limitations
- The cadence (6 frames) fixes which flip frames the bot can press at: a standing flip has one chance (late, or
  mid when queued during a move), a running flip an early and a late one. "Early/mid/late" is therefore planned
  by choosing the flip, not by freely timing the press.
- The bot's R-V10 model (`hit_offset`, `progress`) restates the published rule and the engine's ease
  (airborne 20% to 85%, run-up lead) in the bot. If R-V10 changes again, `test_the_hit_model_agrees_with_the_engine`
  fails first.
- Walls or gates between take-off and landing are not modelled beyond a row check for `#` and the room model's
  landing prediction.
- Disguised play: it does not flip while disguised (R-V21, a kick breaks a disguise). Not otherwise tuned.
- No claim about strength: this report does not measure win rate. It is a training-pool opponent, never H7.

## Unresolved findings
none

## Requested next action
QA (then Gate 2, the bot is an opponent for AI training): review `agents/kick_bot.py` and
`tests/test_tr3_kickbot.py` at the commit below.

Commit to review: 226f4d82777eb618d393b00ff38d8be8851a691e on task/TR3-KICKBOT
What changed: a new selectable scripted opponent, `baseline-kick-v1`, that flips and dive-kicks at a rival in
reach and otherwise plays as `baseline-weapon-spk4`. One registry row in `agents/modes.py`.
How to check it: `uv run pytest tests/test_tr3_kickbot.py -q`; a duel by name:
`agents.modes.make_controller("baseline-kick-v1")` in a seat of `VersusRunner` against `make_controller("ai")`
(TR-2) or `"baseline-weapon-spk4"`; counts in `tests/test_tr3_kickbot.py` `matrix`.
What I am unsure about: whether a bot that rarely lands (flips mostly do not end in a kick) is a strong enough
training opponent; that is a pool-design question for Saad and the ML Agent, not tuned here. Whether mid presses
need to occur in duels, or planner coverage is enough for #291.
Touches the knowledge boundary or AI seat: yes   (Gate 2 applies: a new scripted opponent in the training pool;
it reads only its own observation and legal list)

## Student decision required
none
