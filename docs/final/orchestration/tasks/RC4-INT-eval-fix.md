# RC4-INT-eval-fix: rename the throw-eval harness attribute that trips the guard-hearts boundary test (evaluation-specialist)

On `int/RC4-on-scroll` @ 56f6712 (report `reports/RC4-INT-tech-lead.md`), `tests/test_pt7_p2_guard_hearts.py::
test_no_front_end_or_agent_reads_guard_hearts` fails: it forbids the text `._hearts` in `evaluation/`, and your
harness `evaluation/rc4_throw/throw_grid.py` (lines ~80, 90) uses its own `self._hearts` for starting hp.
Rename it (e.g. `_start_hp`); confirm the harness never reads `Guard._hearts`; do not edit the test.
Re-run `tests/test_pt7_p2_guard_hearts.py`, `tests/test_eval_rc4_throw_boundary.py` and the harness smoke; then the
full suite on the clean committed tree (shards, every line). Commit on a branch `gate/RC4-INT-eval-fix` from 56f6712
and push; report `reports/RC4-INT-eval-fix.md` (to QA).
