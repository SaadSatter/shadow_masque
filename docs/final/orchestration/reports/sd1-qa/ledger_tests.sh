#!/bin/sh
# QA SD-1: run ONLY the three ledger tests (temporary ledger; no real held-out run, no H7 read by this script).
# Usage from a clean checkout root:  sh ledger_tests.sh
# To show the dirty-tree cause: append a blank line to a tracked file first (then git checkout -- it).
exec uv run --frozen --all-extras pytest -q -rf --tb=line \
  "tests/test_eval_suite.py::test_a_real_heldout_run_is_claimed_once_per_frozen_policy" \
  "tests/test_qa_T08_probes.py::test_the_ledger_is_not_bypassed_by_seed_key_scenario_subset_trials_or_seed_base" \
  "tests/test_qa_T08_probes.py::test_the_ledger_line_is_written_before_the_first_trial"
