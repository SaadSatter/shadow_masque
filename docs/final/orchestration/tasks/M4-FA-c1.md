# M4-FA-c1: corrective cycle 1 (bug-fix → qa → evaluation-specialist → Gate 3)

Consume `reports/M4-FA-qa.md@242ad54` (branch `gate/M4-FA-qa`). Branch `fix/M4-FA-c1` from 242ad54.
Repair **QA-M4FA-1**: a NaN or inf logit among allowed slots makes `sample_index` silently return the last allowed slot. It must become a labelled, per-seat-counted WAIT fallback (`"source": "fallback"`), never a silent pick. The strict xfail `test_non_finite_logits_are_a_labelled_fallback_not_a_silent_pick` must pass (QA removes the marker). Greedy path with sampler off stays byte-identical (golden hash test). Do not edit `tools/rl/train.py`, `tools/rl/env.py`, existing tests or QA's file. No training, no H7. Targeted tests only. Report `reports/M4-FA-c1-bug-fix.md` (v2 header).
