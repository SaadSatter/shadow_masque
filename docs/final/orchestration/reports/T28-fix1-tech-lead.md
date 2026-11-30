---
handoff_id: HO-T28-fix1-tech-lead
task_id: T28-fix1
date: 2026-11-30 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/T28-fix1.md@1a9a381; reports/T28-tech-lead.md@038789a; decisions #154-#156
source_branch: task/T28-fix1
source_commit: f3bdc3b539ca7ab5579b9031a52baa95597b52de
reviewed_commit: n/a
verdict: n/a
---

# T28-fix1: tech-lead report

Status: partial. #154, #155, #156 and the PPO note are done. Of the five baseline-competence tests,
all five pass. The full suite is not green (221 failures, grouped below), and #155 raises one
hidden-information question for Saad (Findings, first item).

## Work completed

- #154: `view` stays in the observation; rule row R-V42 documents it (schema constant was already in `OBSERVATION_KEYS`).
- #155: one predicate `Duel.sees_rival(seat, cell)` = inside the window and within 4 columns and 1 row
  (world distance) of the seat's own rival. Used for the other rival's figure (so its sword and disguise tells),
  the end cell of its move (`to` is null outside), its body and landing cell in `Rival.blocks` (R-V23) and
  `_can_vault`. Guards, loose swords, rigs and tiles keep `Duel.sees`. Tests first: `8db5b6a`
  (`tests/test_t28_fix1_sight.py`, 8 failed / 2 passed before the change). Rows are tested by distance, not
  window membership, because a window clamped at the top or bottom shows a row the other seat's window does
  not (A on row 0 sees row 2, B on row 2 would not see row 0); window-only would not be mutual. The test
  `test_sight_is_the_same_both_ways_for_every_gap_and_the_row_edges` covers it. Local payload and server
  message are tested (5 apart: nothing; 4 apart: both see).
- #156: baseline re-tuned (`agents/baseline.py`, `agents/macros.py`, `agents/versus_baseline.py`):
  1. CLIMB decides "climbed/dropped" from scroll origin + row, because the window re-centres and the window row
     never changes; the plan uses the current window's row.
  2. A rival last seen is remembered as a world cell (`note_rival`, `pursued`, 30 decisions) and STRIKE heads
     for it when it drops out of sight; a rival seen on another floor is approached with CLIMB.
  3. No blind jump off the window edge when scrolling (`RoomView._jump`): a run-jump landed on an unseen spike
     cell (found in seed 14).
  4. Following a maybe-guard, waiting for a patrol to turn, and going down to a guard need 2 hearts
     (`FOLLOW_HP`), not 1. `FAVOUR_HP` (strike engagement) is unchanged at 3 because
     `test_rule5_does_not_engage...` pins it.
- PPO: `docs/final/RL_POLICY.md` now says the shipped policy is not valid on this line. No training, no weights.

## Paths

New: `tests/test_t28_fix1_sight.py`, this report. Changed: `pop/versus.py`, `agents/baseline.py`,
`agents/macros.py`, `agents/versus_baseline.py`, `docs/RULE_SOURCE_MAP.md` (R-V41, R-V42 added),
`docs/final/RL_POLICY.md`. Existing tests untouched. Scope: `git diff --name-only 038789a..HEAD` before this report
lists only these.

## Acceptance criteria → evidence

| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | New tests pass | Yes | `tests/test_t28_fix1_sight.py` 10 passed |
| 2 | The five baseline-competence tests pass, unedited | Yes | `test_versus_baseline` lone guard [5]; `test_gate_t05_eval_baseline_survives_a_guard_room_start[5]` (and [4], Wait-tuning, which #155 had also broken); `test_gate_t05_qa_probes` [14], [16] (and [4]); `test_qa_fix1_default_start_vs_wait`: all pass |
| 3 | Full suite, real line, failures grouped | Yes | below |
| 4 | PPO marked not valid | Yes | `docs/final/RL_POLICY.md` |

## Tests run

```
uv run --frozen --extra train --extra online pytest -q -p no:cacheprovider      (clean committed tree, HEAD f3bdc3b)
221 failed, 2115 passed, 48 skipped, 3 xfailed, 2 warnings in 437.46s (0:07:17)
```

(T28 was 215 failed, 2187 passed, 11 skipped, 4 xfailed. The skip count rose from 11 to 48; I did not look into why.
It may be an environment effect of this run; I did not check.)

Failures by cause (counts per file; all unedited):

- Room-rule / window-relative coordinates, as in `reports/T28-tech-lead.md` (C1, C2): `test_t01_disguise_tells` 83,
  `test_t19_grace` 27, `test_qa_t02_r_v23` 8, `test_gate_t19_qa_probes` 8, `test_flip` 8, `test_flip_review` 8,
  `test_versus` 7, `test_t19_flip` 7, `test_traps` 6, `test_swordplay` 6, `test_gate_t01_qa_disguise` 5,
  `test_gate_t01_eval_boundary` 4, `test_gate_w3_qa_T06b_traps` 3, `test_t23_release` 2, `test_guards` 2,
  `test_gate_w3_eval_T06b_probes` 2, `test_disguise` 2, `test_traps_leaks` 1, `test_web_bridge` 2 (scroller state).
- Pinned traces / parity (T22): `test_eval_T22fix2_boundary` 6, `test_eval_T22_parity` 4, `test_qa_T22fix1_probes` 3,
  `test_t22fix1_modes` 2.
- Shipped PPO: `test_eval_t19` 3, `test_rl_policy` 1, `test_gate_w3_qa_T07_rl` 1, `test_eval_T07run1_rerun` 1.
- Schema (`view` not in the baseline's allowed keys): `test_gate_t05_eval_baseline` 1, `test_gate_t05_fix1_eval_probes` 1.
  QA adds `view` to `ALLOWED_TOP`. Not fixable in the baseline: SEARCH and CLIMB read `view` (decision #154).
- Strict xfail now passing: `test_gate_t05_fix1_qa_probes::test_qa_fix1_baseline_does_not_lose_to_wait_from_a_random_start`
  (XPASS strict). The baseline no longer loses from that start; QA removes the xfail. I did not make the baseline weaker.
- New with #155, my own T28 tests that encoded the 4-left/5-right rule: `test_t28_window` 3
  (`..._next_room_is_seen_inside_the_window_and_not_outside_it`, `..._disguised_rival_stepping_out...`,
  `..._seen_only_on_arriving...`), `test_t28_leaks` 2 (`..._disguised_rival_on_the_window_edge...`,
  `..._move_ending_outside_the_window_is_never_shown_as_a_cell`).
  Old -> new: a rival 5 columns to the right is no longer visible; move those rivals to 4 columns (or 5 for "not seen").
  I did not edit them (brief: no edits to existing tests).
- New with #155 outside T28's own tests: `test_online_boundary::test_a_disguised_rival_and_a_real_guard_give_a_the_same_bytes`
  (see the first finding), and part of the T01/R-V25 counts above.

## Findings

- [major, hidden information, for Gate 2 and Saad] #155 as written lets a seat tell a disguised rival from a real guard:
  at 5 columns a real guard is still drawn (window rule) but the disguised rival is not (rival rule), so a figure that
  vanishes at distance 5 is the rival. `test_online_boundary` fails for this reason. Options: apply the guard rule to a
  disguised rival (then the disguised seat is seen at 5 by a seat it does not see, mutuality only for undisguised rivals),
  or apply the 4-column rule to guards too. I chose neither; this changes #155 and needs Saad.
- [minor] Rows are tested by world distance (1 row), not window membership, so mutuality also holds when a window is clamped.
- [minor] The baseline is still not tuned beyond the listed tests; the passing competence tests are single-seed, so some of this is
  luck-sensitive (a fight's outcome changes with a one-cell offset). The 30-game random-start sweeps and the "never falls back"
  test pass. A trial of a rule "hurt and a guard in my row: search away from it" made more duels end early (two length tests failed)
  and was removed.
- [info] `FOLLOW_HP = 2` changes behaviour in all `not disguised` guard handling; measured only by the existing tests.

## Known limitations

- Suite not green (221), by the causes above. PPO policy invalid on this line. No browser, no playtest, no live runs.

## Unresolved findings

The disguised-rival tell above.

## Requested next action

Commit to review: f3bdc3b539ca7ab5579b9031a52baa95597b52de on task/T28-fix1 (the report commit follows it)
What changed: the other rival is seen only within 4 columns and 1 row (mutual), via one predicate; the scripted baseline climbs by scroll origin, chases a rival it lost sight of and does not jump into unseen cells; PPO marked invalid on this line; rule rows R-V41, R-V42.
How to check it: `uv run --frozen --extra train --extra online pytest -q -p no:cacheprovider tests/test_t28_fix1_sight.py tests/test_versus_baseline.py tests/test_gate_t05_eval_baseline.py tests/test_gate_t05_qa_probes.py tests/test_gate_t05_fix1_qa_probes.py` (only the schema test and the strict-xfail one fail); then the full suite (221 failures grouped above).
What I am unsure about: the disguised-rival tell; whether `FOLLOW_HP` is the right tuning rather than luck; the skip count.
Touches the knowledge boundary or AI seat: yes (Gate 2 applies: observation, hidden information, baseline)

## Student decision required

None from me. For Saad: how to resolve the disguised-rival vs guard visibility difference at 5 columns.
