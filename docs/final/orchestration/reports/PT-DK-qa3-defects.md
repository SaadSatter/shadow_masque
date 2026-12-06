---
handoff_id: HO-PT-DK-qa3-defects
task_id: PT-DK-qa3
from: qa
to: bug-fix
consumed: docs/final/orchestration/reports/PT-DK-fix3.md@4ec8484
reviewed_commit: 4ec848447122ea7e6276ed9b1a6cce7645f29c62
verdict: REJECT
---

# PT-DK-qa3 defects (#255 regression)

DK-5 [major] fix3 makes `Match._note_refused` skip inputs the latch suppresses, while the tick drops them, so they are never logged refused. Repro: `uv run --all-extras pytest -q tests/test_t20_qa_refused_mirror.py` (4 fail, 26 mismatches `dropped silently LUNGE`); passes at 226c499. Expected: tick and refusal log agree (log the suppressed attack as refused, or otherwise satisfy the existing test without editing it).

DK-6 [minor] `tests/test_pt_dk_fix.py::test_three_input_sites_use_the_helper` fails: play.py no longer contains `air_attack(`. Keep it passing without editing the test (for example keep a visible `air_attack(` use in play.py), or ask the orchestrator for an approved test update.

Keep: all of #255 behaviour (tests/test_pt_dk_qa.py, test_pt_dk_qa2.py, test_pt_dk_qa3.py, test_pt_dk_fix3.py pass). Run the full suite on a clean committed tree (the heldout ledger tests fail on a dirty tree).
