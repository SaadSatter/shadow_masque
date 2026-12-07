# PT-5-impl — gate cut stops at last open cell (Bug Fix)

Decisions: #249 PT-5 (a) "stop at last open cell"; #264.6; #266 D4; #267 (order approved, start now).
Defect handoff: gate/PT-5-qa @ 6938f37 (tests/test_qa_pt5_gate_crossing.py, 4 strict xfails + 4 controls).
Plan: reports/PT-47-INV-tech-lead.md on task/PT-47-INV-r2 @ fe0a1d9, §1–§5 (PT-5 rows).
Base: e9eb09c (experiment/scroll 9b551c8 + INT-89 fix). Branch: fix/PT-5-impl.

Do:
- Bring tests/test_qa_pt5_gate_crossing.py from 6938f37 into the branch first (Step 0); un-xfail the 4 once fixed.
- Failing test first, then the engine change inside `Rival`/`Duel` only (pop/versus.py). Never touch frozen midterm tests or pop/situations.py, single-player rules.
- RULE_SOURCE_MAP row with label + locator; use id placeholder `R-V-PT5` (final id assigned at merge).
- #266 D4 (approved): the B2 training-digest goldens may be regenerated with provenance (old values kept in a comment); B1 byte pin on pop/versus.py re-pinned to the new commit with history kept. Nothing else may change. Document every changed assertion.
- Full suite `uv run --all-extras pytest -q`, one pytest at a time. Report real result lines.
No retraining, no H7, no TR-2 weight/observation change. Commit report reports/PT-5-impl-bug-fix.md (consumed line), push.
