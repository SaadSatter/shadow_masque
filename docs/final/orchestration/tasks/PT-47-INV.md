# PT-47-INV: final implementation order and affected-test inventory (tech-lead; #264)
Branch `task/PT-47-INV` from experiment/scroll 9b551c8. PROPOSAL ONLY — no production or test edits. Consume `PROPOSAL-PT-4-7.md` @ main and DECISIONS #247–#264, `reports/PT-7-RR-rules-reviewer.md`, `reports/PT-6R-RR-rules-reviewer.md`, PT-5-qa-defects @ 6938f37. Produce: (1) final task order with dependencies and branch plan (PT-5, PT-6+6b, PT-4, PT-7, PT-9 sync), each with files touched and RULE_SOURCE_MAP rows; (2) complete affected-test inventory: run the full suite (extras) against scratch monkeypatches of each rule (outside git, or uncommitted) to find every existing test that fails, and for each give file::test, the assertion, which approved rule it contradicts (#n), and whether it must change or indicates a defect; flag any failing test that does NOT directly contradict an approved rule (#264 item 6 forbids changing those); mark frozen midterm tests (tests/test_rules.py, pop/situations.py) as untouchable; (3) list of new tests per task. Report `reports/PT-47-INV-tech-lead.md`.

## Amendment (Saad, 2026-12-07, decision #265)

Restart. In addition to the order and affected-test inventory, the report must give:
dependencies between items, affected files, ML implications, estimated effort per item,
which items can safely proceed in parallel, and any remaining decisions that genuinely
need Saad. Incorporate every approved decision #247–#264. Planning only: no implementation,
no retraining, no H7. Goal: a stable RC4 for playtesting (G4 in one week).
