---
handoff_id: HO-SWEEP-FACE-qa
task_id: SWEEP-FACE
date: 2026-12-17
from: qa
to: evaluation-specialist
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/SWEEP-FACE-tech-lead.md@6df17609
source_branch: gate/SWEEP-FACE-qa
source_commit: see git log (report commit)
reviewed_commit: 6df17609
verdict: ACCEPT WITH NOTES
scope: Gate 1 QA of the facing clause in the sweep block (decision #347) and the pin edits (#349, #350)
next_action: Gate 2 (baseline and RL behaviour under the new sweep rule), then Gate 3
student_decision_required: no
---

# SWEEP-FACE: QA report

Verdict: **ACCEPT WITH NOTES**. No blocker, no major finding.

## Acceptance criteria

| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Engine diff is only the facing clause in the sweep branch; tests cover the cases | yes | `git diff 851241a..6df17609 -- pop/` is one line in `Duel._contacts`: `(other.armed and facing_me and other.stance == "low") or other._airborne`. `facing_me` is the existing lunge/kick variable. 5 tests in `tests/test_sweep_face.py`; I added 10 probes (below). |
| 2 | Test edits are pin-only within #349/#350 | yes, with note N1 | see section 2 |
| 3 | TR-3 manifest diff changes only `pop/versus.py` hash and manifest sha; note accurate | yes | see section 3 |
| 4 | Clean full suite, ledger failures settled | yes | `4947 passed, 72 skipped, 49 xfailed, 30 warnings in 662.34s`, 0 failed |
| 5 | TR3_WIRE depends on sha 82af510 | confirmed (N2) | see section 5 |

## 1. Engine diff and coverage
Only `pop/versus.py` of `pop/` changed (one line, plus an inline comment). Guards cannot sweep (the sweep macro is on `Rival` only), so "guard defender" is the only guard case, and it is covered.
My probes, `tests/test_qa_sweep_face_probes.py` (10 tests, all pass on the branch). Run against origin/main (old rule), 3 of them fail, as do 2 of the Tech Lead's; so the tests test the change:
- seat swap, B sweeps A, both directions (back turned: swept plus disarm draw; facing low: blocked, no draw);
- mid and high stance facing are still swept (unchanged);
- back-turned low, failed roll: swept, sword kept;
- knocked-down back-turned low defender: no draw, spent (R-V12 protection holds);
- unarmed back-turned: swept, no draw;
- guard swept from behind: knocked down, no RNG draw (R-V55);
- airborne plus low plus back turned: avoids, no draw;
- same seed and actions twice: identical.
Not run: a facing-away defender whose facing flips mid-sweep (the clause reads facing at the contact frame like the lunge block; same behaviour as R-V05, so I did not probe further).

## 2. Test edits (all diffs read)
- `test_t44_qa.py`, `test_t44c1_qa.py`: one line each, `VERSUS_REPIN` 888172a -> 82af510 plus a comment. Pin-only.
- `test_TR3_WIRE.py`: "last commit that changed pop" now skips the single hash 82af510. Pin-only.
- `test_bl3_baselines.py`: one line filters `pop/versus.py` out of the diff. Pin-only, but it is a path filter, not a hash: any later edit to `pop/versus.py` passes this check.
- `test_eval_pt7_p1_eval.py`: normalises the exact new clause text out before counting the frozen hunk. Pin-only and exact-string; it fails if the clause changes.
- `test_ai3_difficulty.py`: `ALLOWED_EDITS` widened by 10 paths. Every one of those 10 paths is an edit I verified above is approved (`pop/versus.py`, the 3 TR3-CRITERIA files, the 5 pin test files). It hides no unapproved edit **today**: the full branch diff against main touches no other path in the checked areas (`agents`, `pop`, `evaluation`, `tests`). Note N1: the check is path-level, so it will also let any future change to those 10 paths through (notably `pop/versus.py`), i.e. the ai3 "nothing frozen changed" guard no longer guards the engine file. Same for the bl3 filter. A hash pin would be tighter; this is the Tech Lead's disclosed trade-off and it matches the earlier ALLOWED_EDITS style.
- The 5 pin-only edits and ai3 are the only edited existing tests; `git diff --name-status` shows no other existing test modified.

## 3. TR-3 manifest
`git diff 851241a..6df17609 -- evaluation` : `PROTOCOL_MANIFEST.json` one line (`pop/versus.py` af5e1b19... -> 4907b780...), `.sha256` one line, plus the new `ENGINE_CHANGE_NOTE.md`. No result row, control file, threshold or `engine_commit` changed. The new hash equals the real hash of the file (the TR3_FINAL regeneration test passes). The note is accurate: it says the rows were measured on 888172a, names two tests that pass on the stored rows, and states plainly that this is not a TR-3 re-run on the new engine. It claims no re-run. `ce464881` blob of `pop/versus.py` is identical at 82af510 and 6df17609.

## 4. Full suite (clean worktree, detached at 6df17609)
Command: `uv run --extra train --extra online --extra play pytest -q -rf -p no:cacheprovider` (extras needed: plain `uv run pytest -q` lacks numpy here).
```
4947 passed, 72 skipped, 49 xfailed, 30 warnings in 662.34s (0:11:02)
```
No failures. The Tech Lead's ledger failures (`test_eval_suite::test_a_real_heldout_run_is_claimed_once_per_frozen_policy`, two in `test_qa_T08_probes.py`) did not occur. I also ran `tests/test_eval_suite.py tests/test_qa_T08_probes.py` alone on both origin/main (4d6b6ac6) and 6df17609: `39 passed, 1 xfailed` on each. So they are neither caused by this change nor reproducible; load or order dependent (they fail only when other runs overlap). The skips are the suite's usual skips; I did not itemise them. My 10 new probes were not in that clean tree; they pass alone (`15 passed` with `test_sweep_face.py`).

## 5. TR3_WIRE sha dependency (confirmed)
`test_TR3_WIRE::test_the_engine_in_the_protocol_is_the_last_commit_that_changed_pop` skips the literal abbreviated hash `82af510`; `test_t44_qa` and `test_t44c1_qa` read `git show 82af510:pop/versus.py`. All depend on commit 82af510 keeping its sha. A **squash merge** (or rebase) of task/SWEEP-FACE would rewrite it: the wire test would then see the squash commit as the last pop change and fail against `FINAL_ENGINE` 888172a, and the t44 pins would break. Merge with a merge commit or fast-forward only. (Branch `fix/GUARD-DISARM` also contains 82af510, so its sha is shared and stable.)

## Findings
No reproduced defects.
- N1 minor (concern, not a defect): path-level allowlists (ai3 `ALLOWED_EDITS`, bl3 filter) no longer detect further edits to `pop/versus.py`. Consider re-pinning by hash after this merge or in the guard-disarm task, which also edits `pop/versus.py`.
- N2 minor (process): merge must preserve 82af510 (section 5).
- N3 minor (docs): tech-lead report r2 says the final ai3 edit was not followed by a full re-run; this QA run covers it (0 failures).
- N4 (Gate 2): gameplay effect not measured: sweeps from behind now land on low-stance defenders; baseline and RL policies were trained/tuned on the old rule. Not QA's call.

## Hidden-information check
Change reads only engine-internal facing at the contact stage; no observation, legal action or log field changed. No leak.

## Evidence images
None taken or committed.
