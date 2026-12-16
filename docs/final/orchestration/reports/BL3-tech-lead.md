---
handoff_id: HO-BL3-tech-lead
task_id: BL3
date: 2026-12-15
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/BL3.md@ddb6320
source_branch: task/TUT-1
source_commit: 12f5c2b
reviewed_commit: n/a
verdict: n/a
scope: three selectable scripted baselines (Hunter, Skirmisher, Disarmer) behind the Baseline button
next_action: QA, then Evaluation Specialist (baselines are Gate 2 scope)
student_decision_required: no
---

# BL3: tech-lead report

Status: done

## Work completed
Built Hunter, Skirmisher and Disarmer on the newest scripted stack (spk4: spike-aware planner, protected-body, hold-back, lunge-a-risen-guard). The web lobby now opens a three-way choice when Baseline is clicked. The client sends only an id from a fixed list, and the server builds the controller for seat B. Also made all three survive the opening against the guard (orchestrator note, SPK-DEATH).

## Paths
- `server/baseline_trio.py` (new): the three controllers, `CHOICES`, `LABELS`, `make_controller`, `make_seat_rival`.
- `server/modes.py`, `server/match.py`: the id is an accepted room mode and rival; any other id gives `bad_mode`.
- `web/keys.js`, `web/online.js`, `web/online.html`: the choice panel and the matching id list.
- `tests/test_bl3_baselines.py` (new, 57 tests).
- Nothing under `agents/`, `pop/`, `web/bridge.py` or the existing tests changed.

## Deviation from the brief, for the orchestrator
The brief expected files in `agents/`. `tests/test_TR3_FINAL.py::test_the_committed_manifest_is_the_regeneration_of_the_committed_tree` pins a SHA-256 of every `agents/*.py` file (`evaluation/tr3_thresholds.py` `_tree(["agents","agents/rl"])`). I confirmed that adding `agents/baseline_trio.py` plus a registry line in `agents/modes.py` fails it. The brief says to stop and report if a pin breaks. The rivals can live in `server/` with no loss: the server is the only place that builds seat B for online play. So I put them there, leaving the pin and the evaluation baseline byte-identical. Cost: they are not in `agents.modes.RIVAL_IDS`, so `--rival`, `play.py` and the hosted Pyodide page do not offer them. If Saad wants them in `agents/`, that needs the TR-3 manifest regenerated, which I did not do (frozen protocol).

## The styles
- Hunter: skips the uniform detour, the wait for a patrol and lone-guard fights; fights a reachable rival instead of fleeing.
- Skirmisher: armed, keeps 2 to 4 cells away, throws its sword at an armed target when it cannot be deflected (changes stance first if that is what blocks it), then fetches it. It backs away from an armed target at close range and fights only cornered or at an unarmed figure.
- Disarmer: sweeps an armed rival (R-V11, 1-in-4 disarm roll) and never trades lunges or throws; attacks once the rival is unarmed.
- All: search along the floor before a pit, plus a leap clear when spikes are behind the seat with a guard within 3 cells. The planner also treats a landing or fall with spikes behind it and a guard in reach as a death.
- The disarm by a stance change in the two windup frames (R-V07) is not used: it cannot be timed at the 6-frame cadence.

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Three controllers, same macros and legal actions, own observation only | yes | built on `MacroController`; test imports no engine, `kind` scripted |
| 2 | Reuse the aware layers | yes | subclasses spk4 stack |
| 3 | Deterministic | yes | `test_same_seed_same_trace` x3 |
| 4 | Web: Baseline opens a choice; server builds seat B from an allow-listed id | yes | `test_the_server_refuses_an_unlisted_mode_in_create`, `test_the_page_list_matches_the_python_list`, `test_the_match_labels_...` |
| 5 | Default `baseline` and TR-3 pins unchanged | yes | `test_the_default_baseline_is_still_baseline_4`, `test_agents_tree_is_untouched`, `test_TR3_FINAL.py` passes |
| 6 | No rule or tuning change | yes | no `pop/` change |
| 7 | Seat-swapped scripted comparison, tuning only | yes | below |
| 8 | Survive the opening against the guard on several seeds | yes | 24 parametrised tests (3 bots, seats A and B, seeds 0 to 3) |

Comparison (tuning scenarios only, vs the default `baseline`, 23 starts x seeds 1,2 x both seats = 92 duels, win/loss/draw): Hunter 59/17/16, Skirmisher 57/27/8, Disarmer 55/31/6. The test asserts wins plus half draws is at least half. Held-out H6/H7 never loaded. Against `baseline-weapon-spk4` (not asserted) the Hunter and Skirmisher were below parity in my exploration, and the Disarmer slightly above.

## Tests run
```
uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider
4836 passed, 72 skipped, 49 xfailed, 30 warnings in 830.77s (0:13:50)
```
Run on a clean tree at 12f5c2b (before this report). Scope check `git diff --name-only ddb6320..12f5c2b`: only the seven paths above.

## Findings
- SPK-DEATH reproduced against my own bots before the fix. As seat B on the arena start with an idle seat A, `baseline-4-spk1` dies at frame 87, and so did all three new bots (same Pit Hall landing beside the guard, spikes behind). Hunter and Skirmisher also died at frame 376 in the Barracks, by jumping to a cell next to the guard with spikes behind it. The planner and executor changes in `server/baseline_trio.py` fix this for the new bots only. They do not depend on the Bug Fix Agent's `fix/SPK-DEATH` and do not fix `baseline-4-spk1` itself.
- A first full run on a dirty tree showed 3 unrelated failures (held-out ledger and a clean-tree check); they pass on the clean tree.
- Skirmisher as seat B can be left unarmed against an armed chaser; it still has the sweep.

## Known limitations
- The tests were written alongside exploration, not strictly before it: I tuned styles against the tuning scenarios in a scratch harness, then pinned the behaviour. The comparison therefore reflects tuning-set fitting; the held-out set was not touched.
- Many tuning starts are close-quarters, so the avoidance style is under-tested there. Each duel is mostly deterministic across seeds (the same 23 starts).
- Not in the hosted Pyodide build, `play.py` or `--rival` (see deviation).
- The browser panel was checked by node tests of `keys.js` and by Python parity only; I did not open it in a browser.
- Back-away and throw thresholds (2 to 4 cells, 3 cells for the spike watch) are my choices, not approved numbers; they affect only these scripted bots.

## Unresolved findings
None from earlier gates.

## Requested next action
Commit to review: 12f5c2b on task/TUT-1 (this report committed after it)
What changed: three allow-listed scripted rivals selectable under Baseline in the online lobby; the server builds the chosen controller for seat B.
How to check it: `uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider tests/test_bl3_baselines.py`; load the online page, click Baseline and pick a style.
What I am unsure about: the `server/` placement (deviation above); Skirmisher strength against stronger opponents; the stance and throw thresholds.
Touches the knowledge boundary or AI seat: yes (scripted AI seat B; each controller reads only its own observation and legal list). Gate 2 applies.

## Student decision required
Whether the three styles should also be offered in the hosted page, `play.py` and `--rival`. That needs a new file in `agents/` and a regenerated, frozen TR-3 manifest.
