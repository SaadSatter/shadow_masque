# SPK4 — sword bot lunges a rising guard (Tech Lead)
Decision #282 (+ #268, #275, #276, #281). Defect evidence: reports/PT-7-p2-qa.md on gate/PT-7-p2-qa @ 09ba565 (QA-PT7p2-1; strict xfails in tests/test_pt7_p2_qa.py -k guard_attack_loop).
Base: gate/PT-7-p2-qa @ 09ba565. Branch task/SPK4. No engine change.
- New bot `baseline-weapon-spk4` in a new file: spk3 plus only this — against a guard that is rising or standing after a knockdown, lunge instead of sweep. spk2, spk3, locked files, agents/rl/** byte-identical. Register explicitly; identity in artifacts.
- Failing test first (the D1-a/D1-c loop with spk4 must end decisively). Re-run QA's 936-run harness for spk4 vs spk3: no new time-up guard loops; report V7-7/V7-8/F5La too.
- The QA strict xfails for spk2/spk3 stay (they document the preserved bots); add spk4 counterparts that pass.
- Full suite once with uv on a clean tree; counts separated.
Commit reports/SPK4-tech-lead.md with consumed line; push.
