---
handoff_id: HO-DOCS-TR2-tech-lead
task_id: DOCS-TR2
date: 2026-12-05
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/DOCS-TR2.md@c3b630e
source_branch: task/DOCS-TR2
source_commit: 1c07bdc9fbe02d8ecd291e6ae2c0d88bcb960c2a
reviewed_commit: n/a
verdict: n/a
scope: four docs describe TR-2 (scroll-run-3) as the current AI Model rival, baseline as fallback, ppo-run-1 labelled history
next_action: QA reads the four doc diffs against the brief
student_decision_required: no
---

# DOCS-TR2: tech-lead report

Status: done

## Work completed
Added dated 2026-12-05 update notes to `GAME_MODES.md`, `CONFIGURATION.md` and `GDD.md`, and edited the current-state lines in `GAME_MODES.md` (mode table, name-is-a-label bullet) and `WEB_BUILD.md` (`?play=ai`, the adapter note, the weights remark, the public-zip note) so AI Model (trained) is TR-2 (`ppo-scroll-run-3.json`, SHA-256 `254690a8...6ebab`, greedy, `RIG_TRAP` masked). The scripted baseline is stated as the fallback rival (#217), with no silent switch. ppo-run-1 text (hash `80e4a110...ba4c`, T09 13 W / 2 D / 1 L) is kept and labelled history, in `CONFIGURATION.md` A0 and the GDD "AI rival" rows. No rule or balance text touched.

## Paths
`docs/final/GAME_MODES.md`, `WEB_BUILD.md`, `CONFIGURATION.md`, `GDD.md`; this report.

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | AI mode is TR-2 with full hash, greedy, RIG_TRAP masked | yes | the four diffs |
| 2 | Baseline as fallback (#217) | yes | GAME_MODES, WEB_BUILD, CONFIGURATION, GDD |
| 3 | ppo-run-1 kept as labelled history | yes | CONFIGURATION A0 heading and Weights row, GDD row labels, GAME_MODES |
| 4 | No claim beyond approved; no H7 result | yes | each note says no H7 result, no human play, no strength claim |
| 5 | D2 cluster-aware qualifier where acceptance results are quoted | n/a | no TR-2 acceptance result is quoted anywhere; the only results quoted are ppo-run-1's T09, labelled history |
| 6 | No rules/balance text | yes | diff shows only AI-rival wording |

## Tests run
```
uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider -k "doc or docs"
35 passed, 2 skipped, 3480 deselected in 11.55s
```
Plain `uv run pytest -q -k "doc or docs"` fails at collection (no numpy in the base env: 45 collection errors, unrelated to the docs). I did not run the full suite (brief: targeted tests only).

## Findings
No findings. Scope: only the four permitted docs and this report.

## Known limitations
The #213 and D2 wording text is not in the repo at c604be6 (no 2026-12-05 DECISIONS file on this base), so I used `RL_POLICY.md`'s INT-I note and the brief as the source and quoted no acceptance result. Older prose in the four files that says "the PPO rival" in general (without a hash) was left as is; the dated notes govern. Not every historic row (for example GDD scope tables) was re-labelled.

## Unresolved findings
None.

## Requested next action
QA: review the diffs on `task/DOCS-TR2` against `docs/final/orchestration/tasks/DOCS-TR2.md`.

Commit to review: 1c07bdc9fbe02d8ecd291e6ae2c0d88bcb960c2a on task/DOCS-TR2
What changed: doc wording only; TR-2 is the current AI Model rival, run-1 is history, baseline is the fallback.
How to check it: `git diff c604be6..1c07bdc -- docs/final`; run the doc-test command above.
What I am unsure about: whether #213 wording demands specific phrases I could not see; where the D2 qualifier should go if QA expects one.
Touches the knowledge boundary or AI seat: no (docs only; Gate 2 does not apply)

## Student decision required
none
