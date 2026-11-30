# T28-eval: Gate 2 for the scrolling line (decisions #152–#159)

Handoff id: HO-T28-eval-orchestrator. Assigned: evaluation-specialist. Then Gate 3.
Review: `gate/T28-qa` at 5215a8a (code d64336b + QA tests cb8d6a1). Read in order: the three Tech Lead reports (038789a, 2bcbb05, d64336b) and `reports/T28-qa.md`@5215a8a. Branch `gate/T28-eval` from 5215a8a.

## Do

1. Hidden information and server boundary under #154/#157/#158: disguise identity, trap ownership, other seat's observation, server payload; QA notes N1 (sword 5–9 columns away with owner unseen), N3 (`view`+`edges`), N4 (hang tell in sight).
2. QA-1: R-V23 two-jumpers settle now resolves over the window (A ends on (2,0,0), B goes back). Say whether it is a defect against R-V23 as restated in the rule map.
3. Guard sight 5 vs seat sight 4 (an armed guard can chase a seat that cannot see it): report the effect with numbers; no rule change.
4. Scripted baseline on the window: seat-swapped scripted comparisons on tuning scenarios, multi-seed, cheap; report vs the pre-scroll baseline where comparable. No H6 run (PPO invalid on this line, #156), no training, no paid calls.
5. Confirm the 21 skipped tests (T22 parity, shipped PPO) are correctly scoped to this line.

## Output

`reports/T28-eval.md` on `gate/T28-eval`, verdict ACCEPT / ACCEPT WITH NOTES / REJECT, pushed; end with the report commit.
