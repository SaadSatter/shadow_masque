# TR3-ACT-fix-qa: QA re-check of D1 repair (qa; corrective cycle 1)

Verify `fix/TR3-ACT-c1` @ 44fda47 (code 2be366b; from e43afa6). Read `reports/TR3-ACT-fix.md` @ 44fda47 and D1 in
`reports/TR3-ACT-eval.md` @ e43afa6. Branch `gate/TR3-ACT-fix-qa`. Check: meter disarm totals equal engine drop_sword
calls in runner-driven games (independent probe); hook idempotent (no double counting across resets, rematches,
seat swaps); game identical with and without the meter; only agents/rl/tr3.py and that test file changed; xfail removal
justified; TR-2 untouched. Full suite on the clean committed tree. Report `reports/TR3-ACT-fix-qa.md`.
