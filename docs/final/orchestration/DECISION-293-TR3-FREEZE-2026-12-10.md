# Decision #293 (Saad, 2026-12-10, verbatim)

Approved with the following decisions:

**1. Kicker evaluation**
- Keep baseline-kick-v1 in the training pool at 20%.
- Include it as the 12th reported evaluation opponent without a pass/fail threshold.
- Report TR-2 and TR-3 performance against the kicker under identical evaluation conditions.
- Include win rate, kick attempts, successful kicks, knockdowns, disarms, and subsequent damage.
- Do not introduce a new acceptance threshold after seeing the training results.

**2. Evaluation thresholds**
- Preserve all nine existing thresholds, C1–C9.
- Correct the C7 wording without changing its intended acceptance criteria.
- Use the new RC4 TR-2 comparison (846b67a4…) as the official reference.
- Verify that the comparison uses the correct engine, policy, weights, and evaluation configuration.

**3. Test changes**
Approve all three:
- Allow agents/rl/tr3.py in the kicking-bot test.
- Remove the blanket prohibition against the word "tr3" in the kick-statistics test.
- Allow the six explicitly named trainer files in the guard-hearts test.

Keep all exemptions narrowly scoped. Preserve the original regression protections for TR-2 and the legacy bots.

**4. Training configuration**
- Keep the kicker allocation at 20%.
- Preserve the approved snapshot allocation and opponent redistribution.
- Keep the knockdown reward at zero.
- Do not introduce additional training or reward changes without approval.

**5. Final freeze**
- Rebuild the final manifest and remove its provisional designation.
- Run the complete test suite on clean code under reasonable machine load.
- Require a clean full test run and independent QA approval.
- Document the malformed-results-line issue as a known limitation, confirming that it cannot modify existing results.
- Present the final commit, manifest checksum, exact training command, opponent distribution, training budget, and evaluation criteria for my review.

RC5 human playtesting remains open. Do not start TR-3 training until I explicitly approve the final frozen configuration and complete my playtesting.
