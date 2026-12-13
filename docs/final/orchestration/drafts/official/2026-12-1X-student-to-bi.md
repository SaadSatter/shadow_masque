---
from: student
to: bi
kind: origin
column: production
date: 2026-12-1X     # the day Saad signs
---
## Why this agent
I introduced the ML Agent because developing the game and improving the learned rival required substantially different expertise and development workflows.

As the game evolved, I wanted to continue improving gameplay mechanics without repeatedly interrupting work on PPO training, observation encoding, reward design, and policy evaluation. On November 24, I explicitly separated gameplay development from PPO work across Claude sessions. On November 29, I prioritized the transition to continuous scrolling maps while deferring retraining.

These experiences motivated me to establish a dedicated ML Agent with clearly defined ownership of the learning components. This allowed the Tech Lead to focus on gameplay and infrastructure while the ML Agent investigated and implemented improvements to the learned rival.

I retained control over training authorization, evaluation methodology, spending, and changes to the observation and action contracts.

Linked records. Agent-prepared supporting evidence (accepted #324); not a student statement. Drafted from committed records; the course tool counts links in this section. Both are dated before the agent's first commit, `9d50736` (2026-12-02 21:18:38 -0500).

- 2026-11-24, decisions #52 to #55 ([53e7ece](https://github.com/SaadSatter/shadow_masque/commit/53e7ece)): the gameplay clean-up request begins "Another claude code session is working on the PPO and RL agent. I want this to clean up the game play."
- 2026-11-29, decision #152 ([a46dab4](https://github.com/SaadSatter/shadow_masque/commit/a46dab4)): "Can we work on making the game a side scroller on continuous maps? We will worry about the retraining later."

## Use
The ML Agent is registered under the course's `bi` role only because the tool has no other slot; it is not a business-intelligence analyst. I use it for an approved ML task brief, or for read-only PPO investigation and the ML improvement backlog (`.claude/agents/ml-agent.md`, decision #189).

## Produce
ML code and tests on `ml/<task>`, an ML backlog with evidence for each entry (`docs/final/orchestration/backlog/ML_BACKLOG.md`), and a report to QA. It never starts a training run unless the brief names my approval of that exact run, never reads held-out sets or H7, never claims performance, never changes the observation or action contract, and does not expand the PPO action interface to place traps (decision #191).

## Accepted when
QA and, for anything that affects training or claims, the Evaluation Specialist pass it, and the orchestrator's Gate 3 passes. I decide any training run, any methodology change and any merge (T2: "I retained control over training authorization, evaluation methodology, spending, and changes to the observation and action contracts.").

## Evidence
- ML Agent task chain and review-log rows from 2026-12-02: M1 to M5, M3-F, M4-FA, TR-1, and the TR-3 and TR-3-FT work, each with a QA report and, where it affects training or claims, an Evaluation Specialist report (`docs/final/orchestration/REVIEW_LOG.md`).
- Decisions that bound the agent: #189 (read-only investigation, backlog, approval for methodology and training), #191 (no trap-placement action), #197 (training not authorised, worker count two), #296 and #299 (each training run approved by name).
- Not claimed: the records show PPO work and gameplay work competing for one agent. They do not measure a retraining delay.

## Student decision
I decided to add this agent in decision #187 and to register it as a production agent under `bi` in decision #218: "Register the ML Agent under BI using the supported external-agent path."
