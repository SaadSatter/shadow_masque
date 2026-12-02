---
handoff_id: HO-T41-fix3-eval
task_id: T41-fix3 (combined Gate 2 for T41-fix2 and T41-fix3)
date: 2026-12-02 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: tasks/T41.md@fea77c6 (T41-fix2, T41-fix3 and Combined Gate 2 sections); reports/T41-fix2-tech-lead.md@7fc29ef; reports/T41-fix2-qa.md@78db706; reports/T41-fix3-tech-lead.md@422c52f; reports/T41-fix3-qa.md@2849f7f
source_branch: gate/T41-fix3-eval
source_commit: the commit that adds this file (tip of gate/T41-fix3-eval)
reviewed_commit: 2849f7f
verdict: ACCEPT WITH NOTES (one fix before the seal: F1)
---

# T41-fix2 + T41-fix3: Evaluation Specialist report (combined Gate 2)

## Work completed
Read the four consumed reports, then `tools/eval/run_h7.py`, `evaluation/h7_decision.py`, the `h7_rule.py` converter and `write_sealed`, `evaluation/suite.py` (`LEDGER_FILES`, `_dirty`, `Trial`, `run_trial`, `result_for`), PROTOCOL 3.3, and the training side (`tools/rl/env.py`, `train.py`) for leaks. No production code, test, weight, H6, H7, training or paid call was touched. I ran:
- the five H7 test files (60 passed);
- an end-to-end probe on synthetic inputs in a temp dir (converter, `write_sealed`, `verify_sealed`, `run_h7`, real engine, a waiting stub policy);
- a ledger-key probe;
- a seal-time probe: dummy `{}` files created at the two default paths and deleted again; `git status` was clean afterwards.

The full suite was not rerun (QA ran it at 4e24f02: 2746 passed, 33 skipped, 6 xfailed, 0 failures; I only reran the H7-related files).

## Paths
Added: this report only. Probe scripts are in the scratchpad, not committed.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | `run_h7.py` implements PROTOCOL 3.3 and #185 faithfully | yes | Hash is checked on raw bytes before parse; 8 starts, no forced seat. The policy plays MvS and SvM on each of the 8 starts and the reference plays SvS twice. The 16+16 rows go to `h7_decision.decide` unchanged. An aborted or crashed game becomes an "aborted" row and so FAILs. `policy_errors` is read per seat. `decide` constants match PROTOCOL (test parses all six). |
| 2 | Converter and `write_sealed` give the format `run_h7` verifies | yes | End-to-end probe: `generate` (synthetic inputs on the real floor map) -> `write_sealed` -> `run_h7` ran all 32 real 3,600-frame games, 0 aborted, 0 errors, 18.6 s with a waiting stub. The manifest hash round-trips. Overwrite is refused. |
| 3 | Batch (b) path and split do not leak into training or H7 | yes | `generate` takes H7 first and batch (b) from what is left (disjoint cells and posts), both excluding the training cells and posts. `tools/rl` and `agents/rl` never name `evaluation/` except `train_distribution.json` (a source-scan test enforces this). `validation_b.json` is split `tuning`, so it is validation, not training. |
| 4 | QA-N2 severity | low | See findings. |
| 5 | Fit to be the frozen commit | not as is | See "Seal readiness" (F1, F3). |

## Leak findings
None found in the changed files. Probed:
- The CLI reads only result rows and the seat's own `policy_errors`.
- It hands the policy a factory, never the engine, the start file or the seed key.
- H7 scenario files carry guard ids (`h7k-g1`) and the seed key stays in the evaluator; seats see only their own observation through the unchanged runner.
- The H7 file and `validation_b.json` are not reachable from `tools/rl`.
- The ledger and results are written outside any seat's reach.

## Baseline fairness
Unchanged by these tasks. The reference and the opponent are the same `versus-baseline` (AVOID_MARGIN 1, decision cadence 6, the same cadence the policy was trained on: `EVERY = 6` in `tools/rl/env.py`). The policy is built with `decision_every=6`. No asymmetry was added.

## Reward and training method
Out of scope for these commits (no change under `tools/rl` or `agents/rl`). Last weights exported, no checkpoint picked by held-out score (T41 Gate 2, unchanged).

## Checkpoint reproducibility
`run_h7` loads weights only with the recorded SHA-256 (`load_net`) and refuses `encoder_valid = False` (the shipped `ppo-run-1.json`) before the ledger is claimed. The ledger key is the raw `--sha256` string (F1).

## Train / held-out separation
Holds. H6 untouched (`evaluation/heldout/H6.json`, ledger, README unchanged in 78db706..2849f7f; diff touches only `suite.py`, `h7_rule.py`, tests, reports). H7 and batch (b) do not exist in the tree. Seal-time dependence: F3.

## Evaluation validity and confounds
- Effective n is 8 to 16. The "matched reference" is deterministic and symmetric: the two SvS games of a start are one game read from both seats, so the reference's wins-minus-losses is always 0 and its score is always 8.0/16. In the probe the reference showed 3W 10D 3L and wins-minus-losses 0. So the "wins minus losses at least the reference's" clause is exactly "policy wins >= losses". The tech lead said this and it is consistent with Gate 2 N1. It makes ACCEPT satisfiable (for example 5W 3D 8L is not, 8W 0D 8L is: score 8, lower bound above 0.25, 8 wins) and is harmless, but any post-run text must not present the reference as an independent comparison (F4).
- ACCEPT needs: not FAIL, wins >= losses, at least 4 wins, Wilson lower bound >= 0.25 (7.5 win-equivalents). FAIL needs upper bound < 0.5 (4.0 or fewer). Reachable, not trivially.
- Probe, stub that only waits: FAIL (0W 7D 9L, upper bound 0.463), as the rule intends.
- Strata: the stratum is derived from the rival rows at the run, ledge if either rival is off row 2. With synthetic starts all 8 were ledge, so the ground stratum printed nothing (below the 4-start minimum is handled by `stratum_report`). Real H7 may well have under 4 ground starts; the report must then say "insufficient sample, no claim".
- Claim wording is in both documents (QA verified); QA-N2 (the prohibition test only needs the word "never" in the same paragraph) is low severity: current text is correct, and the risk is a future edit. No action before the seal.

## Local inference performance
Measured (M-series Mac, this session): 32 real 3,600-frame games with a waiting stub policy took 18.6 s. That excludes real policy inference and is a lower bound; the real run's time is not measured (no valid checkpoint exists). Inference cost per decision is covered by earlier gates.

## Replay and fallback
Not changed. `run_trial` still saves two-seat traces per game and the runner's fallback labelling is untouched. A crashed or busy game becomes an "aborted" row, never dropped (probed by tests; I did not re-prove replay).

## Tests run
```
uv run --frozen --all-extras pytest -q -p no:cacheprovider tests/test_t41_fix2_run_h7.py tests/test_t41_fix2_docs.py tests/test_t41_fix2_qa.py tests/test_t41_fix3.py tests/test_t41_h7_decision.py
60 passed in 1.55s
(seal-time probe, dummy files at evaluation/heldout/H7.json and evaluation/scenarios/validation_b.json, then removed)
tests/test_t28prep_h7_rule.py + tests/test_t41_fix3.py: 2 failed, 33 passed
```
Full suite: not run by me (QA's line above).

## Findings
**F1 [fix before the seal; reproduced]: the one-run ledger is keyed on the raw `--sha256` string.** `load_net` compares the hash case-insensitively (`str(sha256).lower()`), but `run_h7` writes and compares `policy_key` as typed. Reproduction (synthetic, temp dir): after a full run with key `"a"*64`, a second `run_h7` call with the same file and key `"A"*64` was not refused and went on to play (probe printed "UPPERCASE KEY ALLOWED A SECOND RUN"). Hence the stated rule "one run per policy, no rerun" (PROTOCOL 3.3, N4) can be bypassed by an upper-case copy of the same hash. Fix (evaluator code, so before the seal): lower-case `policy_key` in `run_h7`/`main` (better: key the ledger by the SHA-256 the loader computed from the weights file), with a failing test first. Related, procedural, no code change needed: `--ledger`, `--h7` and `--manifest` can be overridden on the command line, and the ledger is untracked, so the guard is operator discipline; T42 must use the defaults.

**F2 [note]: the run commit is not compared with the frozen commit.** `run_h7` requires a known commit and a clean tree, and records the commit, but does not check that the commit is the sealed one. T42 must record the frozen commit in the seal record and check that the run commit differs from it only by the data files, the ledger exemption and the test edits in F3.

**F3 [T42 must plan for it]: two existing tests fail once the sealed files exist.** `tests/test_t28prep_h7_rule.py::test_no_h7_or_validation_file_exists_and_the_cli_prints_counts_only` and `tests/test_t41_fix3.py::test_default_paths_are_the_ones_the_cli_reads` assert that `evaluation/heldout/H7.json` and `evaluation/scenarios/validation_b.json` are absent (reproduced with dummy files). The sealed commit would otherwise have a red suite. They need an authorised edit in the seal commit (assert the manifest hash instead of absence). Those edits are test-only and do not change the frozen evaluator; `git status` shows an untracked `H7.json` as dirty, so the seal commit must be made before any run.

**F4 [note]: the reference is vacuous by symmetry** (see validity). Post-run text should say "reference wins-minus-losses is 0 by construction".

**F5 [note]: the converter has run only on synthetic input.** `write_sealed` generates before it writes, so a `RuleError` on the real inputs (for example a guard post crossing a room) leaves nothing written. That is a rule failure, not a data-corrupting one; it would be a stop-and-report for T42, not a retry with a changed rule.

**F6 [note, tech-lead report wording]**: `h7_decision.WORDING` and the effective-n note are carried into the results file; good. The batch (b) split `tuning` and path `evaluation/scenarios/validation_b.json` are acceptable: nothing in training reads them and the rule keeps it disjoint from H7.

## Known limitations
No real H7, no real policy run (no valid checkpoint exists), no real inference timing, no full-suite rerun, no replay re-proof, and no cross-OS check of the converter bytes (hash is of the bytes written, so portable).

## Seal readiness (is 2849f7f fit to be the frozen commit for T42?)
**Not as it stands. 2849f7f is fit once F1 is fixed.** Everything else is sound: the rule is implemented exactly, the file format and manifest round-trip through the real engine, H6 is untouched, no leak path to training, and ACCEPT is satisfiable. F1 is a small, evaluator-only change (lower-case the ledger key, one test), so I recommend a short T41-fix4 plus a short QA, and then freezing that commit instead. If the orchestrator prefers to freeze 2849f7f, the ledger guarantee holds only if T42 uses the lower-case hash and the default paths; I would record that as an accepted limitation, not as a clean pass. In both cases F3's two test edits belong to the seal commit, which is a descendant of the frozen commit.

## Unresolved findings
F1 (open, blocks a clean freeze), F2, F3 (T42 plan), F4, F5.

## Requested next action
Orchestrator: choose between T41-fix4 (F1) and an accepted limitation. T42 plan items: F2, F3, F5. No Student decision.

Training-run readiness: not applicable to this gate (no training change; the training run is gated by the T41 Gate 2 notes already issued).

## Student decision required
none
