# G4-OFFICIAL-PATCH: summary of the official PR (dry run on gold, nothing pushed)

Official base: columbia-university-ai-games/final-saadsatter main 939a445993ad9b93fbcf16fef6307cab676a013a. Dev source: tag gold = eb997e601fb676e5cc77caccb87e4e5129586c1c. Proposed official commit (local scratch only, not pushed): 5092a463691126f72568ddc793dd984991b37752. No game/ file contents are included.

## Outside game/ (full stat)
```
 .agents/skills/team-qa/SKILL.md                    |  4 +--
 .agents/skills/team-tech/SKILL.md                  |  2 +-
 .claude/agents/team-qa.md                          |  4 +--
 .claude/agents/team-tech.md                        |  2 +-
 agent-team/board.html                              |  2 +-
 agent-team/coverage-map.md                         |  8 ++---
 agent-team/external-agents.md                      | 27 +++++++++++++++
 .../2026-12-12-student-to-bug-fix.md               | 38 ++++++++++++++++++++++
 agent-team/handoffs/2026-12-12-student-to-bi.md    | 37 +++++++++++++++++++++
 agent-team/other-roles.md                          |  6 ++--
 agent-team/roles/qa.md                             |  2 +-
 agent-team/team.json                               | 16 ++++++---
 12 files changed, 126 insertions(+), 22 deletions(-)
```

## File list outside game/
```
M	.agents/skills/team-qa/SKILL.md
M	.agents/skills/team-tech/SKILL.md
M	.claude/agents/team-qa.md
M	.claude/agents/team-tech.md
M	agent-team/board.html
M	agent-team/coverage-map.md
A	agent-team/external-agents.md
A	agent-team/external-agents/2026-12-12-student-to-bug-fix.md
A	agent-team/handoffs/2026-12-12-student-to-bi.md
M	agent-team/other-roles.md
M	agent-team/roles/qa.md
M	agent-team/team.json
```

## game/ (summary only)
```
 1216 files changed, 400074 insertions(+), 664 deletions(-)
1090 A
   1 D
 125 M
deleted: game/CNAME (dev removed it in 96512eb, #333)
```

Reproduce the game/ list with: git diff --name-status 939a445 HEAD -- game in the scratch clone.
