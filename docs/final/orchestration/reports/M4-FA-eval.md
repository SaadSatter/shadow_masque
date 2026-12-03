---
handoff_id: HO-M4-FA-eval
task_id: M4-FA
date: 2026-12-03 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/M4-FA-eval.md@22911a6; reports/M4-FA-ml-agent.md@1ff9277; reports/M4-FA-qa.md@242ad54; reports/M4-FA-c1-bug-fix.md@ac53813; reports/M4-FA-c1-qa.md@d559ca6; reports/M4-T-eval.md@608d4cd (T6, T7)
source_branch: gate/M4-FA-eval
source_commit: d559ca6
reviewed_commit: d559ca6
verdict: ACCEPT WITH NOTES
scope: Gate 2 of the M4-FA seeded sampler (Option A) and Option F gap list against #203. Read, targeted tests and one probe only.
next_action: Orchestrator Gate 3; route EVAL-M4FA-1 to Bug Fix now or hold until a sampled experiment is approved; carry G2 to M5.
student_decision_required: no
---

# M4-FA: Evaluation Specialist report (Gate 2)

Status: done. Verdict **ACCEPT WITH NOTES**. No blocker or major. One minor defect reproduced (EVAL-M4FA-1). No experiment, training, H7, or held-out read.

## Environment, observation and action boundary
Unchanged. The diff `0fef4a5..d559ca6` for `agents/rl/policy.py` only adds an optional `sampler`; encoder, `macro_mask`, observation and env are untouched. The sampler receives `(net, x, mask)` only: the encoded own-seat features and the seat's own mask. Its key uses the episode seed, the seat label and a decision count; none of these is fed to the net as a feature, so no hidden information reaches the policy. Masked-out slots get exactly 0.0 probability, so sampling cannot choose an illegal macro.

## Baseline fairness
Not touched. Greedy-vs-sampled compares the same net under two inference modes with the same observation and macro affordances.

## Reward and training method
Not touched. No `train.py` or `env.py` change (QA's `git diff --name-only` agrees). The only `sampling` hit in `train.py` is the existing, unrelated `validate_sampling`.

## Checkpoint reproducibility
No scroll-line checkpoint exists, none was created or loaded. Shipped weights and the `load_net` SHA check are untouched.

## Train and held-out separation
No `evaluation/heldout/**` read or edited. `paired_table` is a pure function over records.

## Assessment against #203

| Item | Verdict | Evidence |
| --- | --- | --- |
| Greedy remains default; shipped inference unchanged | Met | `sampler=None` calls the original `self.net.act(x, mask)`; `make_rl_rival(sampling=None)`; no env var or flag enables sampling. Golden greedy trace hash `f084eb6b...` was taken on the base by ML and re-derived independently by QA on both commits; golden tests pass here. |
| Reproducible seed derivation | Met | Fixed-width, length-prefixed key, sha256, one `random.Random` per decision, stdlib only. T6 fixed (seed 1/index 23 vs seed 12/index 3 differ; 130x4x130 collision test; two PYTHONHASHSEED runs). |
| Same-seed replay | Met on one platform | Repeat-run, replay-without-policy and forward/reverse stateless replays pass. |
| Legal-action masking | Met | Masked probability exactly 0.0, tested over 300 seeds; all-masked gives WAIT. |
| Separate greedy and sampled reporting | Met in design | `stats()["mode"] == "sampled"`; `paired_table` returns separate `greedy` and `sampled` cells, lists `greedy_only` and `sampled_only`, no pooled row. Not yet wired into the log (G2). |
| Fallback labelling (T7) | Met, with EVAL-M4FA-1 | Errors become WAIT with `source: fallback`, seat, decision and reason, counted per seat. NaN, +inf and all -inf logits refuse (c1 fix, QA accepted). One path still escapes silently (below). Latency only via an injected clock; none measured, none claimed. |
| Supports a later matched, pre-fixed dev experiment | Supported, with preconditions | Stateless per-decision seeds allow exact replay of any sampled game; seats are independent; sampled results are tagged. Preconditions: a scroll-line checkpoint; a temperature fixed in the brief and sane; sampled games run on the same fixed combos as the greedy ones (the training loop's sampled rollouts are a different mix, so like-for-like sampled data does not exist yet, G2 note); the M4-T section 3 protocol. These are methodology choices for Saad, not defects. |

## Carried notes
1. **Decision index does not advance after a failure.** Confirmed: `self.decisions += 1` in `SeededSampler.act` follows the draw. The next decision reuses the failed decision's derived seed, so a fallback decision and its successor share one uniform draw. Deterministic, so replay stays exact; the statistical effect is negligible for rare events. Accept as a documented limitation.
2. **Overflow at tiny temperature: reproduced, see EVAL-M4FA-1.**
3. **Single-platform float reproducibility.** `math.exp` and division are not guaranteed bit-identical across platforms or Python builds, so a last-bit difference could change a draw near a CDF boundary. Not tested across platforms; web path untested. Fine for same-build replay and a one-machine dev experiment. A published sampled replay must record the Python version and platform. Accept as a limitation.

## Option F gap list adequacy
Adequate. G1 (no like-for-like view) is real and filled by `paired_table` (hand-counted test, no pooling, unmatched listed). G2 (wire into `train.py`) is correctly left to M5. G3 (per-seat latency and fallback counters in the log) is correctly deferred. Extra caveat for G2: the greedy side is 8 games per update (64 broad), so cells will be small; the log should show n per cell, and nothing may be concluded from a single dev seed (the E1-1 duplicate label covers repeats).

## Findings
- **EVAL-M4FA-1 [minor, reproduced]** `agents/rl/sampling.py` `masked_probs`, the `top = max(...) / temperature` line. Finite logits divided by a tiny temperature overflow to inf; then `logit/T - top` is inf - inf = NaN, every probability is NaN, and `sample_index` returns `allowed[-1]` with no fallback recorded. This is the same silent failure as QA-M4FA-1 through a different input. Probe, finite logits `[1,2,3,0.5,0]`, all five slots legal:
  - T = 1e-3 and 1e-300: correct one-hot (slot 2).
  - T = 1e-320 and 5e-324 (both accepted by the `SeededSampler` constructor, which only requires finite and > 0): probabilities all NaN, pick is slot 4, `act_safe` returns 4, `stats()["fallbacks"] == 0`.
  - Expected: a labelled WAIT fallback (or greedy behaviour). Actual: a plausible-looking pick that is neither.
  - Impact: experimental and off by default; any sane temperature (for example 0.1 to 2) is unaffected. Suggested fix for Bug Fix, not applied by me: raise `ValueError` if any computed probability is non-finite, or bound the temperature in the constructor. QA can add the one-line regression test with the fix. I added no test file, since the brief gives no test path for defects.
- No other findings. ML-reported minors (seed range, pure-Python replay only) accepted.

QA defect-handoff form: id EVAL-M4FA-1, severity minor, file `agents/rl/sampling.py` `masked_probs`, repro above, expected labelled fallback, owner Bug Fix.

## Gate 2 headings
- **Environment:** unchanged, passes.
- **Observation and action boundary:** unchanged; sampler sees only own features and own mask; masking exact.
- **Baseline fairness:** not affected.
- **Reward and training method:** not touched.
- **Checkpoint reproducibility:** no checkpoint; shipped path unchanged.
- **Train and held-out separation:** nothing read.
- **Evaluation validity:** no performance claim made or implied; greedy and sampled never pooled; a matched experiment still needs a checkpoint, a pre-fixed temperature, same-combo sampled games and the M4-T protocol.
- **Local inference latency:** not measured; hook exists (injected clock); nothing claimed.
- **Replay fidelity:** same seed and actions give an identical trace on one platform; cross-platform not tested.
- **Fallback:** labelled `source: fallback`, per seat; one unlabelled path remains (EVAL-M4FA-1).
- **Failed trials:** none run; none hidden.

## Tests run
```
uv run --frozen --all-extras pytest -q tests/test_M4FA_qa.py tests/test_M4FA_sampler.py tests/test_M4FA_c1_regression.py tests/test_rl_policy.py tests/test_rl_fix1_errors.py tests/test_M3_diagnostics.py tests/test_M3F_followups.py tests/test_rl_run1_shipped.py
87 passed, 2 warnings in 16.71s
```
Plus one uncommitted probe script (scratchpad) that produced the EVAL-M4FA-1 numbers. Full suite not run (brief: targeted tests only).

## Known limitations
No sampled-vs-greedy performance evidence exists or is claimed. Web path, cross-platform float and a wired `paired_table` are not covered.

## Unresolved findings
EVAL-M4FA-1 (minor). G2 (M5).

## Requested next action
Orchestrator Gate 3 on `gate/M4-FA-eval`. Decide whether to send EVAL-M4FA-1 to Bug Fix now (small fix, one test) or hold it until a sampled experiment is approved.

## Student decision required
none
