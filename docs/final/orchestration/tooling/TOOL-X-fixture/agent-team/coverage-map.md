# Coverage map

| Role | Covered by | Artifact | Purpose | Tools | Writes | Outputs | Handoffs | Status | Approval boundary |
|---|---|---|---|---|---|---|---|---|---|
| producer | student | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| design | student | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| tech | agent | .claude/agents/team-tech.md, .agents/skills/team-tech/SKILL.md | The tech lead makes the game run reliably: systems, the in-game agent's interface, builds, tests, and deployment. | Read, Grep, Glob, Edit, Write, Bash | game code and tests, handoff notes | technical risk per concept; Initial Configuration Document; feasibility and agent boundary; build status; playable build; build to share with a playtester; first playable and traces; integration and deployment check; integration estimate; Update Configuration Document; Alpha and Beta status; fixes to verify; Alpha build; Final Configuration Document; release build; tagged Gold candidate; build notes; engineering section of the AAR | producer, student, qa, release, bi, design, art, narrative | tailored | You recommend; the student decides; the instructor approves gates. You never approve a gate, merge a pull request, or change a deadline. |
| art | student | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| narrative | not needed, because Shadow Masque is a competitive stealth platformer without a substantial narrative or dialogue system. | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| qa | agent | .claude/agents/team-qa.md, .agents/skills/team-qa/SKILL.md | QA checks what the game does against what it should do, reproduces failures so someone else can see them, and verifies fixes. | Read, Grep, Glob, Bash | tests and handoff notes; never production game code | early failure cases; failure cases; reproducible failures; open blockers; defect summary; test plan; verification plan; triaged bug list with severities; triaged bugs; bug counts by severity; release check results; verified-fix record; QA notes for the AAR | producer, student, tech | revised | You recommend; the student decides; the instructor approves gates. You never approve a gate, merge a pull request, or change a deadline. |
| bi | student; production agent: ml-agent | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| release | student | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |

## Production agents

Agents registered in production-agents/. Not one of the eight roles above; they never satisfy a role's coverage.

| Role id (production agents; none of the eight roles) | Name | Definition | Purpose | Talks to | Status |
|---|---|---|---|---|---|
| production-agent: bug-fix | Bug Fix Agent | .claude/agents/bug-fix.md | Corrective maintenance: it reproduces a defect from a committed QA or Gate 2 handoff, finds the root cause, makes one targeted repair with regression tests, and returns the repair to QA (source: `.claude/agents/bug-fix.md`). | qa, student | active |
| production-agent: ml-agent | ML Agent | .claude/agents/ml-agent.md | PPO implementation, observation encoding, rewards, exploration, opponent sampling, training configuration, learning-curve analysis and the ML improvement backlog (source: `.claude/agents/ml-agent.md`). | student | active |

Agents: 4 of 3 by G4. Origin notes: 2 of 1 by G4.
