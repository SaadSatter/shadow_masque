# T14-HIDDEN — hidden failing web-bridge test (Bug Fix, investigate + repair)
Defect handoff: reports/PT-7-pickup-qa.md on gate/PT-7-pickup-qa @ afa5da3.
Facts (orchestrator-verified): tests/test_gate_t14_qa_bridge.py:185 has a MODULE-level `yaml = pytest.importorskip("yaml")`, so under `uv run --all-extras` (no PyYAML) all 18 tests in the file are skipped, including non-workflow tests. With PyYAML present, `test_human_on_seat_b_uses_seat_b_keys_only` (line 108) fails, at dab7c21 and the PT-7-pickup candidate.
Do (base: task/PT-7-pickup @ 16b85ff, branch fix/T14-hidden):
1. Find when it started failing (bisect over experiment/scroll history, e.g. around PT-8 dive kick / PT-9 key changes in web/) and the root cause: code defect (seat-B key mapping in web/) or a stale test expectation contradicted by an approved rule.
2. If code defect: failing test already exists; make the targeted repair. If a stale expectation contradicted by an approved decision: change only that assertion per #264.6 and document it. Do not weaken the test.
3. Coverage fix: move the yaml importorskip so it guards only the workflow tests, so the other 17 run under uv. Adding PyYAML as a dependency needs Saad's approval — do not add it.
4. Full suite once with uv on a clean tree; counts separated; report how many previously hidden tests now run.
Commit reports/T14-HIDDEN-bug-fix.md with consumed line; push.
