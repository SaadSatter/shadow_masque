# INT-PT6-merge — integrate PT-6 onto experiment/scroll (Tech Lead)
Decisions #268, #270, #271 ("Integrate against the latest experiment/scroll after PT-4 merges.").
Inputs: task/PT-6-impl @ 83e8821 (report r2); experiment/scroll @ 8f8072b (PT-4+PT-5 merged).
Do, on int/PT-6-on-scroll from origin/experiment/scroll: merge origin/task/PT-6-impl (--no-ff, no rewrite). Resolve conflicts mechanically (expected: VERSUS_REPIN → pin to the merge commit's versus.py, history kept; M3 digests / outcome hashes regenerated if the combined engine changes them, old values kept). Any non-mechanical conflict: stop and report.
- Confirm pop/versus.py contains PT-5 cut, PT-4 throw, PT-6 spike check.
- Confirm agents/baseline.py, agents/macros.py, agents/versus_baseline.py, agents/rl/**, TR-2 weights byte-identical to experiment/scroll@9b551c8 (show hashes).
- Re-run tests/run_pre_pt6_history.py.
- Full suite once on clean committed tree; report passed / skipped / xfailed / excluded separately.
Commit reports/INT-PT6-merge-tech-lead.md with consumed line; push.
