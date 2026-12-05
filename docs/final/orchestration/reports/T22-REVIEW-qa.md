---
handoff_id: HO-T22-REVIEW-qa
task_id: T22-REVIEW
date: 2026-12-05 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/INT-I-evaluation-specialist.md@c604be6 (experiment/scroll)
source_branch: gate/T22-REVIEW
reviewed_commit: c604be6
source_commit: see the commit that adds this file
verdict: ACCEPT WITH NOTES (read-only analysis; recommendation, not a decision)
---

# T22-REVIEW: the five PINNED_T22 tests (decision #225)

Status: done. Read-only: no existing test or `tests/conftest.py` edited, no production file touched, no new test
committed. Scratch plugins live in the scratchpad (outside the repo). Targeted tests only, no full suite.

## 1. Headline

- The five tests are **15 parametrised cases** (2 + 2 + 6 + 3 + 2). All five share one purpose: **the rival the
  game plays equals the rival evaluation measures** (game seat hook == `VersusRunner`), plus one root-cause test
  for the WAIT bug.
- That invariant **still matters** on the scroll line (it is the E-chain "what we evaluated is what players face").
- They fail today for a **fixture reason, not a product reason**: each test builds the runner side from the legacy
  `policy.SHIPPED_*` (ppo-run-1) while the game side (`modes.make_seat_rival("ai")`) now loads TR-2 (`RIVAL_*`).
  The two sides are different policies.
- Verified read-only: pointing `SHIPPED_*` at `RIVAL_*` (monkeypatch in a scratch plugin) makes **13 of 15 pass
  unchanged**, at the same 720 frames and the same seeds. The other 2 (`test_cause_is_wait_mapped_to_no_input[0,3]`)
  fail for a documented, understood reason (section 3, test 1).
- Recommendation: **re-scope four of the five to TR-2; re-scope-or-retire the fifth** (the WAIT root-cause test).
  Do not retire any of them without the replacement, because INT-I's tests do not cover seed breadth (section 4).

## 2. Evidence (commands, real results)

```
# A: un-skip only, legacy fixtures (scratch plugin unskip_plug removes the "T28 line" skip markers)
PYTHONPATH=<scratchpad>/p uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider -p unskip_plug \
  tests/test_eval_T22_parity.py \
  tests/test_eval_T22fix2_boundary.py::test_game_hook_equals_runner_after_the_merge \
  tests/test_qa_T22fix1_probes.py::test_game_path_matches_runner_path_on_other_seeds \
  tests/test_t22fix1_modes.py::test_game_path_equals_runner_path_for_the_shipped_rival_wait_included
-> 15 failed, 15 warnings in 1.24s     (reproduces INT-I N2)

# B: same, plus autouse fixture monkeypatching policy.SHIPPED_WEIGHTS/SHA256 := RIVAL_WEIGHTS/SHA256 (tr2_plug)
-> 2 failed, 13 passed in 1.19s
   FAILED test_eval_T22_parity.py::test_cause_is_wait_mapped_to_no_input[0]  and  [3]   (only these)
```

Cause of A (reproduced, seed 0 and 3): runner on ppo-run-1 ends at frame 369, the hook (TR-2) at 357; legacy
forwarding variant at 315. Different policies on the two sides.

Cause of the two B failures (reproduced, `probe2.py`, seeds 0 and 3, TR-2 both sides): the test's
`_game_forwarding_wait` submits WAIT-forwarding to a seat even when it has **no legal action**, so it is no longer
equal to the runner (12 empty-legal decision ticks seen at 720 frames; with the seat skipped when `legal == ()`
the same loop equals the runner's final snapshot: `skip_empty True equal True`, both seeds). That empty-legal skip
is exactly the INT-I hunk (the runner's own `asking` rule, now also in `ModeRival`). So the old "cause" statement
(WAIT mapped to no input is the single cause) is true for the WAIT fix, but a second cause (empty-legal skip) now
sits in the same comparison, and the test's helper does not model it.

## 3. Per test

Origin for all five: git log of the four files shows T22 Gate 2 (`13fd62e`, 2026-11-25), T22-fix1
(`c3d41ec`/`e494c7a`/`60d9141`/`cd6f7fc`), T22-fix2 (`3cbffa0`, `e142f51`), and `b980773` (INT-I, 2026-12-05, the
proposed skip/relabel edits awaiting Saad). Briefs/reports: `tasks/T22.md`, `reports/T22-evaluation-specialist.md`
(EVAL-T22-1), `T22-fix1-evaluation-specialist.md`, `T22-fix2-evaluation-specialist.md`. Decisions cited by the skip
reason: #111, #156, #159 (scroll line, shipped PPO not valid there; those are why the reason text says "pinned T22
trace"). The reason text in `conftest.py` ("in 720 frames ... runner skips a seat with no legal input and the game
path submits and is refused") describes the pre-INT-I divergence; INT-I removed that divergence for TR-2 (the
hunk), so the text is now stale as well as incomplete: the skip persists because of the legacy-weights fixture.

### Test 1. `tests/test_eval_T22_parity.py::test_cause_is_wait_mapped_to_no_input` (seeds 0, 3)
- Original purpose: T22 Gate 2 root-cause proof of EVAL-T22-1 (major): the game dropped `WAIT` (returned `None`)
  while the evaluated runner submits it (`step(seat,"WAIT")`). Forwarding WAIT on the game's cadence reproduces the
  runner exactly, so WAIT mapping is the single cause. Written as a diagnostic, passed at T22.
- Invariant: none still needed as a regression guard on its own; the fix is guarded by
  `test_t22fix1_modes.py::test_a_wait_answer_is_submitted_on_the_decision_tick_and_none_between`, `::test_a_wait_the_policy_chose_is_not_a_fallback`,
  `::test_a_server_trace_with_wait_inputs_replays_to_the_same_snapshot` (all unskipped, controller-independent) and
  by the parity tests below (which assert `any(a == "WAIT")`, so a regression to "drop WAIT" fails them).
- Why skipped: legacy weights on the runner side (A), and, even with TR-2 on both sides, the helper
  `_game_forwarding_wait` does not skip empty-legal seats (B), so it does not equal the runner.
- Still relevant? As a *diagnostic of a closed defect*: no. As a guard: already covered.
- Existing coverage: the three `t22fix1_modes` tests above, plus parity tests 2 to 5 (WAIT anti-vacuity).
- Proposal: **retire with coverage named** (preferred) or re-scope. If kept, re-scope as
  `test_cause_is_wait_mapped_to_no_input_tr2`: same file, `RIVAL_*` on the runner side, and in
  `_game_forwarding_wait` add `if not legal: continue` before `ep.step` (verified in `probe2.py` to equal the
  runner on seeds 0 and 3). That keeps the WAIT-vs-no-input isolation but is a near-duplicate of the parity tests, so
  value is low. Needs Saad's word to retire (#225); the retirement is a weakening only in appearance because the
  WAIT regression is guarded elsewhere.

### Test 2. `tests/test_eval_T22_parity.py::test_game_path_matches_runner_path_for_the_shipped_rival` (seeds 0, 3)
- Original purpose: T22 Gate 2; after T22-fix1 (`60d9141`) made WAIT-inclusive: the pygame/page/server seat hook
  gives the same inputs (WAIT filtered from both lists) and the same whole final snapshot as `VersusRunner`, vs the
  scripted baseline in A, 720 frames, with `policy_errors == 0`, no fallbacks, and `any(WAIT)` anti-vacuity.
- Invariant: **game == evaluation** for the shipped rival (EVAL-T22-1 closed). Still matters, with TR-2 as the
  shipped rival.
- Why skipped: runner side loads `SHIPPED_*` (ppo-run-1), game side TR-2.
- Existing coverage: `test_int_i_pin.py::test_game_path_matches_runner_path_for_the_tr2_rival` (seed 0, 720 frames,
  arena_episode) and the INT-I matrix (4 starts x 2 seats, 3600 frames, `arena.situation("A")`). Seed 3 on
  `arena_episode` and the `any(WAIT)` anti-vacuity are not covered there.
- Proposal: **re-scope to TR-2** (smallest change). Same file, same names or `_tr2` suffix: `_runner` uses
  `policy.RIVAL_WEIGHTS, policy.RIVAL_SHA256`; assertions unchanged. Verified read-only: passes (seeds 0, 3).
  Update the docstring "shipped PPO rival" to "TR-2 (RIVAL_*)".

### Test 3. `tests/test_eval_T22fix2_boundary.py::test_game_hook_equals_runner_after_the_merge` (seeds 0, 1, 2, 5, 7, 11)
- Original purpose: T22-fix2 Gate 2 (criterion 4): after merging T20 telemetry into the T22 modes, hook == runner on
  six seeds, 720 frames, 0 fallbacks, 0 policy errors (the chain runner == hook == server `Match`; the hook == server
  half, `test_server_match_equals_game_hook_with_telemetry_on`, is not skipped and runs TR-2).
- Invariant: seed breadth of game == evaluation; with the server test it closes the transitive chain runner == server.
- Why skipped: `_hook_and_runner` builds the runner from `SHIPPED_*`.
- Existing coverage: seed 0 only (pin test); the matrix uses other starts. Seeds 1, 2, 5, 7, 11 on `arena_episode` are
  not covered by any unskipped test, and note that the unskipped server test already compares server == hook for TR-2
  on the same six seeds, so the runner half is the missing link.
- Proposal: **re-scope to TR-2.** Edit `_hook_and_runner` (one line: `RIVAL_*`). Verified read-only: 6 of 6 pass.

### Test 4. `tests/test_qa_T22fix1_probes.py::test_game_path_matches_runner_path_on_other_seeds` (seeds 1, 2, 5)
- Original purpose: QA T22-fix1 probe: the T22 parity test is not a two-seed coincidence; same comparison on other
  seeds (also the independent QA check of EVAL-T22-1).
- Invariant: seed breadth of game == runner (overlaps Test 3 on seeds 1, 2, 5).
- Why skipped: it imports `_runner` and `_game` from `tests/test_eval_T22_parity.py`, so it inherits that file's
  legacy fixture. Re-scoping Test 2's `_runner` fixes this one with no edit to this file.
- Proposal: **re-scope to TR-2 through the shared `_runner` (no edit here)**; or retire as redundant with Test 3 once
  Test 3 is re-scoped (same seeds 1, 2, 5, same assertion strength minus the snapshot-vs-hook split). Prefer keeping:
  it is QA's independent probe and costs under a second. Verified read-only: 3 of 3 pass.

### Test 5. `tests/test_t22fix1_modes.py::test_game_path_equals_runner_path_for_the_shipped_rival_wait_included` (seeds 0, 3)
- Original purpose: T22-fix1 (Tech Lead): the same comparison with the game now submitting WAIT, written test-first
  and kept as the regression for the fix (assert `any(WAIT)`; full snapshot equality; no fallbacks).
- Invariant: same as Test 2 (a duplicate by design: Tech Lead's and the Evaluation Specialist's own copies).
- Why skipped: imports `_runner`/`_game` from the T22 parity file (legacy fixture, as Test 4).
- Proposal: **re-scope to TR-2 through the shared `_runner`**; or retire as an exact duplicate of Test 2 once Test 2
  is re-scoped (same seeds, same assertions). The duplicate is harmless; retire only if Saad wants fewer tests.
  Verified read-only: 2 of 2 pass.

## 4. What is lost if all five stay skipped

Unskipped TR-2 coverage of game == runner is: seed 0 at 720 frames on `arena_episode` (pin), and four starts x two
seats at 3600 frames on `TUNING_STARTS` (INT-I matrix, seat under test is the rival, baseline opposite). Not
covered: `arena_episode` seeds 1, 2, 3, 5, 7, 11 (the varied-start axis T22 used), and the explicit
`any(WAIT)` anti-vacuity in a parity test. That is a real, if modest, gap. The INT-I matrix covers seat swap, which
the T22 five do not, so the two sets are complementary, not duplicates.

## 5. Proposed minimal replacement (outline; not written, as the brief asks for analysis only)

One edit would revive 13 of 15 cases: in `tests/test_eval_T22_parity.py::_runner` and
`tests/test_eval_T22fix2_boundary.py::_hook_and_runner`, use `policy.RIVAL_WEIGHTS, policy.RIVAL_SHA256`; update the
module docstrings; remove the five `conftest.py` SKIPS entries (and `PINNED_T22`); relabel the tests with `_tr2` if
Saad wants the name to say so. For `test_cause_is_wait_mapped_to_no_input`: either retire (coverage named in Test 1)
or add `if not legal: continue` in `_game_forwarding_wait`. If Saad prefers not to touch the old files (they are
"existing tests"), the same cases go into a new file `tests/test_t22_tr2_parity.py` (parametrised seeds
0,1,2,3,5,7,11 x `{hook == runner snapshot, WAIT anti-vacuity, 0 fallbacks, 0 policy errors}`, TR-2 both sides) and
the old five stay skipped with an updated reason: "legacy SHIPPED_* fixture; superseded by tests/test_t22_tr2_parity.py".
In either case the skip reason in `tests/conftest.py` should be corrected now: it still says the cause is the missing
input divergence, which INT-I fixed.

Option table for Saad (#225, needs his word):

| Test | Keep skipped (new reason) | Re-scope to TR-2 | Retire |
| --- | --- | --- | --- |
| 1 cause_is_wait (x2) | acceptable | works only with an extra `skip empty` line | recommended, coverage = t22fix1_modes WAIT tests + parity tests |
| 2 parity (x2) | no | **recommended** (one line) | no, loses seeds and WAIT anti-vacuity |
| 3 boundary hook==runner (x6) | no | **recommended** (one line) | no, loses 5 seeds and the runner half of the chain |
| 4 QA probes (x3) | no | recommended (via Test 2 fixture) | possible after 3 is re-scoped |
| 5 modes (x2) | no | recommended (via Test 2 fixture) | possible after 2 is re-scoped |

## Acceptance criteria -> evidence

| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Per test: original purpose (git log, briefs, decisions) | yes | section 3, with commits and reports named |
| 2 | Invariant, why skipped, relevance on the scroll line with TR-2 | yes | sections 1 to 3 |
| 3 | Existing coverage (INT-I pin/parity, eval matrix) named | yes | section 3 and 4 |
| 4 | Proposed replacement outline per test with options | yes | sections 3 and 5 |
| 5 | No existing test or conftest edited; read-only runs via scratch plugin | yes | `git status` clean except this report; plugins in the scratchpad |

## Not checked
No full suite; no change to any skip; the other four skips in `SKIPS` (`SHIPPED_PPO`: test_eval_t19 x3, test_eval_T07run1_rerun)
were out of scope. Did not run the TR-2 variants at 3600 frames for the T22 seeds (the INT-I matrix covers 3600 on
other starts). The load average was not recorded; all runs were about 1 s.

## Student decision required
Yes (#225): whether to re-scope, keep skipped with a new reason, or retire each of the five. Not decided here.
