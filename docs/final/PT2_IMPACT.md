# PT-2 impact record: the airborne-lunge rule R-V22a and the TR-2 development evidence

Task PT-2-DOC (Saad, decision #234). Sources: `orchestration/reports/PT-2-ml.md` @ 9b8e6c7 (measurement), `orchestration/reports/PT-2-eval.md` @ a488ea1 (Gate 2 re-check). This record changes no number and no criterion.

## The rule

R-V22a (Saad, #228 and #229; `pop/versus.py`, commit f1b3c13): a rival's lunge misses a jumping rival from move frame 7, standing and running. Guards are unchanged. Parry is kept. Weights, observations and the legal action interface are unchanged; the rule changes environment dynamics only.

## Measurement (read-only, development starts, no training)

- 19 of 408 development games changed trace between the previous rule and R-V22a (4.7 percent).
- Aggregate wins/draws/losses unchanged: 391 / 10 / 7 both ways.
- Gate 2 subset re-check (greedy-b4 and greedy-lurk, 160 games per side): 147 / 10 / 3 before and after; 6 games changed trace, all greedy-b4.
- In every changed game the shipped rival was the attacker and baseline-4 the flier; wins came 34 to 276 frames later. The same weights face a slightly harder opponent; the rule does not favour the policy.

## Limitations when comparing across engine versions

- Every TR-1 control value, TR-2-V threshold, and the SD-1, TR-2-I and TR-2-V development numbers were produced under the previous combat rule. Old-rule and new-rule numbers must not be compared, and no sentence may compare an H7 number with a development number produced before the rule.
- The 19 changed games come from a few repeated starts (p04f, p06, V7-1, V7-4, V7-5, V7-6), not 19 independent games; the sampled-problem block used 5 replicates, not the protocol's 20. Counts are descriptive, not estimates.
- One training seed; development starts only. The Gate 2 re-check covered 160 of 408 games per side; the other figures are the ML Agent's alone.
- Lunges at fliers were counted, not deliberate flip-overs; whether TR-2 flips over the rival on purpose is unmeasured. Claim no more than "no game changed result in 408 (ML) and 160 (re-check)".
- `FLIP_CLEAR_FROM` is one constant for both flip kinds; if a per-kind reading follows, the measurement must be repeated.
- The measurement does not show what a policy trained under the new rule would do.

## Unchanged aggregate outcomes do NOT show that the six TR-2 criteria still hold

The six TR-2-V acceptance criteria (thresholds from the TR-1 control) were evaluated under the previous rule only. Equal win/draw/loss totals on the replayed starts say nothing about draw rate, win length or the other criteria on an engine that now ships R-V22a. No criterion has been re-evaluated under R-V22a. Re-measurement would need TR-1 and TR-2 on one engine commit; the TR-1 checkpoint (`a6fac3c8...`) is not in `agents/rl/weights`, so its location must be named first. Whether to re-measure is Saad's decision.

## D2 cluster-aware qualifier (preserved unchanged)

Criterion 2 passes on pooled Wilson bounds, but the start-clustered lower bound is about 37.0 percent (ML 36.3, QA 36.5), below the 38.5 percent threshold, and the TR-1 and TR-2 start-level intervals overlap. R-V22a does not change this; it was measured under the previous rule, and the qualifier must travel with the number.

## Accepted temporary loss of T44 evidence replay coverage

Saad accepted (#232) that T44 evidence replay coverage is temporarily lost: recorded traces from before R-V22a do not reproduce on the new engine where the rule applies. No replay was edited to hide this.

## H7

H7 denominator and rule are unchanged (16 policy games against baseline-4, same 16 reference rows). The candidate commit C must descend from f1b3c13 and the frozen-commit record must say so. See `orchestration/proposals/H7-authorisation-package.md` section 3, disclosure 7.
