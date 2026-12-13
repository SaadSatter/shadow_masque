---
handoff_id: HO-CF-c1-qa
task_id: CF-c1-qa
date: 2026-12-12
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/CF-c1-bug-fix.md@0d6ef45
source_branch: gate/CF-c1-qa
source_commit: see git log (tests commit precedes this report)
reviewed_commit: 0d6ef4516180ad3a762a9ae59cf79680350c0866
verdict: ACCEPT WITH NOTES
scope: Cloudflare launcher (70ed1e2) + --lan test edit (#309) + guard test
next_action: orchestrator Gate 3
student_decision_required: no
---

# CF-c1-qa: QA report

Status: done

## Work completed
Read the handoff, diffed 70ed1e2..0d6ef45 (3 files: t13 test one-token edit, new guard test, bug-fix report; no production
code changed). Read launcher code and tests, hunted for other test paths that could start cloudflared, added
`tests/test_qa_CFc1_probes.py` (6 tests), ran the full suite on the clean committed tree.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | No test can start cloudflared; try to defeat guard | Met, with notes | Guard regex only matches the literal `"-m", "server"`. My AST probe (any list/tuple with `-m`,`server` / `server.__main__` / `-mserver`, plus string scan for subprocess/os.system/shell=True) finds only the t13 launch, which has `--lan`. In-process `main([...])` calls without `--lan` (test_t22_server:144, test_qa_T22_probes:135) both exit via `verify_shipped` before serve (tampered/bad sha). Note N1. |
| 2 | Defaults `127.0.0.1`, `--lan` -> `0.0.0.0`, explicit `--host` kept | Met | `server/__main__.py` host default; `test_online_launcher.py` parametrised (3 pass) |
| 3 | Missing cloudflared exits 2 with guidance | Met | `ap.error` (argparse exit 2) "brew install cloudflared; or use --lan"; check runs before weights check; `test_online_launcher_missing_cloudflared`. `--lan` needs no cloudflared (test passes) |
| 4 | Tunnel shutdown/exit paths | Met | Read code: finally-block terminates, waits 5 s, kills; tunnel exit raises RuntimeError and still closes server. Verified with fake process in my probes: cancel -> terminate + server close; tunnel dies -> RuntimeError, server closed, no terminate; stubborn -> kill; origin `0.0.0.0` -> `127.0.0.1`, `::1` -> `[::1]`; argv exactly `cloudflared tunnel --url http://127.0.0.1:PORT` |
| 5 | No network in any test | Met | No test opens a real tunnel; probes patch `create_subprocess_exec`. t13 CLI test uses loopback only, now with `--lan` |
| 6 | Full suite, clean checkout, extras online/train/play | Met | Result below; 0 failures |

## Tests run
```
uv run --extra online --extra train --extra play pytest -q -p no:cacheprovider    (clean tree, HEAD = tests commit on 0d6ef45; load avg ~17-22 at start)
2402 passed, 11 skipped, 5 xfailed, 2 warnings in 782.33s (0:13:02)
```
Failures: none. The known wall-clock tests (test_rl_train smoke, T22 slow_policy) both passed this run; the bug-fix report saw the
smoke test fail once under load, so it remains flaky under load (not this change). Skips (11) and xfails (5) are pre-existing.
Targeted: `test_qa_CFc1_probes.py test_online_launcher.py test_no_cloudflared_in_suite.py`: 13 passed.

## Findings
- [minor] N1 `tests/test_no_cloudflared_in_suite.py:14` - guard is a regex on the literal `"-m", "server"` and cuts at the first `]`;
  it misses `-mserver`, `server.__main__` argv, runpy, f-string or variable-built argv, and in-process `main([...])` without `--lan`.
  Not reproduced as a live hole: no such test exists today. My `test_qa_CFc1_probes.py` AST scan covers the argv shapes.
- [minor] N2 Environment dependence: cloudflared is installed on this machine (`/opt/homebrew/bin/cloudflared`), so the
  `shutil.which` check would not stop an in-process `main([...])` lacking `--lan`. The two existing calls are saved only by
  `verify_shipped` failing first (test_t22_server:144 monkeypatches a bad sha; test_qa_T22_probes:135 uses a tampered fixture). If
  those fixtures ever stop failing, a real tunnel would start. Suggest adding `--lan` to them (existing-test edit, needs approval) .
- [cosmetic] `tests/test_no_cloudflared_in_suite.py` test 2 only checks the t13 file contains the pattern.

## Not checked
Real cloudflared run (network, out of scope). Playwright/browser (no UI change). CI workflows unchanged by this diff.
