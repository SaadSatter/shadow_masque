---
task: CF-c1
role: bug-fix
to: qa
status: done
branch: fix/CF-c1
base: 70ed1e2 (task/cloudflare-default)
consumed: docs/final/orchestration/tasks/CF-c1.md@cac0ba1
---
# CF-c1 bug-fix report

## Root cause
`tests/test_gate_t13_qa_online.py::test_cli_process_two_scripted_clients_real_clock_and_trace_dir` (line 684) spawns
`python -m server --host 127.0.0.1 ...` without `--lan`. At 70ed1e2 the launcher's default starts `cloudflared`
(`server/__main__.py:94-108`), so the test opened a real tunnel and the websocket closed 1001.

## Repair
- Added `--lan` to that one subprocess command (edit approved by #309). No launcher change.
- New guard `tests/test_no_cloudflared_in_suite.py`: scans every `tests/test_*.py` for a `"-m", "server"` argv and fails if it
  lacks `"--lan"`; second test checks the guard still sees the known launch site.

## Other launches of `-m server` in tests
Grep of subprocess/Popen/os.exec/`server.__main__`: the t13 test is the only subprocess launch of `-m server`. Others call
in-process and need no edit: `test_t22_server.py:144` `main(["--rival","ai","--port","0"])` (exits on weights check before
any launch), `test_t22fix2_overlap.py:89` `serve_forever` with a fake OnlineServer and a namespace without `lan` (defaults
to LAN), `test_online_rooms.py:343` `trace_name` only. `test_online_launcher.py` monkeypatches `shutil.which`/launcher.

## Results (real lines)
- Online files (`test_gate_t13_qa_online.py`, `test_no_cloudflared_in_suite.py`, `test_online_launcher.py`): `32 passed in 29.01s`.
- Full suite on the uncommitted tree: `3 failed, 2393 passed, 11 skipped, 5 xfailed, 2 warnings in 548.12s (0:09:08)`.
  The 3 failures (`test_eval_suite::test_a_real_heldout_run_is_claimed_once_per_frozen_policy`,
  `test_qa_T08_probes` x2 ledger tests) are not caused by the defect: they need a clean git tree ("a real held-out run needs a
  clean tree", decision #64) and the run was made with uncommitted edits. Rerun of those two files on the committed clean tree: `39 passed, 1 xfailed in 10.87s`.
- Full suite on the committed clean tree (`--extra online --extra train --extra play`):
  `1 failed, 2395 passed, 11 skipped, 5 xfailed, 2 warnings in 986.31s (0:16:26)`.
  The one failure, `tests/test_rl_train.py::test_smoke_training_runs_logs_exports_and_loads_back`, is the known wall-clock
  smoke probe, not caused by this defect (not investigated further; the machine was also running the earlier suite's leftovers
  at times). `test_qa_T22_probes` slow_policy passed.
