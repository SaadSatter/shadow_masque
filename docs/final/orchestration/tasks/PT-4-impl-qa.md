# PT-4-impl-qa — Gate 1 on the PT-4 thrown-sword crossing (QA)

Consume: reports/PT-4-impl-tech-lead.md on task/PT-4-impl @ 862c95a (engine 2bcd1a4). Decisions #249 PT-4(b), #266 D3, #264.6, #266 D4, #267.
Verify:
- Throw crosses into the linked room, incl. from the last column; stops at void, wall, closed gate, rival, guard; mirrored for seat B; determinism.
- Hidden info: a sword in another room never appears in either seat's observation; online server sends nothing extra.
- Each changed assertion is one the brief allowed (A, the four pins, un-xfail, B8 fixture-only, B1 re-pin with history).
- IMPORTANT: the implementer's reported full-suite line is byte-identical (incl. 755.98s) to the PT-5 Bug Fix report's line. Do not rely on it — run the full suite yourself (`uv run --all-extras pytest -q`, one process) and report the real line.
- Watch the three ledger tests (test_eval_suite, test_qa_T08_probes ×2) that failed once and passed alone; determine whether flaky or order-dependent.
Write tests only; commit reports/PT-4-impl-qa.md on gate/PT-4-impl-qa with a consumed line; push.
