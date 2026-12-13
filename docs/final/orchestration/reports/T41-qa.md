---
handoff_id: HO-T41-qa
task_id: T41
date: 2026-12-01 ET
from: qa
to: evaluation-specialist
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: reports/T41-tech-lead.md@1b3c44d; reports/T41-fix1-tech-lead.md@7361ec3; tasks/T41.md@4da0a61 (Gate 1 dispatch note)
source_branch: gate/T41-qa
source_commit: ac660c1
reviewed_commit: 7361ec3
verdict: ACCEPT
---

# T41: QA report (Gate 1)

Status: done.

## Work completed
Branch `gate/T41-qa` from 7361ec3 (task/T41-fix1 at 470562c plus its report). Applied exactly the two authorised test edits, wrote independent tests, read the encoder, policy, H7 and completion code against PROTOCOL.md, the proposals and decisions #184 to #186, and ran the full suite on a clean committed tree.

## Paths
- Edited (authorised, commit 1): `tests/test_rl_encoder.py` line 18, `"view"` added to `SHOWN_TOP`, `HIDDEN_TOP` unchanged (#184). `tests/test_t41_h7_decision.py`: `_expected` ACCEPT condition gets `and w >= 4`; the `(0,16,0)` and `(1,14,1)` boundary assertions are now `INCONCLUSIVE` (#185). Nothing else touched.
- New: `tests/test_t41_qa.py` (15 tests), this report.
- No production code, no `agents/rl/weights`, no training, H7/validation generation, paid call or port use.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Encoder reads position only from `obs["view"]` | yes | `agents/rl/encoder.py` lines 97, 131, 195 are the only reads (`view.left`, `view.top`); `obs["room"]` is not read (grep); `test_without_view_the_encoder_fails_instead_of_guessing_a_position` (KeyError) |
| 2 | Output depends only on the seat's own observation history | yes | `test_encoder_depends_only_on_the_seats_own_observation_history_on_a_scrolling_game`: real engine, random legal inputs on both seats, seeds 0 and 3, seats A and B; the window origin changes during the run (asserted, so not vacuous); full obs and an obs stripped to the 7 whitelisted keys give identical 251-vectors on every frame. `test_changing_every_non_whitelisted_field_...` (junk in every other key, plus seed/id/trap_owner) and `test_seed_does_not_leak_into_features` also pass. The module imports only `__future__`, `dataclasses`, `agents` |
| 3 | Old weights load with a warning, never modified | yes | `test_shipped_weights_file_is_unchanged_and_loads_with_the_warning_and_is_flagged`: sha256 equals `SHIPPED_SHA256`, file bytes equal before and after load, `UserWarning` "not valid for this encoder", `net.encoder_valid is False`. `git diff --name-only 328a753 7361ec3` lists no `agents/rl/weights` path |
| 4 | H7 rule (#185 incl. draw cap) matches PROTOCOL 3.3, proposals and code | yes | `evaluation/h7_decision.py` constants 0.5 / 0.25 / `ACCEPT_MIN_WINS = 4`; PROTOCOL.md lines 270-277 and `T28-retrain.md` line 319 say the same. `test_h7_rule_matches_an_independent_wilson_for_every_result_including_the_draw_cap`: all 153 W/D/L results x 7 reference margins against my own Wilson formula. 0W/16D/0L, 3W/10D/3L and 4W/6D/6L are INCONCLUSIVE; 4W/8D/4L is ACCEPT; any policy error or abort is FAIL; a reference over different games raises `ProtocolError` |
| 5 | Completion floor (#186) matches docs and code | yes | `tools/rl/completion.py`: 100 updates, 50,000 steps, window 20, cap 5100; T28-prep-final.md 5.1 and the final command (`--seconds 5100`). `test_completion_floor_numbers_equal_decision_186` checks each boundary (99 updates, 49,999 steps, flat win rate, `policy_error` stop are all unsuccessful; `max_iters` stop with the floor met is successful) |
| 6 | No hidden-information test weakened | yes | Existing-test diff 328a753..7361ec3 is additions only; the only edits are my two authorised ones. `HIDDEN_TOP` untouched; `test_t41_encoder.py` pins the read whitelist including `/view/left` and `/view/top` and no more |
| 7 | Scope | yes | Non-report changes since 92f84f7 are `agents/rl/{encoder,policy}.py`, `evaluation/**`, `tools/rl/{completion,env,train}.py`, docs and tests, all within the brief. `train.py` changes are the T28-prep start-set and final-check changes only; the learning algorithm and opponent mix are unchanged. No `.github/` or `ci/` change |
| 8 | Full suite, 0 failures | yes | below |

## Tests run
```
uv run --frozen --all-extras pytest -q -rfs -p no:cacheprovider    (clean committed tree, ac660c1)
2700 passed, 33 skipped, 6 xfailed, 21 warnings in 746.57s (0:12:26)
```
Targeted: `uv run --frozen --all-extras pytest -q -p no:cacheprovider tests/test_t41_qa.py` gave `15 passed`. The 33 skips are the existing "T28 line" skips of tests pinned to the old one-room trace or the old weights, plus a PIL-missing skip; I did not compare the skip list against the base.

## Findings
No blocker, major or minor findings. Notes, none reproduced as failures:
- N1 [note]. The H7 rule's `ACCEPT_MIN_WINS = 4` lives in code and prose only, not in the parsed `H7_*` constants block of PROTOCOL.md, so a doc edit changing the 4 would not trip the constants test; `test_t41_fix1_draw_cap.py` and my tests pin the code value. Low risk.
- N2 [note]. `test_t28prep_encoder_view.py` still has the stale docstring (the Tech Lead's F3). (In `test_t41_h7_decision.py` I also changed the trailing comment on the `(0,16,0)` assertion, on the same line as the authorised edit.)
- N3 [note, design, for Gate 2]. The encoder takes `view_left` / `view_top` as inputs, so the policy can memorise the one fixed map (disclosed in RL_POLICY.md). The Wilson interval over 16 games is optimistic (effective n 8 to 16); the rule is a "not collapsing" bar and the wording says so.

## Known limitations
Not checked: browser/Playwright smoke (this task changes no web code); no trained policy exists on the new encoder, so nothing about play quality, the WAIT-share criterion 4 or a real H7 run could be checked; the 4-win floor and the floor numbers are Saad's approved values (#185, #186), not tested for suitability. Mutation testing of the encoder was done by reasoning (the stripped-observation test omits `room`, so any `obs["room"]` read raises), not by editing production code.

## Unresolved findings
none.

## Requested next action
Evaluation Specialist (Gate 2): review the encoder change and the frozen H7 and completion rules at `gate/T41-qa` (source_commit ac660c1, reviewed code 7361ec3). Orchestrator: Gate 3, then T42 (seal).
Touches the knowledge boundary or AI seat: yes (encoder input), so Gate 2 applies.

## Student decision required
none
