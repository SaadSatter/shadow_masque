# TR3-ACT-qa: Gate 1 on TR-3 THROW/KICK vocabulary + kicking bot + pool wiring (qa; #291, #292)

Verify `ml/TR3-ACT` @ 371df95 (code 69c7b6a; merges task/TR3-KICKBOT cea972c). Read first: `reports/TR3-ACT-ml.md` @ b50bf5f,
`reports/TR3-KICKBOT-tech-lead.md` @ cea972c, `reports/TR3-ACT-r1-ml.md` @ 371df95, #292 verbatim
(`DECISION-292-TR3-2026-12-09.md`). Branch `gate/TR3-ACT-qa`. No training, no H7, no --live.
1. TR-2 untouched: 8 macros, encoder/policy/sampling/macros/env/train/ppo byte-identical to d312a56, weights 254690a8…
   load, TR-2 and TR-3 loaders refuse each other's weights.
2. THROW/KICK legality only from the engine legal list; never sent illegally; no KICK from a vertical hop; encoder's
   12 new features derived only from the seat's own observation and legal list (hidden-information check).
3. Kicker: own observation and legal list only, no engine import; deterministic; registered by name only.
4. Mix 15/11/15/14/20/25 matches #292.2 (rounding stated); pre-snapshot redistribution unchanged; reward untouched
   (no tools/rl change); KickMeter does not change the game.
5. Test edits: exactly the two #292.1 narrowings by exact path, TR-2 checks kept; flag the third narrowing in
   tests/test_tr3_kickbot.py (outside #292.1; orchestrator takes it to Saad) and the modes.py KICK renames.
6. Reproduce the dirty-tree cause of the 3 environment failures. Full suite on the clean tree, every line.
Report `reports/TR3-ACT-qa.md` (to Gate 2).
