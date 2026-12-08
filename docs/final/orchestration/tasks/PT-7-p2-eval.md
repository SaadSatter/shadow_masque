# PT-7-p2-eval — Gate 2 on guard combat + spk4 (Evaluation Specialist)
Candidate: gate/PT-7-p2-qa2 @ c86474b (engine 569169c; spk4 3412234). Consume: reports/PT-7-p2-qa2-qa.md @ c86474b and reports/PT-7-p2-qa.md on gate/PT-7-p2-qa @ 09ba565. Decisions #264.7, #278, #281, #282.
Provisional (final re-measurement on the integrated commit later). Development starts only; no heldout, H7, training or --live. Label every number with engine SHA and bot name+version.
1. TR-2 (sha 254690a8…6ebab) aggregate and per-start vs baseline-4-spk1, disguise-spk1, weapon-spk1/2/3/4, lurk not yet merged: on 8babd41 (pre-guard-combat) vs candidate. W/L/D, spike deaths, guard-related deaths (incl. one-heart hits — evaluation/monitors.py only counts downed/knocked_down; extend your own metric, do not read hearts from observations), time-limit draws, seat asymmetry, uniform takes (expected fewer/later).
2. Guard loops: any repetitive guard-attack loops for TR-2 or any bot; TR-2 sweeping a guard repeatedly (known rule consequence of #282) — how often.
3. Attribution: in-memory reverts of the guard-combat hunks vs bot change (spk3→spk4), as in PT-6/PT-7-p1 evals.
4. Hidden info (hearts never reach seat observations/encoder) and determinism; checkpoint loads.
5. QA N2: spk4 lunging a risen disguised rival — frequency in dev games and whether it lets spk4 identify disguises it otherwise couldn't (information beyond its observation?).
Commit reports/PT-7-p2-eval.md on gate/PT-7-p2-eval with consumed line; push.
