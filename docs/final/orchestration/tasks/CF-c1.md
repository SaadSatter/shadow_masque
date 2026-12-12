# Task CF-c1: online CLI test must not open a Cloudflare tunnel (bug-fix)

Decision #309 (Saad, 2026-12-12): "yes send the bug fix agent to fix it" — approves editing the existing test.
Base: `task/cloudflare-default` 70ed1e2. Branch `fix/CF-c1`.

Defect (orchestrator reproduction, recorded in STATUS 5eb828a): `tests/test_gate_t13_qa_online.py::
test_cli_process_two_scripted_clients_real_clock_and_trace_dir` (line ~683) spawns `python -m server --host 127.0.0.1
--port N ...` without `--lan`; with 70ed1e2 the launcher now starts `cloudflared` (network in tests), websocket closes 1001.
Passes 2/2 with main's `server/__main__.py`.

Repair: add `--lan` to that subprocess command only (approved existing-test edit). Grep all tests for other subprocess
launches of `-m server` and report them (edit only ones that fail the same way; list each). Add a guard test that the
suite never execs `cloudflared` (e.g. fail if any test spawns `python -m server` without `--lan`, or monkeypatch-based).
No launcher behaviour change. Run the online test files and the full suite with `--extra online --extra train --extra play`;
report real lines; name any failure not caused by this defect (known wall-clock probes: test_qa_T22_probes slow_policy,
test_rl_train smoke). Commit fix + report `reports/CF-c1-bug-fix.md`, push. Next: QA.
