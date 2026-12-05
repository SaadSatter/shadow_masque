---
kind: production-agent
id: ml-agent
name: "ML Agent"
definition: .claude/agents/ml-agent.md
status: active
covers: [bi]
---
## Responsibilities
PPO implementation, observation encoding, rewards, exploration, opponent sampling, training configuration, learning-curve analysis and the ML improvement backlog (source: `.claude/agents/ml-agent.md`). It writes ML code and tests on `ml/<task>` branches and reports to QA. It never starts a training run Saad has not named and makes no performance claim; it is not a business-intelligence analyst, and `covers: [bi]` records only the nearest course category.
