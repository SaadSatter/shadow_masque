---
handoff_id: HO-M4-FA-qa
task_id: M4-FA
date: 2026-12-03 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/M4-FA-ml-agent.md@1ff9277; docs/final/orchestration/tasks/M4-FA-qa.md@37bd36b
source_branch: gate/M4-FA-qa
source_commit: see branch head (tests + this report)
reviewed_commit: 1ff9277e0fe60f76af4898a4127347654c9d4402
verdict: ACCEPT WITH NOTES
---

# M4-FA Gate 1: QA report

Verdict: **ACCEPT WITH NOTES**. No blocker or major. One minor finding (QA-M4FA-1), reproduced, held as strict xfail. Gate 2 (Evaluation Specialist) is still due: the inference path (`agents/rl/policy.py`) is touched.

## Acceptance criteria -> evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Option F gap list matches cited file:lines | yes | Spot-read at 1ff9277: `diagnostics.py` `cell` (stalemates/aborts/time_up_after_sight/no_rival_sight_time_up), `aggregate` (by_opponent, by_group, by_seat, by_slot, by_opponent_group), `duplicate_label` all exist as described. Line numbers in the report refer to the base and are approximate (aggregate/cell shifted by the appended function only at the file end, so they hold). G1 (no like-for-like view) is real; G2/G3 are correctly left to M5. |
| 2 | `paired_table`: no pooling, unmatched listed | yes | Code read; `test_paired_table_hand_counted_no_pooling_and_empty_inputs` (hand counts, aborts vs stalemates split, keys exactly matched/greedy_only/sampled_only/note, empty inputs). |
| 3 | Greedy byte-identical with sampler off | yes | Independent re-derivation: a script of my own (random-init net seed 5, arena A, seed 1, 900 frames) run on a `git archive` of 0fef4a5 and on 1ff9277 gives the same snapshot `77ce82d5...ef59`, 150 decisions, and trace hash `f084eb6bd32e...0aaf` on both, equal to the pinned golden. Diff of `policy.py`: with `sampler=None` the call is the original `net.act(x, mask)`. |
| 4 | Seed encoding fixed-width, length-prefixed | yes | My own re-derivation of the key matches `derive_seed` on 5 triples incl. 0, 2^64-1, empty and non-ASCII seat; T6 pair (1,"A",23)/(12,"A",3) differ; seat absorbing index bytes differs. Existing 130x4x130 collision test passes. |
| 5 | Legal-action masking | yes | 300 seeds, mask every third slot, never draws a masked slot; plus the ML tests. |
| 6 | Same-seed replay, seat-stream independence | yes | Existing duel replay tests pass; stateless-in-index replay (forward vs reverse) identical; seat is in the key; global `random` untouched. |
| 7 | Labelled WAIT fallback per seat | yes | `fallback_events` carry source/seat/macro/reason; 3 failures counted 3; PolicyMacro path tested by ML test (seat B). |
| 8 | Latency via injected clock only | yes | Source imports no `time`; no clock gives `latency_s None`; clock never changes choices (existing test). A raising clock under `act_safe` is a counted fallback. |
| 9 | No edit to train.py, env.py, weights, observation/action contracts, shipped defaults | yes | `git diff --name-only 0fef4a5 1ff9277`: `agents/rl/policy.py`, `agents/rl/sampling.py`, `tools/rl/diagnostics.py`, `tests/test_M4FA_sampler.py`, the ML report. No weights, train.py, env.py, `pop/` or CI file. `make_rl_rival(..., sampling=None)` and `PolicyMacro(sampler=None)` default off; no env var or flag. |
| 10 | No training / H7 | yes | None run by me; synthetic nets only. |

## Findings
- **QA-M4FA-1 [minor, reproduced]** `agents/rl/sampling.py` `masked_probs`/`sample_index` — a NaN or inf logit makes every probability NaN; `u < acc` is never true, so `sample_index` silently returns `allowed[-1]` and no fallback is recorded. Repro: `tests/test_M4FA_qa.py::test_non_finite_logits_are_a_labelled_fallback_not_a_silent_pick` (strict xfail, reason QA-M4FA-1). Expected: refuse non-finite logits and answer with a labelled WAIT fallback; actual: a plausible-looking pick. Experimental, off by default, and shipped weights are finite, so not blocking. Suggested fix: raise on non-finite logits among allowed slots in `sample_index`.
- **Note (unverified concern, minor)** after a failed decision the index does not advance, so the next decision reuses the same derived seed. Deterministic, so harmless; stated for the Evaluation Specialist.
- **Note** the handoff header names `source_commit: f5831eb` (code) while the brief and this review use `1ff9277` (report commit); the code is identical, only the report differs.
- ML-reported minors (cross-platform `math.exp`, web path untested) are accepted as stated; not re-tested.

## Tests
Added `tests/test_M4FA_qa.py` (independent key derivation, replay from any index, mask over many seeds, global random, fallback labels, reset, raising clock, bad temperatures, tiny-temperature stability, hand-counted `paired_table`).
```
uv run --all-extras pytest -q tests/test_M4FA_qa.py tests/test_M4FA_sampler.py tests/test_rl_policy.py tests/test_rl_fix1_errors.py tests/test_M3_diagnostics.py tests/test_M3F_followups.py tests/test_rl_run1_shipped.py
81 passed, 2 xfailed, 2 warnings in 14.30s   (load average 4.4 at start)
```
Result shown is after marking QA-M4FA-1 strict xfail (before: 2 failed, 81 passed).

## Not checked
Full suite (orchestrator holds the slot). Cross-platform float reproducibility. Web/server path. Any sampled-vs-greedy performance (no run permitted). The `paired_table` is not wired into `train.py` (G2, M5).
