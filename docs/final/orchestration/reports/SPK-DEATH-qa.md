---
handoff_id: HO-SPK-DEATH-qa
task_id: SPK-DEATH
date: 2026-12-15
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/SPK-DEATH.md@11bf300 ; docs/final/orchestration/reports/SPK-DEATH-bugfix.md@0a5c152
source_branch: gate/SPK-DEATH-qa
source_commit: 0a5c152
reviewed_commit: 0a5c152
verdict: ACCEPT WITH NOTES
scope: Gate 1 for the playable baseline spike/guard death fix (web/spike_backed.py)
next_action: Evaluation Specialist gate (baseline behaviour change), then Gate 3; Saad to decide the naming issue
student_decision_required: yes (naming, QA-2)
---

# SPK-DEATH: QA report

Status: done

## Work completed
Checked out 0a5c152 on a clean worktree, ran the full suite, re-derived the root cause, and probed 30 seeds (6 to 35, none used by the Bug Fix Agent, who used 0 to 11 idle and 0 to 5 in tests) against three seat-A behaviours. Only tests were added (`tests/test_qa_SPK_DEATH_probes.py`).

## Acceptance criteria
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Root cause is as reported | Yes | The guard-wary view is the only behavioural difference. With the playable bot swapped back to stock `baseline-4-spk1`, B died on spikes on 90 of 90 runs (seeds 6-35, three seat-A kinds, all before frame 150). With the fix, 0 of 90 died on spikes. This matches "plan lands beside a guard with spikes behind". The brute-force "nothing saves it once adjacent" claim I did not redo. |
| 2 | Survives the opening on unused seeds, idle A | Yes | seeds 6-35 idle A: 30/30 alive past frame 150, no terminal. |
| 3 | Survives against an active scripted A | Yes for spikes, no for all deaths | Against A = `make_baseline()` and A = `baseline-4-spk1`: 0 spike deaths in 60 runs. But B was killed by A's sword in 13 of 30 seeds per A kind (7 of 30 before frame 150, e.g. seeds 6 and 42, frame 147, B unarmed, A in lunge). That is an ordinary duel loss, not the reported defect. See QA-1. |
| 4 | `agents/`, `pop/`, TR-3 pins unchanged | Yes | `git diff ff4bd4a 0a5c152 -- agents pop tools/rl tests/test_TR3_FINAL.py` is empty. Changed non-doc files: play.py, web/bridge.py, web/spike_backed.py, tools/web/build.py, 4 test files. |
| 5 | Web archive includes `web/spike_backed.py` | Yes | `tools.web.build.python_files("tr3")` and `("tr2")` both list `web/spike_backed.py`; `WEB_MODULES` edited. |
| 6 | Regression test fails without the fix | Yes | Worktree at 0a5c152 with `web/bridge.py` reverted to the pre-fix selector: `tests/test_spk_death_guard.py` gives 7 failed, 3 passed (six seed tests and the planner test), as the report claims. |
| 7 | Naming issue noted | Yes | QA-2 below. |

## Tests run
```
uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider      (clean tree, 0a5c152)
4818 passed, 72 skipped, 49 xfailed, 13 warnings in 861.28s (0:14:21)
```
Matches the Bug Fix Agent's line exactly. My probe file was added after this run began, so it is not in that count. Separately:
```
pytest tests/test_qa_SPK_DEATH_probes.py
30 passed, 4 xfailed, 16 xpassed
```
The 30 passes are the spike-death assertions (10 seeds x idle/baseline/spk1). The xfail/xpass tests (non-strict) record "B alive past frame 150 vs an active A", which fails on 4 of 20 cases, see QA-1.

## Findings
- QA-1 (minor, note): with an active seat A, the playable baseline still loses an early sword fight on some seeds (died:stabbed, frame 147 on seeds 6 and 42; B has no sword drawn, A lunging). Not a spike or guard-push death, so the reported defect is fixed, but Saad's "dies almost immediately" impression may persist against a real opponent. Out of scope here (combat behaviour is the Evaluation Specialist's area). Stock bot dies to spikes on every seed, so this is not a regression.
- QA-2 (for Saad, naming): the playable `baseline` keeps the name `baseline-4-spk1` and the `SpikeAwareExecutor` class, but its planner is now `GuardWaryFieldView`. The evaluation and TR-3 opponent `baseline-4-spk1` (agents/spike_aware.py via tools/rl/env.py) is the unmodified bot. Two behaviours share one name, so evaluation numbers for "baseline-4-spk1" do not describe what players face, and logs or traces labelled `baseline-4-spk1` are ambiguous. Renaming (for example `baseline-4-spk1-gw`) needs `tests/test_runtime_spike_default.py` changed; QA did not do it. Saad decides.
- QA-3 (note): `web/spike_backed.py` treats any unseen "edge" cell behind a guard as spikes (conservative), so the bot may now avoid some fights and routes it previously took. Behaviour effect on baseline panels is unmeasured; this is the Evaluation Specialist gate.
- No blocker or major findings. No hidden information is read: the view uses only the seat's own observation figures and tiles. The change set also carries Saad's cherry-picked 94083ec (docs, play.py, test edits), which I did not review beyond the green suite.

## Evidence images
None taken.
