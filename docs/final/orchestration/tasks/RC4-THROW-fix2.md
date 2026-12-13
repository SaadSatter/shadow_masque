# RC4-THROW-fix2: QA-THROW-FIX-1, codeless lobby stuck after both seats drop in the epilogue (bug-fix; cycle 2)

Defect: `reports/RC4-THROW-fix-qa.md` @ f5be954 (gate/RC4-THROW-fix-qa), finding QA-THROW-FIX-1
(server/match.py:223-227), reviewed 461ee94. Repro: `uv run --all-extras pytest -q tests/test_rc4_throw_fix_qa.py
--runxfail -k both_dropped` (fresh join gets code 'full'). Expected: once the match ends with no seat
connected, the codeless lobby resets exactly as it does for a non-epilogue end; the engine result still
stands (QA-THROW-1 repair kept). Branch `fix/RC4-THROW-c2` from f5be954. Targeted repair, regression tests,
remove the strict xfail marker only because it passes. Full suite on the CLEAN committed tree, every shard line.
Report `reports/RC4-THROW-fix2.md` (to QA). This is the second QA–Bug Fix cycle on this line.
