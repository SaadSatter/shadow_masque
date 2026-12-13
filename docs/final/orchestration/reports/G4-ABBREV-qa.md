---
task: G4-ABBREV-qa
to: orchestrator
status: done
verdict: ACCEPT WITH NOTES
consumed: docs/final/orchestration/reports/G4-ABBREV-c1-bug-fix.md@5aa0ab4
reviewed_commit: 3aca4452710c6659d1a4330f4725dff1a3247ab5 (docs/G4-PUB, PR #85)
source_commit: gate/G4-ABBREV-qa head (this report only; no tests added)
---
# G4-ABBREV-qa

Load average during runs: about 6.4. No full suite run (per brief). No tests added: the existing test is the reproduction.

## Acceptance criteria to evidence
| # | Criterion | Result | Evidence |
|---|---|---|---|
| 1 | `git diff d776de8 3aca445` touches only the one test line, the Bug Fix report and the allowlist section | met | `--stat`: 3 files, 24 insertions, 1 deletion. `tests/test_TR3_WIRE.py` one line, `"--abbrev=7"` inserted into the `git log` call, assertion unchanged. Report is `reports/G4-ABBREV-c1-bug-fix.md`. `G4_DOC_ALLOWLIST.md` +4 lines, the "Approved non-documentation exception (decision #342)" section only. |
| 2 | d776de8 fails forced `core.abbrev=8`; 3aca445 passes forced and normal | met | Forced via `GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.abbrev GIT_CONFIG_VALUE_0=8`, `pytest -q tests/test_TR3_WIRE.py`. d776de8 forced: `1 failed, 31 passed in 5.91s` (the engine-in-protocol test, assertion at line 371). 3aca445 forced: `32 passed in 5.27s`. 3aca445 normal: `32 passed in 2.07s`. |
| 3 | `git diff --name-only gold 3aca445`: only non-doc path is `tests/test_TR3_WIRE.py`; no runtime, weights, results, artifacts, workflows; tags unmoved | met with note | 40 paths differ from gold. All are `.md`/docs, plus `tests/test_TR3_WIRE.py` and `agent-config.json`. Nothing under `pop/ render/ agents/ server/ web/ .github/ ci/`, no weights/results. Remote tags: only `gold` exists (`579cd8f` -> `eb997e6`), unchanged. Note N1. |
| 4 | Official PR #8 `game/tests/` identical to gold | met | PR #8 (open, head 657250c) file list contains no path under `game/tests/` or any `game/{pop,agents,render,server,web}/`. Not diffed against a checkout of the PR branch; based on the PR's file list. |
| 5 | PR #85 CI on 3aca445 | not yet available | At check time: pytest 3.11, pytest 3.12 and Web smoke all in progress (run 49171273220 / 49171273250). Orchestrator should re-read the result. |

## Findings
- N1 (minor, note): `agent-config.json` is a non-`.md` file that differs from gold (description strings only, from G4-FINAL-FIX 6d4fd96, #339). It is a JSON documentation manifest, so it is not a runtime change, but the brief's wording ("only path that is not documentation is the test") reads it as documentation. Confirm the allowlist covers it. This is not caused by the #342 change.
- No blockers or majors.

## Not checked
Full suite (forbidden by brief); PR #85 CI outcome (still running); PR #8 branch contents beyond its file list.
