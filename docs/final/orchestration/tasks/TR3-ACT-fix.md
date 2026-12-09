# TR3-ACT-fix: D1, KickMeter loses its drop_sword patch on runner reset (bug-fix)

Defect: `reports/TR3-ACT-eval.md` @ e43afa6 (gate/TR3-ACT-eval), finding D1 (major, not a Gate 3 blocker), reviewed 371df95.
`metered_episode_factory` patches `Duel.drop_sword` before `VersusRunner` calls `ep.reset(seed)`, which builds a new Duel;
disarms_by_kick/disarms_other read 0 in runner-driven games (engine: 6 disarms during kicks in 800 games). Repro: the strict
xfail in `tests/test_eval_TR3_ACT.py`. Expected: meter counts every disarm in runner-driven games, matching the engine; the
meter still never changes the game; knockdown/damage counts unchanged. Branch `fix/TR3-ACT-c1` from e43afa6. Targeted repair
in agents/rl/tr3.py only; remove the xfail marker only because it passes; regression tests. Do not touch TR-2 files or tools/rl.
Full suite on the clean committed tree. Report `reports/TR3-ACT-fix.md` (to QA).
