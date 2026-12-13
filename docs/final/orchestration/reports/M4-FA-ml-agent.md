---
handoff_id: HO-M4-FA-ml-agent
task_id: M4-FA
date: 2026-12-03 ET
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/M4-FA.md@059e008; docs/final/orchestration/proposals/M4-decision-table.md@2ab4081; docs/final/orchestration/reports/M4-T-eval.md@608d4cd (T6, T7); docs/final/orchestration/reports/M3-F-eval.md@37ea1fb; DECISIONS-2026-11-28.md #203
source_branch: ml/M4-FA
source_commit: f5831eb
reviewed_commit: n/a
verdict: n/a
---

# M4-FA: ml-agent report

Status: done. Base `experiment/scroll` at `0fef4a5`. No training, no optimiser step, no experiment run, no H7, nothing under `evaluation/heldout/**`, no weights, reward, observation, action or contract change. `tools/rl/train.py` and `tools/rl/env.py` untouched.

## Work completed
1. Option F: checked each requirement against M3/M3-F (table below) and filled the one gap that fits outside the files M5 owns.
2. Option A: a seeded sampler, off by default, as new `agents/rl/sampling.py` plus a minimal hook in `agents/rl/policy.py`. With `sampler=None` the code path is the original `Net.act` call. Proof: a greedy duel trace hash recorded on the unmodified base (`f084eb6b...`, random-init net seed 5, arena A, seed 1, 900 frames) is pinned in a test and still matches.
3. T6 and T7 from M4-T-eval are both built in.

## Option F: requirement by requirement (M4 table row 1)
| Requirement (decision table row F) | Already satisfied? | Where |
| --- | --- | --- |
| Greedy logging per opponent and pair group | Yes | `tools/rl/diagnostics.py:192-205` (`aggregate`: `by_opponent`, `by_group`, `by_opponent_group`, `by_seat`, `by_slot`); `train.py:308-310` (`greedy_eval`) |
| Wider greedy check across pairs | Yes | `train.py:311-319` (`broad_greedy_eval`, `by_pair`, `by_pair_slot`); default `broad_eval_every = 0` at `train.py:64`, flag at `train.py:387` (#203: enabled in the training command, not by default) |
| Sampled logging per opponent and pair group | Yes, but over a different set | `train.py:306` `stochastic_train` = the training rollouts over the full opponent mix |
| Stall visible vs loss (stalemate = `draw:time_up`, aborts apart) | Yes | `diagnostics.py:157-160` (`stalemates`, `aborts`, `time_up_after_sight`, `no_rival_sight_time_up`) |
| E1-1 duplicate label | Yes | `diagnostics.py:208` (`duplicate_label`) |
| Overhead measured | Yes (M3-F-eval, estimated 3 to 10 %) | `reports/M3-F-eval.md@37ea1fb` |
| `max_iters=0` call and synthetic-episode-list test | Yes | `tests/test_M3_diagnostics.py:147`, M3F tests |

**Gaps (what F still lacked):**
- **G1. Greedy and sampled are not like-for-like in the log.** The sampled block is the training mix (all opponents, 16 pairs, both seats); the greedy block is the baseline only on a fixed combo set (8 episodes per update, 64 in the broad pass). Nothing puts both side by side on the same `opponent|group` conditions (M4-E E2 caveat). **Filled:** `diagnostics.paired_table(greedy_recs, sampled_recs)` returns separate greedy and sampled cells for conditions present in both, lists the unmatched ones (`greedy_only`, `sampled_only`), and has no pooled row. It is a pure function, not yet called from the training loop.
- **G2. Not wired into the log row.** Calling `paired_table` inside the update loop needs an edit to `tools/rl/train.py`, which this brief forbids (M5 owns it). **Handed to M5 / orchestrator**: one call next to `train.py:317`, e.g. `extra["diag"]["paired"] = diag.paired_table(grecs_or_brecs, sampled_records)`. Note the sampled side of a like-for-like pair needs sampled games on the same fixed combos, which the loop does not run; running them costs updates-time and is a methodology choice for Saad, so I did not add it.
- **G3. No sampled-vs-greedy per-seat latency or fallback counters in the log.** Provided at inference by the new sampler (`stats()`); not logged by the trainer.

## Option A: design (experimental, off by default)
- `agents/rl/sampling.py`, stdlib only (no `time`, no `numpy`, no `hash()`, no global `random`; test asserts this).
- Key (T6 fix): `b"shadow-masque/sample/v1" | episode_seed (8 B big-endian) | len(seat) (1 B) | seat | decision_index (8 B)`. Fixed width and length prefix, so the T6 pair (seed 1, index 23) vs (seed 12, index 3) differ; a test checks 130 x 4 x 130 triples for collisions. Out-of-range, negative, bool, float and non-str fields are refused.
- Seed = first 8 bytes of sha256 as big-endian int; one `random.Random(seed).random()` per decision, inverse CDF in fixed slot order over the masked-in macros only (masked probability exactly 0.0). All-masked returns WAIT. Stateless in the decision index; the seat is part of the key, so one seat's draws never shift the other's.
- Decision index = the seat's own completed decisions in the episode; `reset(episode_seed)` zeroes it (`PolicyMacro.reset` forwards the seed).
- T7: a sampler or policy error becomes `WAIT`, recorded as `{"source": "fallback", "seat", "macro": "WAIT", "decision", "reason"}` in `fallback_events` and counted in `stats()["fallbacks"]` per seat (the sampler is per seat). `PolicyMacro.errors` keeps counting as before. Latency per decision is measured only through an injected `clock`; with none, `latency_s` is `None`. A test shows the clock never changes a choice. The runner's own `source: "fallback"` accounting is unchanged.
- Hook: `PolicyMacro(net, ..., sampler=None)`; `make_rl_rival(..., sampling=None)`. Greedy `Net.act` is untouched.
- No env var, CLI flag or default turns it on; nothing ships it (#202 D5: sampled is not deployable).

## Paths
New: `agents/rl/sampling.py`, `tests/test_M4FA_sampler.py`, this report. Changed: `agents/rl/policy.py` (hook, +12/-5), `tools/rl/diagnostics.py` (+`paired_table`, appended).

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | F gap list with file:line | yes | table above |
| 2 | Greedy byte-identical when off | yes | `test_greedy_default_is_byte_identical_to_the_base_trace` (golden hash taken on `0fef4a5` before the edit); existing policy/shipped tests pass |
| 3 | Separator-safe seed encoding, sha256, stdlib only | yes | `test_seed_encoding_has_no_concatenation_collisions`, `test_encoding_is_fixed_width_*`, `test_derived_seed_is_the_same_in_a_fresh_process` (two PYTHONHASHSEED values) |
| 4 | Legal-action masking preserved | yes | masked-zero, masked-change-no-effect, all-masked WAIT tests |
| 5 | Same seed + same actions = identical trace | yes | repeat-run test; replay-without-policy test (recorded macros fed to a net-free policy reproduce the final snapshot hash); other seeds differ |
| 6 | WAIT fallback labelled and counted per seat; latency measured | yes | two fallback tests, latency test (injected clock) |
| 7 | Reporting separate from greedy | yes | `stats()["mode"] == "sampled"`; `paired_table` has no pooled row |
| 8 | No experiment, no checkpoint | yes | synthetic random-init net only |

## Tests run
```
uv run --frozen --all-extras pytest -q tests/test_M4FA_sampler.py
20 passed in 1.05s
uv run --frozen --all-extras pytest -q tests/test_rl_policy.py tests/test_rl_fix1_errors.py tests/test_M3_diagnostics.py tests/test_M3F_followups.py tests/test_rl_run1_shipped.py
39 passed, 2 warnings in 14.01s
```
Full suite not run (brief: targeted tests only).

## Findings
- [minor] Sampling is reproducible on one Python build and platform only: `math.exp` equality across platforms is not guaranteed (M4-T 3.5). Not tested across platforms or the numpy path (the sampler has no numpy path).
- [minor] Replay test covers the pure-Python inference path only; web/server reproduction is untested and out of scope.
- [cosmetic] A `reset` with a seed outside 0..2^64-1 raises; runner seeds are non-negative ints, so this is not reachable today.
- Latency numbers: none measured by me; the hook exists, nothing is claimed.

## Known limitations
Experimental diagnostic only. No temperature is chosen or recommended; no performance claim. Any run needs the M4-T section 3 protocol, a scroll-line checkpoint and a separate approval.

## Unresolved findings
G2 (wiring `paired_table` into the log) waits on M5's ownership of `train.py`.

## Requested next action
QA on `ml/M4-FA@f5831eb`; Evaluation Specialist Gate 2 (inference path touched). Orchestrator: route G2 to M5.

## Student decision required
none
