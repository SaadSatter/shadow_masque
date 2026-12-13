# Task G4-DOCS-qa: Gate 1 on the G4 docs package (qa)

Verify `release/G4-docs` @ f9fc812 (work 6e51b1c; handoff `reports/G4-DOCS-tech-lead.md`, read first). Base f3fe8e1.
Check: (1) diff touches docs/README/agent-config.json only; (2) every code locator and value in the fallback taxonomy and the
CONFIGURATION corrections matches the code at f3fe8e1 (5.0 s versus_runner.py:50, 0.04 s server/rival.py:18, 20.0 s
pop/runner.py:37, WAIT/"source": "fallback", no OpenAI adapter); the taxonomy is identical in all five docs; (3) the forced-failure
command runs and passes; (4) TR-3 is never called passing; C1 146/148 and C5 186/71 match gate/TR3-EVAL f511ea5; P02 text is only
quoted from main's PLAYTEST-P02-2026-12-11.md; (5) every `[depends on TR3-DEFAULT]` / `[depends on cloudflare-default]` marker is
correct and none is missing; (6) RELEASE_ALIGNMENT.md marks every merge/push/tag/deploy as Saad's approval; build-identity commands
run where runnable; (7) full suite on a quiet run with `--extra online --extra train --extra play`; re-run
tests/test_pt_dk_qa.py::test_desktop_window_dive_kick_with_wasd_f and say whether its failure is load-only. Note: #304's "merged
after a clean suite" was a condition, not done (held at 5eb828a; CF-c1 running). Commit only `reports/G4-DOCS-qa.md` on
`gate/G4-DOCS-qa`, push. Verdict ACCEPT / ACCEPT WITH NOTES / REJECT.
