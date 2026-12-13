<!-- Saad's own words, pasted 2026-12-12, committed verbatim by the orchestrator. Agents must not edit this file. Workers place these texts unchanged into the documents named; they do not reword them. -->
# Saad's first-person texts, 2026-12-12

## T1. Bug Fix Agent origin ("Why this agent")

I introduced the Bug Fix Agent because I noticed that the Tech Lead and ML Agent could not consistently move forward with their assigned development work when defects identified during QA were repeatedly routed back to them.

The T20 and T41 repair cycles demonstrated this problem. Multiple rounds of implementation, QA, and corrective work were handled by the same implementation agent, making defect resolution another responsibility competing with ongoing development.

Rather than having the Tech Lead or ML Agent switch between feature development and targeted repairs, I introduced a specialized Bug Fix Agent that could work directly from QA's defect reports. This allowed me to separate implementation, defect identification, and defect resolution while maintaining independent verification of every fix.

The objective was not to eliminate review cycles, but to distribute responsibilities more effectively and allow development and corrective work to proceed independently where possible.

## T2. ML Agent origin ("Why this agent")

I introduced the ML Agent because developing the game and improving the learned rival required substantially different expertise and development workflows.

As the game evolved, I wanted to continue improving gameplay mechanics without repeatedly interrupting work on PPO training, observation encoding, reward design, and policy evaluation. On November 24, I explicitly separated gameplay development from PPO work across Claude sessions. On November 29, I prioritized the transition to continuous scrolling maps while deferring retraining.

These experiences motivated me to establish a dedicated ML Agent with clearly defined ownership of the learning components. This allowed the Tech Lead to focus on gameplay and infrastructure while the ML Agent investigated and implemented improvements to the learned rival.

I retained control over training authorization, evaluation methodology, spending, and changes to the observation and action contracts.

## T3. QA revision (R-C) rationale

The original QA instructions encouraged agents to capture screenshots as evidence but did not adequately specify how those screenshots should be stored.

During production, QA evidence images were committed into the repository, conflicting with the project's asset-tracking requirements and resulting in additional corrective work.

I revised the QA instructions to distinguish collecting evidence from committing evidence. Screenshots remain useful for visual verification, but they must be stored outside Git. The agent instead records their filenames, hashes, dimensions, descriptions, and associated build commits.

This revision addresses a weakness in the agent's instructions rather than treating the incident as an isolated implementation mistake. It establishes a repeatable evidence-handling procedure that future QA tasks can follow.

## T4. TR-3 selection exception

I selected TR-3 as the default AI rival through an explicitly documented exception to the frozen evaluation criteria.

TR-3 passed seven of nine criteria but failed C1, achieving 146 wins against the required 148, and C5, producing 186 time-up draws against the permitted 71. I retained the original thresholds and recorded the evaluation verdict as REJECT.

Despite these limitations, I chose TR-3 because its improvements in combat and environmental interactions better supported the gameplay experience I wanted to deliver. The external P02 playtest also provided qualitative evidence that the rival was challenging but beatable, and that its defensive behavior encouraged strategic adaptation.

Excessive avoidance remains a known balance limitation. TR-2 remains available as an alternative rival, while the deterministic WAIT fallback handles failed decisions.

My decision prioritizes the overall player experience rather than claiming that TR-3 satisfied every quantitative acceptance criterion. The available evaluation evidence is limited to development scenarios, and I make no claims about held-out performance.
