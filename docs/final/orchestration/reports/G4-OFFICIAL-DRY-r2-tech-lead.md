---
handoff_id: HO-G4-OFFICIAL-DRY-r2-tech-lead
task_id: G4-OFFICIAL-DRY-r2
date: 2026-12-13
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/tasks/G4-OFFICIAL-DRY-r2.md@2683978
source_branch: release/G4-OFFICIAL-DRY
verdict: n/a
scope: final official dry run on tag gold, scratch clone only (decisions #334, #336); nothing pushed to the official repository
next_action: QA reviews; Saad decides step 11
student_decision_required: no
---

# G4-OFFICIAL-DRY-r2: tech-lead report

Gate 2 does not apply (no code change). Same procedure as the first report (G4-OFFICIAL-DRY-tech-lead.md, 9a14172); fresh clone `off2`.

- Dev source: tag `gold` = eb997e601fb676e5cc77caccb87e4e5129586c1c (`git rev-parse gold^{commit}` agrees).
- Official base: 939a445993ad9b93fbcf16fef6307cab676a013a. Push URL `DISABLED`.
- **Proposed official commit (local scratch only, not pushed): 5092a463691126f72568ddc793dd984991b37752** ("G4 Gold: game/ = gold eb997e6; team files").
- The `drafts/official/` files on gold are identical to those on my branch; the patch applied cleanly outside `game/`; its `game/` hunk (`ml-agent.md`) equals the file in gold.

## Result lines
- validate: `agents=3 origin_notes=1`, exit 0, no warnings. render: exit 0 (3 skill/agent pairs plus board.html, coverage-map.md, team.json). `render --today from-team-json` then `git diff --exit-code`: clean.
- Official fast checks: `unittest test_team_*`: `Ran 113 tests ... OK`. Fast pytest subset (final.yml list, 37 files, `uv sync --frozen --extra train --extra online`): `580 passed, 20 skipped, 1 xfailed, 1 warning in 133.28s (0:02:13)`.
- `diff -rq <git archive gold> <clone>/game`: **empty** (exit 0), checked before and after the test and build runs (caches removed).
- Build identity on the clone's `game/` with `PAGES_URL=https://saadsatter.github.io/shadow_masque`:
  - `build 140aa513 game.zip c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67 weights 7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`
  - `hosted build 140aa513 7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`
  - `local weights 7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`
  - **ALIGNED**. Same caveat as before: each command of the block was run and its output compared, not the block as one script. The official repo hosts no Pages: leg 1 is byte identity (`diff -rq`), leg 2 is the clone's build against the hosted dev site.

## Changes outside game/ (A/M/D)
```
M .agents/skills/team-qa/SKILL.md
M .agents/skills/team-tech/SKILL.md
M .claude/agents/team-qa.md
M .claude/agents/team-tech.md
M agent-team/board.html
M agent-team/coverage-map.md
A agent-team/external-agents.md
A agent-team/external-agents/2026-12-12-student-to-bug-fix.md
A agent-team/handoffs/2026-12-12-student-to-bi.md
M agent-team/other-roles.md
M agent-team/roles/qa.md
M agent-team/team.json
```
12 files, +126/-22. No deletions. Every entry is a draft-driven change or a regenerated file (skills, agents, board, coverage map, team.json come from `render`). Nothing unexpected.
Inside `game/`: 1090 A, 125 M, 1 D (`game/CNAME`, removed on dev in 96512eb, #333). No other deletion.

## Presence of signed and disclosed content
Because `game/` is byte-identical to gold (empty `diff -rq`), everything under it is unchanged from gold. Checked present:
- T1 to T4: `game/docs/final/orchestration/SAAD-TEXTS-2026-12-12.md` is byte-identical to gold's file (`cmp`). The review packet header records T1, T2, T3, P02 signed (#324) and T4 signed (#325). P02: `game/docs/final/playtest/P02-LAUNCH-RECORD.md` present.
- Production-agent evidence: `agent-team/external-agents/2026-12-12-student-to-bug-fix.md`, `agent-team/handoffs/2026-12-12-student-to-bi.md`, `agent-team/external-agents.md`, coverage-map rows `bi` (agent game/.claude/agents/ml-agent.md) and `release` (student), qa.md with the image-rule paragraph (R-C), `game/.claude/agents/ml-agent.md`.
- Evaluation disclosures: `game/docs/final/RL_POLICY.md` carries "Evaluation: REJECT, shipped by a documented exception", C1 146 against 148, C5 186 against 71, #300; same in GDD, CONFIGURATION, GAME_MODES, TRACKER, G4_RECORDING_SCRIPT.
- I did not verify the exact wording of T4 in the packet against Saad's #325 text; I only confirmed it is gold's text.

## Discrepancies
None beyond the intended `game/CNAME` deletion. Patch summary updated: `docs/final/orchestration/drafts/official/G4-OFFICIAL-PATCH.md`.

Nothing pushed, opened, tagged or commented on the official repository.
