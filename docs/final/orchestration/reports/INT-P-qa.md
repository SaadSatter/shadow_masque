---
handoff_id: HO-INT-P-qa
task_id: INT-P
date: 2026-12-05 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/INT-P-qa.md@origin/main (acd3c28 and later); docs/final/orchestration/reports/INT-P-tech-lead.md@cea49cbc959b58cea67b786152b9ccee2b997daf; docs/final/orchestration/proposals/INT-final-candidate.md@cea49cbc959b58cea67b786152b9ccee2b997daf
source_branch: gate/INT-P-qa
source_commit: the head of gate/INT-P-qa holding tests/test_INTP_qa_facts.py (the receiver records this report's own commit)
reviewed_commit: cea49cbc959b58cea67b786152b9ccee2b997daf
verdict: ACCEPT WITH NOTES
scope: Gate 1 fact-check of the INT-P proposal (read-only; no H7 run, no H7 data opened)
next_action: orchestrator passes the proposal and these notes to Saad for the section 10 decisions
student_decision_required: yes (the proposal's eight section 10 questions; none answered here)
---

# INT-P: qa report

Status: done

## Work completed
Read the Tech Lead's report and the 286-line proposal at cea49cb, switched to `gate/INT-P-qa` at cea49cb and re-checked every fact the brief names against the repository, `gh` and my own runs. Re-hashed the weights and two code files, re-ran the load check with warnings as errors, re-measured latency, read `tools/eval/run_h7.py` and `tests/test_e1_i_docs.py` as code, checked the PR and CI facts, ran the full suite, and found the cause of the 3441/3448 difference. Added one small test file that pins the reproducible facts. No production code or existing test touched.

## Paths
- `docs/final/orchestration/reports/INT-P-qa.md` (this file)
- `tests/test_INTP_qa_facts.py` (new; 4 tests)

## Verdict
**ACCEPT WITH NOTES.** Every stated fact I could check reproduced. No blocker or major finding. Five minor notes below; none changes a recommendation, and one (N1) is a count slip in the report's own checks.

## Acceptance criteria → evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Every #213 and #214 item covered (section 13 map) | yes | #213 contents (read at origin/main `DECISIONS-2026-11-28.md` row 213): PR #46 readiness (section 1), weights and provenance (2), integration (3), runtime (4), greedy (5), playtesting (6), H7 (7), rollback (8), G4 (9). #214 priorities (row 214), all ten present in section 13: weights and provenance, encoder compatibility, greedy, human vs TR-2, pygame/browser/multiplayer, latency and reliability, gameplay invariants, reversibility, H7, playtesting and difficulty. The reserved approvals (PR #46 merge, policy replacement, H7, official repo) are stated as not done |
| 2 | Weights SHA and load check (251, 64, 64, 9; encoder_valid) reproduce | yes | `shasum -a 256 sm-run-88e9978/tools/rl/logs/scroll-run-3/weights.json` = `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab`, 428,208 bytes. `policy.load_net` with `warnings.simplefilter("error")`: sizes (251, 64, 64, 9), `encoder.N_FEATURES` 251, `encoder_valid` True, no warning. `shasum` of `agents/rl/encoder.py` starts `635138f621e826e9`; `agents/macros.py` starts `70a664a12bcfe4d7` (both equal the proposal). Pinned in `tests/test_INTP_qa_facts.py` (4 passed) |
| 3 | Latency reproduces roughly (at most 2 min) | yes, with a caveat | My probe: 8 duels from the first four tuning starts in both seats, greedy, shipped path, against baseline-4, seed 0. Load 8 to 10 ms (proposal 6.3 ms), 832 decisions, median 0.30 ms, p95 1.6 ms, p99 2.2 ms, max 13.6 ms, 0 policy errors, all 8 duels won by the policy. Same order of magnitude as the proposal (median 0.16, p99 1.42, max 1.91). Mine ran while a full pytest run used the machine (load average 4.4), so the single 13.6 ms maximum is contention and is still under 1/2 of the 0.04 s online budget |
| 4 | CI timeout claim | yes | `.github/workflows/ci.yml:20` `timeout-minutes: 10`. `gh pr checks 46`: pytest 3.11 fail 10m14s, 3.12 fail 10m16s, smoke pass 39s. `gh run view 47476010179`: both jobs and the step "Deterministic tests" conclude `cancelled`. PRs 43, 44, 45: both pytest jobs fail at 10m02s to 10m41s. Added fact: #43, #44 and #45 show state MERGED in `gh pr list`, so the scroll line has been merged three times with red CI (N3). `main` CI runs for recent orchestration pushes are `success` (main holds its own suite) |
| 5 | H7 refusal claim (read `run_h7` and the frozen-commit check; do not run) | yes | `tools/eval/run_h7.py` lines 75 to 83 and 116 to 147: `check_frozen` runs `git diff --name-only --no-renames <frozen>..HEAD` and raises `H7Error` for anything outside `SEAL_DATA_FILES + SEAL_TEST_FILES + ledgers + FROZEN_REL`. The frozen commit 58b6115 is an ancestor of the tree. Diff names to d046f33: 163 files outside the allowed set, 23 of them code outside `docs/` and `tests/` (agents, evaluation, server, tools, web), so the refusal holds. `tests/test_INTP_qa_facts.py::test_run_h7_frozen_check_would_refuse_today_by_names_only` reproduces it from names only (it imports the module for `allowed_after_seal()` but does not call `check_frozen` or `run_h7`). The blob-test claim: `tests/test_e1_i_docs.py:54-66` takes every path under the seal with a name starting `H7` (which includes `H7.frozen_commit`) and asserts the HEAD blob equals the blob at the seal, so rewriting that file would fail it (read, not run) |
| 6 | Suite discrepancy (3441/34 against 3448/33) explained | yes | Cause found and reproduced. The `anthropic` package is in the `model` extra, which the Tech Lead's command (`--extra train --extra online --extra play`) does not install. `tests/test_provider_sdk.py:13` is `pytest.importorskip("anthropic")`, so the whole file is one skip. With `--extra model` that file gives `7 passed`. 3441 + 7 = 3448 and 34 - 1 = 33. The ML Agent's and QA's environment evidently had `anthropic`. Not a code or flake difference. My own full run on cea49cb without it: `3441 passed, 34 skipped, 7 xfailed, 21 warnings in 889.41s (0:14:49)`; a second run with `-rs`: `3441 passed, 34 skipped, 7 xfailed, 21 warnings in 858.68s (0:14:18)`, and its skip list matches: anthropic, yaml and PIL not installed (3), the pinned one-room and scroll-line skips (`PINNED_T22`, `SHIPPED_PPO`, 19), original Level 1 not fetched (6), images not bundled (2), guard-dependent sword tests (4). Both runs are over the 10 minute CI limit |
| 7 | Rollback options factual | yes | `agents/rl/policy.py:33-34` `SHIPPED_*` = ppo-run-1 (file is 429,906 bytes); `:42` `INVALID_FOR_ENCODER = frozenset({SHIPPED_SHA256})`. The pytest warnings in my run (`weights 80e4a110 are not valid for this encoder ... scrolling line`) show the invalid-encoder warning fires in practice. `tools/web/build.py:61` `RL_FILES` lists `weights/ppo-run-1.json`; `tests/test_t22_modes.py:206-207` and `tests/test_qa_T22_probes.py:247` assert the bundle equals `SHIPPED_*`. Baseline fallback exists in `agents/modes.py`. The caveat that rollback to ppo-run-1 is not a safe state on the scroll line is supported by the code. The one-line `RIVAL_*` rollback is a design proposal; those constants do not exist yet (stated as proposed in section 3.2) |
| 8 | Playtest thresholds labelled as judgement | yes | Section 6.3 heading says "proposed thresholds for Saad to accept, change or reject before the first session; they are engineering judgement, not statistics". Report limitation 5 says they are not approved and not statistical. The Experience row notes small samples and lists non-triggers. No threshold is stated as a rule |
| 9 | No code changes on the branch | yes | `git diff --name-only d046f33 cea49cb` lists only `docs/final/orchestration/proposals/INT-final-candidate.md` and `docs/final/orchestration/reports/INT-P-tech-lead.md` |
| 10 | Nothing quotes a held-out value or overstates the Gate 2 wording (Tech Lead's own ask) | yes | Section 2 repeats the Gate 2 limits (single seed, confounds, development starts, clustered lower bound 36.3% below 38.5%). Numbers I spot-checked against `ml/TR-2-R` `TR-2-consolidated.md`: 33 of 36, 48.3% against 29.6%, greedy 79/0/1 of 80, specialists 128/0/0, sampled draws 98 to 2 of 1,600, sightings 2 of 80 to 63 of 80, length ratio 0.681 and 0.688. The "1 of 16 V7" loss is a development-start (V7) figure, not H7. The 62% stalemate figure is explicitly V7. No H7 outcome appears |

## Other claims checked
| Claim | Result |
| --- | --- |
| PR #46: head d046f33, base `experiment/scroll`, draft, 22 files, +3,101 -6, mergeStateStatus UNSTABLE | confirmed by `gh pr view 46` |
| Fast-forward: merge base equals scroll tip 8e35b97; `git merge-tree --write-tree` clean | confirmed: merge-base and `origin/experiment/scroll` both 8e35b97a2437; merge-tree printed a tree id only (no conflict lines) |
| PR #46 merge unapproved | consistent with #212 and #213 text read at origin/main |
| 19 test files use `SHIPPED_*` | `git grep -lE "SHIPPED_WEIGHTS|SHIPPED_SHA256" tests` gives 19; 20 with `SHIPPED_PPO` (a skip label) |
| `h7_ledger.jsonl` absent; `ledger.jsonl` present | `ls evaluation/heldout`: H6.json, H7.frozen_commit, H7.json, H7.manifest.json, ledger.jsonl, README.md (names only) |
| `agent-config.json` and `POLICY_VERSION` still name ppo-run-1 | confirmed (`agent-config.json` lines 26 and 63; `evaluation/controllers.py:35`) |
| Fallbacks are labelled `"source": "fallback"` | present at `agents/modes.py:199` and `server/match.py:351` |
| `MACRO_EVERY = 4` | `agents/rl/policy.py:28` |

## Findings
No blocker, major or reproduced defect.

- **N1 [minor] Counts and wording slips.** The Tech Lead lists 23 code files differing from the frozen commit; that is correct only after excluding tests and docs (163 files differ outside the allowed set in total; the proposal says "dozens of changed files outside the allowed set (agents/, server/, tools/, evaluation/*.py, web/, tests)", which is accurate). `tools/eval/run_h7.py` itself is among the changed files (not an allowed file), so the proposal's list of files `run_h7` tolerates is complete, but a reader may assume it is unchanged since the seal. Reproduce: `git diff --name-only 58b6115 d046f33 | grep run_h7`. Expected: stated; actual: not stated. No effect on the conclusion.
- **N2 [minor] Suite discrepancy explained, wording to fix.** The proposal says "environment-dependent and not investigated". It is the `model` extra (item 6 above). The CI command in `ci.yml` also lacks `play`, so CI would show three pygame failures as the Tech Lead found; I did not rerun that variant. Reproduction: `uv run --extra train --extra online --extra play --extra model pytest -q tests/test_provider_sdk.py` gives `7 passed`.
- **N3 [minor] Three red-CI merges.** PRs #43, #44 and #45 were merged into `experiment/scroll` with both pytest jobs failing at the timeout. The proposal says the CI fails on them but not that they merged; no required-check rule evidently blocked them. Relevant to decision 4 (CI timeout) and to the Alpha "dev CI green" check.
- **N4 [minor] Latency reproduces in order of magnitude, not exactly.** Under load (a full suite running) I measured load 8 to 10 ms, p99 2.2 ms, max 13.6 ms, against the proposal's 6.3, 1.4 and 1.9. Both are far below the 0.04 s online budget. The proposal already says "loaded laptop"; it is still unmeasured for Pyodide, phone and host.
- **N5 [minor] H7 refusal is shown from names only.** I did not call `check_frozen` or `run_h7`, in line with the brief. The 7.2 re-freeze sequence and the amended-blob-test idea are design, untested by anyone. I did read `evaluation/heldout/H7.frozen_commit`'s 40-hex commit pointer while checking the frozen-commit code path; it names a commit, not data. I did not open `H7.json`, `H7.manifest.json` or `ledger.jsonl`. `git diff --name-only` output listed their file names, nothing more.

## Tests run
```
git switch -c gate/INT-P-qa cea49cb; git rev-parse HEAD  ->  cea49cbc959b58cea67b786152b9ccee2b997daf
uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider
3441 passed, 34 skipped, 7 xfailed, 21 warnings in 889.41s (0:14:49)
uv run --extra train --extra online --extra play pytest -q -rs -p no:cacheprovider --ignore=tests/test_INTP_qa_facts.py
3441 passed, 34 skipped, 7 xfailed, 21 warnings in 858.68s (0:14:18)
uv run --extra train --extra online --extra play --extra model pytest -q tests/test_provider_sdk.py
7 passed
uv run --extra train --extra online --extra play pytest -q tests/test_INTP_qa_facts.py
4 passed in 0.12s
```
The 4 new tests were added after the first full run and excluded from the second; they were run alone. The weights-dependent test skips when the run folder `sm-run-88e9978` is absent (other machines, CI). The suite exceeds the CI 10 minute limit on this machine too.

## Not checked
- Browser (Pyodide), phone and hosted-site latency, and the hosted URL (not reachable from this task).
- The integration design (section 3.2) and the predicted existing-test edit list: nothing was tried; they are plans.
- G4 status rows (section 9), the official repository state, the course tooling and dates: Saad-only or unverifiable here.
- The pytest run with the CI extras only (no `play`): not rerun; the Tech Lead's 3 pygame failures read plausible from `tests/test_t38_rig_key.py`.
- Not re-measured: the TR-2 strength results (Gate 2's job). Spot-checked numbers only.
- `main`'s own suite size and whether CI on `main` is green for the right reason: the recent runs show `success`; not examined further.
- Hidden-information checks of the integration (for example that the AI-seat weights path never appears in a client message) belong to INT-I's QA; nothing changed in this task.

## Known limitations
- Latency probe ran while the full suite was running (labelled above).
- My scratch files went to the shared scratchpad folder; my `probe.py` replaced an earlier file of that name there, which I did not read first. It is not part of the repository.

## Unresolved findings
N1 to N5, all minor, none blocking. They are for the orchestrator to pass on or to fold into the next proposal revision.

## Requested next action
Commit to review: the head of `gate/INT-P-qa` (the receiver records the sha).
What changed: one new report and one new test file; no production code or existing test.
How to check it: re-run the commands in "Tests run"; `git diff --name-only cea49cb gate/INT-P-qa` lists exactly two paths.
What I am unsure about: whether Saad wants N2's wording fixed in the proposal (a one-line edit by the Tech Lead); the latency maximum is load-sensitive.
Touches the knowledge boundary or AI seat: no (documents and one read-only test file).

## Student decision required
Saad's section 10 decisions on the proposal stand open; QA records no decision.
