# M4-FA-c2: corrective cycle 2 (bug-fix → qa → Gate 3)

Consume `reports/M4-FA-eval.md@41c21fc` (EVAL-M4FA-1). Branch `fix/M4-FA-c2` from 41c21fc.
Repair: with finite logits and a tiny temperature (e.g. 1e-320, 5e-324), `logit/T` overflows and `sample_index` silently returns the last allowed slot. Either reject non-normal/too-small temperatures at construction, or treat any non-finite scaled logit as the labelled per-seat WAIT fallback — never a silent pick. Regression test failing first. Greedy (sampler off) byte-identical; only `agents/rl/sampling.py` and tests change. No training, no H7. Targeted tests only. Report `reports/M4-FA-c2-bug-fix.md` (v2 header).
