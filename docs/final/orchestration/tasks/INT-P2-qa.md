# INT-P2-qa — Gate 1 on the guard-combat integration (QA)
Consume: reports/INT-P2-fix-bug-fix.md on fix/INT-P2 @ 872477f (code b28eed7) and reports/INT-P2-tech-lead.md @ 4e4c229. Decisions #264.6, #281, #282, #283.
Verify: merge 5b7b54b conflicts resolved mechanically (RULE_SOURCE_MAP rows; VERSUS_REPIN → 5b7b54b with history); no golden regenerated; all features present (guard combat, spk4, pickup, PT-7 p1, PT-6, PT-5, PT-4); locked files and agents/rl/** identical to 9b551c8; the two diff-endpoint fixes keep the same assertions and paths and still fail on a guarded change (repeat a probe). Note the remaining HEAD-relative test test_spk2_and_spk3_sources_are_byte_identical_to_the_prior_review (passes; report the risk, do not change it).
Also confirm statically that the observation schema (all possible key paths in pop/observation.py) is unchanged vs 8babd41 — the Gate 2 report saw a strict subset of key paths in games, expected to be fewer uniform takes, not a removed key.
Full suite once with uv on a clean tree; counts separated (expect 0 failed).
Commit reports/INT-P2-qa.md on gate/INT-P2-qa with consumed line; push.
