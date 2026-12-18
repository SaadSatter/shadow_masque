# GUARD-DISARM: a guard must never disarm a rival (R-V07)

Route: bug-fix (corrective). Branch: fix/GUARD-DISARM, built on task/SWEEP-FACE
(merge its final tip in first; do not start until SWEEP-FACE addendum r2 is committed).
Gates: QA, Evaluation Specialist, orchestrator. Decision #351.

## Defect (orchestrator reproduction, 2026-12-17)
Rule R-V07 (docs/RULE_SOURCE_MAP.md): "...a guard never disarms."
Code: pop/versus.py `Duel._contacts`, lunge windup branch, checks only that the
attacker is a Rival; the defender may be a Guard. A guard's automatic stance copy
(R-V15, REACTION_FRAMES = 6) landing during a rival's lunge windup disarms the rival.
Reproduce: replay traces/playtest/final-2026-12-17/duel-GKTY-014-seed0.json with
server/trace.py `replay`. Player A: STANCE_UP ticks 260-261, LUNGE 265 and 267; the
guard's stance lands high at duel frame 269; `drop_sword` is called from
`_contacts` (versus.py:1314) at tick 268. Only sword drop in the GKTY duels.
Expected: no disarm when the defender is a guard; the lunge resolves by the normal
block/hit rules in its active phase.

## Repair
Failing regression test first (guard stance landing in a rival's windup does not
disarm; rival-vs-rival disarm unchanged). Then the minimal condition fix.
Approved test edits (#351, same as #350): only the pop/versus.py checksum/commit
expectations in tests/test_TR3_FINAL.py, test_TR3_WIRE.py, test_ai3_difficulty.py,
test_bl3_baselines.py, test_t44_qa.py, test_t44c1_qa.py, test_eval_pt7_p1_eval.py.
Any result-pin failure (M3, baselines, T43/T44 keys, held-out ledger): stop and report.
Add to the TR-3 record note that #351 also changed the engine after the freeze.
No rule-map label change (code now matches R-V07); add locator #351 to R-V07.

## Report
docs/final/orchestration/reports/GUARD-DISARM-bug-fix.md with the real full-suite line
(`-rf`), plus whether the GKTY-014 replay still matches its recorded outcome (it is
expected not to; say so, do not edit traces).
