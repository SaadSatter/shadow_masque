# Task CF-c1-qa: Gate 1 on the Cloudflare launcher + test repair (qa)

Verify `fix/CF-c1` @ 0d6ef45 (base task/cloudflare-default 70ed1e2; handoff `reports/CF-c1-bug-fix.md`, read first). Scope: the
launcher change 70ed1e2 (Saad's Codex session 22) plus the `--lan` test edit (#309) and the new guard test. Check: no test can start
cloudflared (try to defeat the guard, e.g. other argv shapes; strengthen with new tests only); launcher defaults (`127.0.0.1`,
`--lan` → `0.0.0.0`, missing cloudflared exits 2 with guidance) and tunnel shutdown/exit paths by reading code and the launcher
tests; no network in any test. Full suite on a clean checkout with `--extra online --extra train --extra play`; list each failure
and whether it is the known wall-clock tests (test_rl_train smoke, T22 slow_policy). Commit only `reports/CF-c1-qa.md` on
`gate/CF-c1-qa`, push. Verdict.
