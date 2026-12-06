---
handoff_id: HO-E1-AMD-r2-eval
task_id: E1-AMD-r2
date: 2026-12-05 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/E1-AMD-r2-c1-qa.md@27472cc
source_branch: gate/E1-AMD-r2-eval
source_commit: 27472cc
reviewed_commit: 27472cc
verdict: ACCEPT
scope: Gate 2 of the #235 exemption and numstat-only ledger check (test-only change set)
next_action: orchestrator Gate 3
student_decision_required: no
---

# E1-AMD-r2: evaluation-specialist report

Status: done

## Work completed
Read the QA reports (c1 and r2), the diff 9fe56c5~1..27472cc, and decisions #235 and #236. No evaluation/heldout/** content opened; run_h7 not run; no training or paid call.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Real-repo ledger check is numstat-only, no held-out content enters any process | Met | `no_deletions` (tests/test_e1_i_docs.py) runs only `git diff --numstat old new -- path` and compares the deleted-count column. A spy test asserts every git call contains `--numstat` and none uses -U0, -p, --patch, show or cat-file. Binary diffs show `-` and fail closed. |
| 2 | Exemption is exactly #235 | Met | Applies only when `p == FROZEN` (evaluation/heldout/H7.frozen_commit) at the single call site (a test pins that source line). Content must `fullmatch` `rb"[0-9a-f]{40}\n?"` read as bytes (CRLF, CR, uppercase, NUL, comment, double line refused), be an existing commit, differ from the seal, and have the seal as ancestor (`merge-base --is-ancestor`). Ten malformed/non-descendant cases and a "only that file" case are tested. Other sealed files (H7.json, manifest, PROTOCOL.md, the four ledgers by path) keep the byte comparison or the numstat check. A test keeps FROZEN in the compared set. |
| 3 | H7 scenarios, scoring, criteria, single-claim, run_h7 unchanged | Met | `git diff --stat 9fe56c5~2..27472cc -- evaluation tools pop agents` is empty; `git diff --stat aa2c0dd..27472cc -- evaluation/heldout evaluation/suite.py` is empty. The change set is tests and reports only. |
| 4 | QA-2 residual accepted per #236 and documented | Met | Documented in E1-AMD-r2-c1-qa ("QA-2 residual"). Restated here: numstat cannot see a pure insertion before sealed ledger lines; run_h7 is append-only by construction; Saad accepted it (#236). Not a finding. |

## Tests run
```
uv run pytest -q tests/test_e1_amd_r2_c1_qa.py tests/test_e1_amd_r2_qa.py tests/test_e1_amd_ledger.py tests/test_e1_i_docs.py tests/test_e1_i_t2.py tests/test_t41_fix2_run_h7.py
108 passed in 12.12s
```

## Findings
None. Minor observation, not a defect: the helper's first guard also accepts any path whose basename is `H7.frozen_commit` (for fixtures), but the only real call site is gated by `p == FROZEN`, so no other file can reach the exemption.

## Known limitations
Targeted tests only; full suite not run. The residual in #236. The exemption checks ancestry, not that the named commit is the final frozen candidate; that is the single-claim and run_h7 protocol's job (#192), unchanged here.

## Unresolved findings
None.

## Requested next action
Orchestrator Gate 3 on gate/E1-AMD-r2-eval.

## Student decision required
No.

Leak findings: none found; probed git call surface of the new helpers (spy test), no held-out file opened, no encoder/observation change in this window.
Baseline fairness: not affected (no agent code changed).
Reward and training method: not affected.
Checkpoint reproducibility: not affected.
Train / held-out separation: unchanged; no tools/rl or heldout change in 9fe56c5~2..27472cc; held-out content not read by me.
Evaluation validity and confounds: H7 scenarios, scoring, criteria and run_h7 byte-unchanged; seal aa2c0dd not overwritten.
Local inference performance: not measured (out of scope).
Replay and fallback: not affected.
Training-run readiness: not affected by this task.
