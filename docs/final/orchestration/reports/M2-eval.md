---
handoff_id: HO-M2-evaluation-specialist
task_id: M2
date: 2026-12-03
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/M2-qa.md@c1cb653; docs/final/orchestration/reports/M2-ml-agent.md@a9ece55; docs/final/orchestration/tasks/M2.md@ea9b212
source_branch: gate/M2-eval
source_commit: see the commit that adds this file on gate/M2-eval
reviewed_commit: c1cb653
verdict: ACCEPT WITH NOTES
scope: Gate 2 of M2, training-methodology review of opponent sampling (tools/rl/train.py); recommendation only
next_action: orchestrator Gate 3 (full suite, #190); Saad approves any non-default distribution (#197)
student_decision_required: no (no distribution is proposed or run)
---

# M2: Evaluation Specialist report (Gate 2)

Verdict: **ACCEPT WITH NOTES**. No blocker or major finding. No training, no non-default run beyond planning calls, no H7/heldout. Targeted tests: `tests/test_M2_opponent_sampling.py tests/test_M2_qa_independent.py` 53 passed.

## 1. Sealed default preserved
- Planning (`plan_opponents`) runs in the parent process before `mapper(tasks)`. The `workers>1` pool only runs `_run` on finished task dicts, so worker count cannot change draws. Checked by code reading, plus a zero-update `train(workers=2, max_iters=0)` that ran and gave the same summary key set as workers=1.
- Default branch (`opponent_mix == ()`) is line-for-line the old rule: `rng.random()` once per episode only when the pool is non-empty, `rng.integers` only for snapshot games. `rng2` is `None`, so no second stream exists. QA ran the real 4dc8609 loop against the new one for 210 updates x 3 seeds plus prob 0/1 variants; equal. I agree that this proves the primary stream state.
- Zero-update: summary keys unchanged, `config.json` gains only `opponent_mix: []`.
- Not covered by a test: the end-to-end workers>1 path with real updates (M3 goldens use workers=1). The argument above is structural, so I rate it low risk.

## 2. Soundness of `opponent_mix` for a future distribution
Planning-only check (400 updates x 16 episodes, 3 fake snapshots): mix baseline .6 / snapshot .4 realised 60.4% baseline; baseline 1, baseline 1, snapshot 2 realised 50.2% snapshot; `{snapshot:1}` gave 100% snapshot; primary RNG state unchanged in all mix runs; the same seeds reproduce the same plan; the default (no mix) advanced the primary RNG as expected.
- Weights: relative, normalised; a zero weight is never drawn (cumulative-sum search with side="right" is correct at the boundaries). Negative or all-zero are rejected.
- Pool-empty fallback: snapshot is dropped and the rest renormalised, so the first `snapshot_every` updates are all-baseline, as in the default. The effective snapshot share lags the nominal weight until the pool fills; a proposal must say so. A mix with no baseline entry and an empty pool falls back to all-baseline silently (fine, but see N3).
- Interaction with `snapshot_prob`: ignored when a mix is set (the mix replaces it). It is still validated. Setting both a non-default `--snapshot-prob` and `--opponent-mix` is accepted with no warning, so a reader may think both apply (N1).
- A mix that mirrors the default (`baseline .5, snapshot .5`) is the same distribution but not the same realisation (different stream), so it is not a regression check of the sealed run. Do not use it as one.
- Reproducibility: the mix is recorded in `config.json` (list of pairs) and the second stream is `default_rng(seed ^ MIX_STREAM_XOR)`, so the opponent plan follows from config and seed. Snapshot content depends on the learner's own updates, so it is reproducible only under the existing one-worker determinism condition.
- Duplicate kinds in a mix are accepted and behave as summed weights (N4).

## 3. Logging of the realised mix
Each update row carries `opponent_mix` counts `{baseline, snapshot}`. That is enough to audit the realised share per update. Missing for a stronger audit: the pool index of each snapshot opponent, the pool size at that update, and a cumulative total in `summary.json`. Summary keys are pinned, so a cumulative total needs an approved key change; the per-update rows can be summed offline.

## 4. Hook for further kinds
`OPPONENT_KINDS` plus `validate_sampling` rejection by name is the right gate, and the default branch does not read them, so adding kinds later cannot break sealed equivalence provided the default branch stays untouched. For wiring later:
- `mix = {"baseline": 0, "snapshot": 0}` and `mix[opp["kind"]] += 1` will KeyError on any new kind; the dict must be built from `OPPONENT_KINDS`.
- `env.make_opponent`, `baseline_opponent` and `snapshot_opponent` handle two kinds only; each new kind needs a constructor, a pickle-safe task payload (workers>1), and a rival-fairness check (same observation and macro affordances, decision #3).
- Any new per-episode randomness (for example a disguise choice) must be drawn from `rng2` in a documented fixed order, appended after the existing draws, or earlier non-default mixes lose reproducibility.
- Baseline-disguise and baseline-weapon change what the learner trains against; they are not on this base and are unreachable (they raise by name).

## 5. What a future mix proposal must specify
1. The exact `opponent_mix` tuple and the reason, with `snapshot_prob` stated as ignored.
2. Which kinds are wired, and what each opponent observes and can do (fairness statement).
3. Pool behaviour: `snapshot_pool`, `snapshot_every`, the empty-pool all-baseline period and its length in updates, and the snapshot selection rule (uniform).
4. The planned realised share per update and the audit rule (sum of logged `opponent_mix` counts within a stated tolerance).
5. Seeds, worker count, and the comparison design: a paired run against the sealed default with the same seed, a metric chosen in advance on tuning scenarios only, and the rule that the last weights are exported with no checkpoint chosen by score.
6. Held-out use: H7/heldout is read once per frozen policy and never to choose among mixes. Failed or null results are reported.
7. Budget and wall time, and Saad's approval quoted (#197).
The hypothesis is not assumed: a mix may leave the rival no better, and that is a reportable result.

## Findings
- [N1, note] `snapshot_prob` is silently ignored when `opponent_mix` is set; a config setting both non-default values should be rejected or logged (`validate_sampling`; owner ML Agent, needs approval as it touches the trainer).
- [N2, note] Bad CLI values give a traceback and `config_from_args` does not pre-validate (QA cosmetic). No data risk.
- [N3, note] The log lacks snapshot pool index and pool size per update; an empty-pool fallback shows only as `snapshot: 0`.
- [N4, note] Duplicate kinds are accepted; reject or merge in a proposal.
- [N5, note] No real-update equivalence test for workers>1; covered structurally.

## Unresolved findings
None blocking. N1 to N5 are for the ML Agent when a distribution is actually proposed.

## Not checked
Full suite (Gate 3). Any training or non-default behaviour beyond planning statistics (#196 to #198). Held-out sets.

## Student decision required
No. Saad approves any opponent distribution by separate proposal (#197).
