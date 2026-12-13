---
handoff_id: HO-TR3-ACT-fix-bug-fix-c1
task_id: TR3-ACT-fix
date: 2026-12-09 ET
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/TR3-ACT-eval.md@e43afa6 (gate/TR3-ACT-eval, D1, reviewed 371df95); docs/final/orchestration/tasks/TR3-ACT-fix.md@915e5e8
source_branch: fix/TR3-ACT-c1
status: done
---

# TR3-ACT-fix cycle 1: D1 fixed

Defects: D1 fixed. Not reproduced: none. Escalated: none.

## Reproduction
`tests/test_eval_TR3_ACT.py::test_kickmeter_counts_disarms_after_the_runners_reset` (strict xfail) reproduced: engine dropped 17 swords in 60 staged seeds, meter counted 0.

## Root cause
`agents/rl/tr3.py` `metered_episode_factory` patched `Duel.drop_sword` once, on `ep._duel` as it stood when the factory returned. `VersusRunner` then calls `ep.reset(seed)` (`pop/versus_runner.py:314`), and `VersusEpisode.reset` builds a new Duel (`pop/versus.py:1503-1506`). The patch stayed on the discarded Duel, so `on_drop` never ran.

## Repair (agents/rl/tr3.py only)
The patch is now a `hook(duel)` function, idempotent per Duel object (identity list). It runs at factory time and again at the start of every `tick()`, before `inner()`, so any Duel created by a reset is hooked before it steps. `KickMeter`, its fields, window and reward independence are unchanged. The wrapped `drop_sword` still only counts and then calls the original, so the game is unchanged.

## Tests
- Removed the strict xfail marker from `test_kickmeter_counts_disarms_after_the_runners_reset` only because it now passes (function body untouched).
- New `test_kickmeter_disarms_match_the_engine_in_runner_driven_games_and_the_meter_changes_nothing`: 16 runner-driven games (kick bot vs TR-2 and baseline-4, 4 starts, 2 seeds) through `VersusRunner`; counts every engine `Duel.drop_sword` call and requires the meter total to equal it per game (engine total above 0), and the result with the meter to equal the result without it (outcome, frames, observation/legal/input chain, final snapshot hash). It fails on the unfixed code (meter 0 vs engine 2) and passes on the fix. The existing knockdown/damage test still passes.
- `tests/test_eval_TR3_ACT.py`: 16 passed.

## Full suite
Run on the clean committed tree (commit before this line was added), `uv run --frozen --all-extras python -m pytest -q`: `4443 passed, 71 skipped, 49 xfailed, 10 warnings in 798.29s (0:13:18)`.

## Notes
`agents/rl/tr3.py` is hashed into the TR-3 freeze manifest, so the manifest must be rebuilt after this lands. No training, H7, `--live`, TR-2 files, `tools/rl`, held-out, weights, rc4/rc5 or servers touched.
