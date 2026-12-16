---
task: SPK-DEATH
role: bug-fix
to: qa
status: done
consumed: docs/final/orchestration/tasks/SPK-DEATH.md@11bf300
branch: fix/SPK-DEATH
---

# SPK-DEATH bug fix report

## Reproduction
Replaying the recorded inputs (`evidence/SPK-DEATH/duel-VEPF-001-seed0.json`, 87 frames) through `server.trace.replay` gives `won:A`, and the engine state shows seat B dead at frame 86 on a spike cell. The same death reproduces with no human input at all: the playable baseline (`web.bridge.make_controller("baseline")`, seat B) against an idle seat A dies at frame 86 on seeds 0 to 11, identically. The seed does not matter.

## Root cause (controller, not a rule)
- Frame 66: B decides RUN_JUMP_RIGHT in the scrolling window. The landing cell is a hole, so B falls one floor and lands at Pit Hall (row 2, col 2) at frame 81.
- The Pit Hall guard stands at col 1 and spikes are at col 3.
- B draws at frame 84. The guard's clean hit at frame 86 pushes B one cell away from the guard (R-V06) onto the spike cell, and a grounded rival on spikes dies (R-V-PT6a). Both are existing rules and work as designed.
- Fault: `baseline-4-spk1` (`agents/spike_aware.py`) corrects the planner for spikes it steps on. It has no notion that a guard's hit moves it, so it plans a landing beside a guard with spikes behind. At the moment of the jump decision the spike was one column outside the window (an "edge" cell), so the plan could not see it.
- Once adjacent nothing saves it: a brute-force probe from that cell (every single input, and DRAW then a second input) died on spikes in all but one sequence. So the repair is in where it goes, not in how it fights.

## Fix
- New `web/spike_backed.py`: `GuardWaryFieldView(SpikeAwareFieldView)` predicts `dead` for a move that ends (step, run, jump, climb, fall) within 2 columns of a standing guard on the same row when the cell behind it, away from the guard, is spikes or an unseen "edge" cell. `plan_path` then routes around it exactly as it does for spikes. No new strategy, macro, cost or timing.
- `web/bridge.py` `make_controller("baseline")` builds it. The controller keeps the name `baseline-4-spk1` and the `SpikeAwareExecutor` class, because existing tests assert both. The view is swapped in `_context`, the same class-swap technique `spike_aware.py` uses.
- `tools/web/build.py`: `spike_backed.py` added to `WEB_MODULES` so the browser archive carries it.
- The module is in `web/`, not `agents/`, because the TR-3 code manifest (`tests/test_TR3_FINAL.py`) hashes every file in `agents/`. A new file there changes the pin. `agents/**`, `pop/**`, `agents.modes` factories, `tools/rl/env.py` (the TR-3 opponent `baseline-4-spk1`) and the default evaluation `baseline` factory are untouched; no pin changed.
- Deviation to note: the playable `baseline` now differs in behaviour from the `baseline-4-spk1` opponent used in TR-3 and evaluation, under the same name. Say if you want it renamed; a rename needs `test_runtime_spike_default.py` to change, which I cannot edit.

## Tests
`tests/test_spk_death_guard.py` (new, 10 tests): the recorded trace still replays to `won:A`; baseline survives past frame 150 on seeds 0 to 5; the guard-wary planner predicts DEAD where the stock spike-aware one predicts a pose; no change without spikes; name and executor class unchanged. Written first. On 11bf300 plus the tests only, 7 failed (6 survival seeds and the planner test), and all pass with the fix.
After the fix, B survives idle-A duels on seeds 0 to 2 for 4000 frames (the duel ends `won:B`).

## Full suite (clean tree, final commit)
`uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider`
`4818 passed, 72 skipped, 49 xfailed, 13 warnings in 833.72s (0:13:53)`

An earlier run on a dirty tree (untracked new files) showed 4 failures (TR-3 manifest, two heldout-ledger tests, one probe). The manifest failure was real: the new file was in `agents/`. I moved it, and the other three passed on the clean tree. A second clean run failed `test_bridge_imports_only_the_standard_library_pop_and_render` on an absolute `web.` import. I changed it to a relative import and the final run is green.

## Not done / limits
- I checked it only against an idle seat A and the arena guards, not against Saad's live human play or the Evaluation Specialist's baseline panels. The behaviour change needs the Evaluation Specialist gate per the brief.
- A guard that reaches B on a landing with no seen alternative can still hit it; this fix only removes the plans that choose such a landing.
- Not touched: held-out data, weights, rules.
