---
handoff_id: HO-INT-P-tech-lead
task_id: INT-P
date: 2026-12-05 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/INT-P.md@63ad4c7; reports/TR-2-consolidated.md@4b7b441; reports/TR-2-R-qa.md@e2019b7; reports/TR-2-R-evaluation-specialist.md@1bb3089; RUN-scroll-run-3-record.md, DECISIONS-2026-11-28.md rows 148 to 213, STATUS.md, INCIDENT-H7-2026-12-03.md at 63ad4c7
source_branch: task/INT-P
source_commit: d046f33aa1dbfe64241c2dd787b3868b049539f1 (base; the proposal and this report are committed on top of it; the receiver records that commit under consumed)
reviewed_commit: n/a
verdict: n/a
scope: read-only proposal for the final candidate integration and validation (no code, weights, test or gameplay change; no H7); one local latency measurement
next_action: QA fact-checks the proposal against the repository and the cited reports; Saad then decides the section 10 items
student_decision_required: yes (the eight questions in section 10 of the proposal)
---

# INT-P: tech-lead report

Status: done

## Work completed
Wrote `docs/final/orchestration/proposals/INT-final-candidate.md`: PR #46 merge readiness, candidate weights and effective-rival provenance (#209 item 4), the route by which the weights reach the playable game, measured pure-Python inference latency and load time, the greedy default, an external playtest plan with proposed weakness thresholds, H7 readiness and the exact authorisation elements, rollback, and G4 requirements with remaining tasks. Re-hashed the candidate weights in place (equal to the run record), recomputed the encoder and executor hash prefixes, read `run_h7.py` and the protocols as code and text only, and ran the full suite. Nothing was copied, merged, trained or run on a held-out file.

## Paths
- `docs/final/orchestration/proposals/INT-final-candidate.md` (new)
- `docs/final/orchestration/reports/INT-P-tech-lead.md` (this file, new)
- Throwaway latency script outside the repository (scratchpad); it is described in proposal section 4 and can be rewritten from that description. It wrote nothing to the repository.

## Acceptance criteria → evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | PR #46 merge readiness: diff, suite, approvals in force, test edits approved #212 | yes | proposal section 1: 22 files, fast-forward, four one-line edits equal to #212, still draft, merge unapproved (#212, #213); CI jobs cancelled at the 10 minute timeout |
| 2 | Candidate weights 254690a8... and effective rival provenance (#209 item 4) | yes | section 2 table; weights re-hashed; encoder and macro prefixes recomputed |
| 3 | How the weights reach the playable game (path, loader, SHA check, route to main, what changes for players) | yes | section 3 (design, route, predicted test edits) and the "what changes for players" paragraph in section 2 |
| 4 | Runtime performance, pure-Python latency and load time, machine and load labelled, at most 5 minutes | yes | section 4: M4, load average about 4.2, 838 decisions, load 6.3 ms, decide median 0.16 ms, max 1.9 ms; whole measurement about 1 second of play plus start-up |
| 5 | Greedy default | yes | section 5 |
| 6 | External playtesting: protocol, consent, telemetry, what counts as a significant weakness | yes | section 6 (thresholds are proposals for Saad) |
| 7 | H7 readiness and exact authorisation (freeze naming candidate commit, one claim, greedy only, incident constraints) | yes | section 7: refusal today, re-freeze sequence, ten authorisation elements |
| 8 | Rollback to ppo-run-1 | yes | section 8, with the caveat that ppo-run-1 is encoder-invalid on the scroll line |
| 9 | G4 submission requirements and remaining tasks with status | yes | section 9 |
| 10 | Do not copy weights, merge, run H7, or change gameplay | yes | `git diff --name-only d046f33..HEAD` lists only the two files above |

## Tests run
```
git switch -c task/INT-P d046f33; git rev-parse HEAD  ->  d046f33aa1dbfe64241c2dd787b3868b049539f1
uv run --extra train --extra online pytest -q -p no:cacheprovider      (no pygame extra; the CI extras)
3 failed, 3361 passed, 71 skipped, 7 xfailed, 20 warnings in 847.77s (0:14:07)
  the 3 failures are tests/test_t38_rig_key.py (two parametrised cases and one other): ModuleNotFoundError: No module named 'pygame'
uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider
3441 passed, 34 skipped, 7 xfailed, 21 warnings in 855.65s (0:14:15)
(the ML Agent and QA reported 3448 passed, 33 skipped, 7 xfailed; this run differs by 7 passed and 1 skipped, environment-dependent and not investigated)
```
Run on d046f33 plus the two new documents (no code differs from d046f33). `uv` was available.

## Findings
Reproduced, not fixed here (this task is read-only):

1. **[major] CI times out on the scroll line.** `gh pr checks 46`: `pytest (Python 3.11)` and `(3.12)` fail at 10m14s and 10m16s, job `cancelled` in "Deterministic tests"; `.github/workflows/ci.yml:20` has `timeout-minutes: 10`. PRs #43, #44, #45 show the same. This task's local run of the same suite took 14m07s on a loaded M4 (same command shape as CI), so the timeout is a real overrun and not a flake. Effect: no scroll-line PR has green dev CI; merging the scroll line to `main` would put a failing CI on `main`. Not fixed (outside the write set); listed as a task in proposal section 9.
2. **[minor] Pygame tests need the `play` extra.** `tests/test_t38_rig_key.py` imports `pygame` without a skip; with the CI extras (`train`, `online`) it fails with `ModuleNotFoundError` (3 failures above). With `--extra play` the result is the second line. CI installs only `train` and `online` (`.github/workflows/ci.yml`), so the same 3 tests would fail there once the timeout is cleared. I did not run CI; this is from the workflow file and my local run with the same extras.
3. **[minor] Re-freeze breaks an existing test.** `tests/test_e1_i_docs.py::test_every_h7_artifact_and_the_old_protocol_are_byte_identical_to_the_seal` compares `evaluation/heldout/H7.frozen_commit` with its blob at aa2c0dd, and a real H7 run needs that file to name the candidate commit. Needs a Saad-approved amendment (proposal 7.1). Read from the code; not run.
4. **[minor] Game-path versus runner-path parity is skipped for the shipped rival on the scroll line** (`tests/conftest.py` `PINNED_T22`, `SHIPPED_PPO`). No parity evidence exists for any weights on this line; the integration task needs a new-scenario test (proposal sections 2 and 3.2).
5. **[minor] `agent-config.json` and `evaluation/controllers.py` `POLICY_VERSION` still name ppo-run-1.** Both change with integration (proposal 3.2 item 6).

No finding was raised against the TR-2 results; I did not re-measure them.

## Known limitations
- Latency is CPython on a loaded Apple M4 laptop (load average about 4.2 on 10 CPUs, other applications running), not the browser build, a phone or a host. Eight duels from four starts, one seed.
- The integration design, the predicted existing-test edits and the H7 re-freeze sequence are from reading code and `git grep`; none was tried. `run_h7` was not executed, not even as a dry run, and no H7 or other held-out data file was opened.
- The G4 status table shows only what the repository records; Saad-only items may have moved.
- The thresholds in proposal 6.3 are my engineering proposals, not approved and not statistical.
- STATUS.md at 63ad4c7 predates the later main commit "TR-2-R-r1 accepted", which I did not read.

## Unresolved findings
The five findings above are unresolved by design; none is in this task's scope to fix.

## Requested next action
Commit to review: the commit on `task/INT-P` that holds the two files (the receiver records the sha).
What changed: two new documents only; no behaviour changed.
How to check it: `git diff --name-only d046f33..HEAD` (two paths); `shasum -a 256 <run folder>/tools/rl/logs/scroll-run-3/weights.json` equals `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab`; `shasum -a 256 agents/rl/encoder.py agents/macros.py` prefixes `635138f621e826e9` and `70a664a12bcfe4d7`; `gh pr view 46`, `gh pr checks 46`, `git merge-tree --write-tree origin/experiment/scroll d046f33`; `git diff --name-only 58b6115 d046f33` (code outside the allowed H7 set); re-run the latency probe as described in proposal section 4 and compare orders of magnitude.
What I am unsure about: whether Saad wants the scroll line as the graded G4 build (the whole route depends on it); whether the second-pair pin design needs fewer test edits than I predict; whether Pyodide latency is as comfortable as I expect (unmeasured); whether an agent-written weakness threshold is acceptable to him (his to set).
Touches the knowledge boundary or AI seat: no for this task (documents only). The integration task it proposes does (the AI seat's weights change), so Gate 2 applies to that task, not this one.

QA should check: the PR #46 and CI facts; the hash recomputations; the "refused today" claim for `run_h7` against `check_frozen` in `tools/eval/run_h7.py`; the 19-file `SHIPPED_*` count; the latency numbers by re-running a short probe; that nothing in the proposal quotes a held-out value or states a claim stronger than the Gate 2 wording.

## Student decision required
The eight decisions in proposal section 10 (merge PR #46; INT-I and its test edits; whether the scroll line is the graded build and the route to `main`; the CI timeout; rollback preference; playtest thresholds and session labels; H7 now or reserve; no further training unless a significant weakness is found). Nothing is answered here.
