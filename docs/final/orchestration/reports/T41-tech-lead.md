---
handoff_id: HO-T41-tech-lead
task_id: T41
date: 2026-12-01 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/T41.md@daa8e48; proposals/T28-retrain.md and proposals/T28-prep-final.md@f4359c5; reports/T28-prep-tech-lead.md@f4359c5; reports/T28-prep-eval.md@7e17c13
source_branch: task/T41
source_commit: 7397817 (code and docs; this report's own commit is the branch tip)
reviewed_commit: n/a
verdict: n/a
---

# T41: tech-lead report

Status: done, with one open item for the orchestrator (an existing test that now fails and may not be edited, see Findings F1).

## Work completed
1. Branch `task/T41` from `experiment/scroll` 328a753, merged `gate/T28-prep-eval` 7e17c13: automatic, no conflicts (T28-prep touched `tools/rl/env.py`, `train.py`, `evaluation/`, tests and docs; T39 touched none of them). T40 is not in this tree.
2. #179: encoder diff of `T28-retrain.md` section 1 applied, tests first (commit 78421c6 failed 16 of 20; the encoder commit makes all pass).
3. Pre-seal fixes: `DECISIONS_IN_FORCE["D1_on_screen"]` now carries the #168 sight reading; criterion 3 rewritten as the frozen rule.
4. #182: frozen H7 decision rule in PROTOCOL.md 3.3 and `T28-retrain.md` section 7, implemented in `evaluation/h7_decision.py`, checked against an independent re-implementation over every possible result.
5. #183: cap, floor and successful-completion definitions (`T28-prep-final.md` 5.1, `RL_POLICY.md`), a read-only checker `tools/rl/completion.py`, final command, budget, rollback. #181 limitation documented.

## Paths
Changed: `agents/rl/encoder.py`, `agents/rl/policy.py`, `evaluation/suite.py`, `docs/final/RL_POLICY.md`, `docs/final/evaluation/PROTOCOL.md`, `docs/final/orchestration/proposals/T28-retrain.md`, `docs/final/orchestration/proposals/T28-prep-final.md`.
New: `evaluation/h7_decision.py`, `tools/rl/completion.py`, `tests/test_t41_encoder.py`, `tests/test_t41_h7_decision.py`, `tests/test_t41_completion.py`, `tests/test_t41_docs.py`, this report.
Not touched: `agents/rl/weights/**`, `tools/rl/train.py` (net of the merge), the learning algorithm, the opponent mix, any existing test. `git diff --name-only 7667c74..HEAD` (merge commit to tip) lists only the paths above.

## What changed (behaviour)
**Encoder (#179).** `SIGHT = 4`, `FIG_RANGE = 4` (figure `dx` is scaled by 4), `WORLD_COLS, WORLD_ROWS = 30, 6` as code constants. `rooms_seen` / `in_room` are replaced by `view_left / 29` and `view_top / 5`; still 251 features, same 9 macro slots. Figure tracks (still, no-reaction, leap) are keyed on world columns, so a scroll no longer resets them. **One deviation from the proposal's diff, which said columns:** tracks are keyed on world row as well (`view.top + row`), because the window scrolls vertically and a window-relative row would break a track the same way. Position is read only as `obs["view"]["left"]` and `obs["view"]["top"]`; `obs["room"]` is no longer read. The encoder module imports only `__future__`, `dataclasses`, `agents`.
**Old weights.** `ppo-run-1.json` is untouched. Decision: **warn, not refuse.** The existing design on this line (RL_POLICY, decision #156) is that the file still loads and runs, and about 20 existing tests run it; a refusal would break them. `policy.INVALID_FOR_ENCODER` holds its SHA-256; `load_net` emits a `UserWarning` ("not valid for this encoder") and sets `net.encoder_valid = False`. Any other file loads silently with `encoder_valid = True`.
**H7 rule (#182), frozen at the seal, numbers proposed by me:**
- Unit: 8 independent start configurations, 16 total games (each start in both seat orders, #181). Effective n is between 8 and 16; the Wilson interval is over the 16 games, which is optimistic, and the bar is a "not collapsing" bar for that reason.
- Reference: baseline-4 (path margin 1) vs itself on the same 16 games, same CLI call after the seal; its results are read from the seat the policy takes in each game.
- Score W = 1, D = 0.5, L = 0, share `s` = score / 16, Wilson 95 % over n = 16 (`evaluation.stats.wilson`).
- **FAIL**: any policy error, any aborted game, or Wilson upper bound < 0.5 (4.0 win-equivalents or fewer; upper bound 0.495 at 4.0, 0.526 at 4.5). **ACCEPT**: not FAIL, wins minus losses at least the reference's, and Wilson lower bound >= 0.25 (7.5 or more; 0.231 at 7.0, 0.255 at 7.5). **INCONCLUSIVE**: neither.
- Wording: ACCEPT does not establish statistical superiority. Strata: ground and ledge only at >= 4 starts, else "insufficient sample, no claim" with raw counts and no interval; a start is `ground` only if both rivals start on the ground floor. The pool has 3 ground cells, so a ground stratum can never reach 4.
- This replaces the T28-prep wording, which had two readings and the wrong cut-off (Gate 2 F8: fails at 4.0 or fewer, not "about 2 wins").
**Completion (#183), numbers proposed by me, fixed before the run:** cap 5,100 s (ceiling, not target); floor = at least 100 updates, at least 50,000 macro decisions, and a learning signal (mean `train_win_rate_vs_baseline` over the last 20 updates greater than over the first 20); success = integrity (stop reason `time_cap` or `max_iters`, `policy_errors` 0 in every logged update and the summary, weights exported and not `weights.failed.json`, final check passed, every logged number finite) and the floor, whether it stopped at the cap or ended normally before it. `python -m tools.rl.completion <run>` reads `summary.json`, `log.jsonl`, `config.json` and changes nothing.
**Trainer summary.** I first added `stop_reason` / `cap_reached` keys, then reverted: the existing `tests/test_gate_T17_qa.py::test_clean_run_keys_are_the_old_keys_plus_two` pins the key set exactly, and the trainer's existing `stopped` field already records which stop occurred (`time_cap`, `max_iters`, `policy_error`, `final_check_policy_error`). So `tools/rl/train.py` is unchanged by T41 and the checker reads `stopped`. This is a departure from the brief's "make the trainer's summary.json record the stop reason" in form, not in effect; say so if you want a new key and a test edit.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | #179 encoder, failing tests first, real `view` read, output a function of the observation history only | yes | 78421c6 (16 of 20 failing), then the encoder commit; `tests/test_t41_encoder.py` (20 tests: key-read spy whitelist incl. `/view/left`, `/view/top`; stripped-observation equality over 90 frames; seed independence; imports) |
| 1b | `ppo-run-1.json` and `agents/rl/weights` untouched, marked invalid | yes (warn) | `git diff --name-only` has no weights path; `test_shipped_weights_are_marked_invalid_...` |
| 2 | `DECISIONS_IN_FORCE["D1_on_screen"]` -> #168; criterion 3 statistics | yes | `tests/test_t41_docs.py`; PROTOCOL 3.3 |
| 3 | #182 frozen rule in PROTOCOL.md and `T28-retrain.md` section 7, test that the evaluator implements it exactly | yes | `tests/test_t41_h7_decision.py` (14 tests; all 153 possible W/D/L x 17 references against an independent Wilson; constants parsed from PROTOCOL.md equal the module) |
| 4 | #183 completion definitions in `T28-prep-final.md` 5 and `RL_POLICY.md`, summary records the stop reason | yes, via existing `stopped` | `tests/test_t41_completion.py` (19 tests incl. cap stop and `max_iters` stop on a zero-update run) |
| 5 | #181 limitation documented | yes | PROTOCOL 3.3; `T28-prep-final.md` 5; `T28-retrain.md` 7 |
| 6 | Final command, budget, rollback | yes | `T28-prep-final.md` section 5 (command on one line; a test pins it and the TrainConfig defaults: seed 0, 2 workers, 5,100 s, `snapshot_prob` 0.5) |

## Tests run
```
uv run --frozen --all-extras pytest -q -rfs -p no:cacheprovider      (clean committed tree, 7397817)
FAILED tests/test_frontend.py::test_tracked_images_are_the_bundle_or_nothing
FAILED tests/test_rl_encoder.py::test_encoder_reads_only_what_a_human_sees
2 failed, 2673 passed, 33 skipped, 6 xfailed, 21 warnings in 703.44s (0:11:43)
```
The 21 warnings include the new `UserWarning` raised each time an existing test loads the shipped weights. New tests: `uv run --frozen --all-extras pytest -q tests/test_t41_*.py` all pass (58 tests at the time of the last targeted run plus docs changes; included in the full run above). The first full run (before I reverted the trainer-summary keys and fixed criterion-3 wording) had 4 failures; those two extra failures were mine and are fixed.

## Findings
- **F1 [needs orchestrator or Saad]. Existing test now fails and I did not edit it.** `tests/test_rl_encoder.py::test_encoder_reads_only_what_a_human_sees` asserts the encoder reads only top-level keys in `SHOWN_TOP = {"room", "tiles", "edges", "me", "figures", "swords", "suspicion"}`. Decision #179 makes `obs["view"]` a legitimate read, so the assertion `top <= SHOWN_TOP` fails with `{'view'}`. Unavoidable for any implementation of #179. The brief says no existing-test edits. Proposed edit, old -> new, line 18: `SHOWN_TOP = {"room", "tiles", "edges", "me", "figures", "swords", "suspicion"}` -> `SHOWN_TOP = {"room", "tiles", "edges", "me", "figures", "swords", "suspicion", "view"}`. The test stays strict about hidden keys (`HIDDEN_TOP` check unchanged). `tests/test_t41_encoder.py` already holds the stricter whitelist that includes `/view/left` and `/view/top` only.
- **F2 [known, not mine]. `tests/test_frontend.py::test_tracked_images_are_the_bundle_or_nothing`** fails on `experiment/scroll` 328a753 itself (T38's evidence PNGs); T40 fixes it. I did not touch it.
- **F3 [note]. `tests/test_t28prep_encoder_view.py`** (existing, passing) still carries the docstring saying the diff "does not exist on this branch". Stale text only; its real-read counterpart is `tests/test_t41_encoder.py`.
- **F4 [note]. Existing tests that run the shipped policy now emit a `UserWarning` per load.** No test fails on it; no `filterwarnings = error` setting exists.
- **F5 [note, rule weakness]. A draws-only result (0 W, 16 D, 0 L) is ACCEPT** under the brief's example rule (wins minus losses 0 >= reference about 0; lower bound 0.28). I kept the rule as briefed and wrote the caveat into PROTOCOL 3.3: passive play is caught by criterion 4 (WAIT share, QA), not by this rule. Gate 2 and Saad may prefer a draw cap before the seal.
- No unresolved reproduced failure other than F1 and F2.

## Known limitations
- Nothing was trained, smoked, generated, sealed or run beyond the unit tests; the zero-update trainer tests in `test_t41_completion.py` call `train.train` with `total_seconds=0` or `max_iters=0` (no episode played).
- The floor numbers (100 updates, 50,000 decisions, 20-update window) and the H7 numbers (0.5, 0.25, 4 starts) are my proposals, "frozen at the seal" as the brief asks; Saad has approved the structure (#182, #183), not those numbers.
- The window-origin inputs let the policy memorise the one fixed map (disclosed in `RL_POLICY.md`; H7 claims unseen configurations on a known map only).
- The learning-signal check compares win rate against the baseline over the first and last 20 updates; a run could meet the floor and still be weak. That is by design: the floor is progress, strength is H7.
- Sword `dx` still divides by 9 (not covered by the brief).

## Unresolved findings
F1 (edit authority), F2 (T40), F5 (draw-only ACCEPT) as above.

## Requested next action
QA (Gate 1): review `task/T41`, then Gate 2 (Evaluation Specialist) because this touches the observation encoder and the evaluation criteria. Then T42 (seal). Orchestrator: decide F1.
Commit to review: the commit at the tip of `task/T41` (source_commit 7397817 holds the work; the report commit follows it)
What changed: encoder on the scrolling window (SIGHT 4, FIG_RANGE 4, world-coordinate tracks, view_left/view_top), shipped weights flagged invalid with a warning, frozen H7 decision rule and its evaluator module, completion definitions and a read-only checker, documents.
How to check it: `uv run --frozen --all-extras pytest -q tests/test_t41_*.py tests/test_rl_encoder.py tests/test_t28prep_encoder_view.py`; read PROTOCOL.md 3.3 beside `evaluation/h7_decision.py`; `python3 -m tools.rl.completion` on a synthetic run folder (see the test).
What I am unsure about: F1 edit; whether to add a draw cap (F5); whether `INVALID_FOR_ENCODER` warning should be a refusal on the experiment line; the floor numbers; world-row keyed tracks.
Touches the knowledge boundary or AI seat: yes (encoder input and what the AI seat reads; Gate 2 applies)

## Student decision required
none
