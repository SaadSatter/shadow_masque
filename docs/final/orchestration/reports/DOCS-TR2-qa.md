---
handoff_id: HO-DOCS-TR2-qa
task_id: DOCS-TR2
date: 2026-12-05
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/DOCS-TR2-tech-lead.md@5ff0fc8
source_branch: gate/DOCS-TR2-qa
reviewed_commit: 5ff0fc8e910b0079c23b518b7b70fa794f049dc5
verdict: ACCEPT WITH NOTES
scope: Gate 1 for the four DOCS-TR2 doc diffs (no tests added; docs only)
next_action: orchestrator Gate 3
student_decision_required: no
---

# DOCS-TR2: QA report

Verdict: ACCEPT WITH NOTES. Targeted tests only (brief); no full suite run.

## Acceptance criteria -> evidence
| # | Criterion | Met | Evidence |
| --- | --- | --- | --- |
| 1 | Current-state text says TR-2, hash 254690a8...6ebab, greedy, RIG_TRAP masked | yes | Diff of GAME_MODES (table row, update note), WEB_BUILD (?play=ai), CONFIGURATION (update note, A0 Weights row), GDD (update note, Modes row). Code agrees: `agents/rl/policy.py` RIVAL_SHA256 = 254690a8...6ebab; `modes.verify_shipped()` prints that hash; `shasum -a 256` of ppo-scroll-run-3.json matches; `encoder.py` keeps RIG_TRAP masked |
| 2 | Baseline named as fallback (#217), no silent switch | yes | GAME_MODES note, WEB_BUILD, CONFIGURATION, GDD; `proposals/INT-I-rollback.md` exists |
| 3 | No claim stronger than #213 | yes | Each note says single seed, no H7 result, no human play, no strength claim. No "substantially improved" wording is added either, so nothing exceeds #213 |
| 4 | Any TR-2 result carries the D2 qualifier | yes (vacuous) | grep of the diff finds no TR-2 acceptance figure, no Wilson/cluster number. Only quoted result is ppo-run-1 T09 13W/2D/1L, labelled history |
| 5 | No H7 result claimed | yes | stated absent in all four files |
| 6 | ppo-run-1 history kept and labelled | yes | CONFIGURATION A0 heading and Weights row, GDD two rows, GAME_MODES, WEB_BUILD (not bundled; true: `tools/web/build.py` RL_FILES lists only ppo-scroll-run-3.json, and built game.zip contains only it, manifest weights_sha256 = 254690a8...) |
| 7 | No rule or balance text changed | yes | diff reviewed line by line; only AI-rival wording |
| 8 | Docs commands work | yes | see below |
| 9 | Scope | yes | `git diff --name-only c604be6..5ff0fc8`: the four docs plus `reports/DOCS-TR2-tech-lead.md`, all permitted |

## Command checks (load average about 4.0)
- `python3 tools/web/build.py`: built 77 files; web/dist is gitignored.
- `uv run --extra online python -m server --rival ai --port 18931`: started, HTTP 200, then killed.
- `python3 -m http.server 18932` in web/dist: `index.html?play=ai` HTTP 200, then killed.
- `SDL_VIDEODRIVER=dummy uv run --extra play python play.py --mode ai` and `--mode baseline`: both ran 8 s without exiting or erroring, then killed. Ports 8000 and 8765 untouched.
- `uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider -k "doc or docs"`: `35 passed, 2 skipped, 3480 deselected in 11.82s`.

## Findings
- minor (note): the dated update notes carry the correction, but older rows were not all relabelled. GAME_MODES/CONFIGURATION/GDD still contain older prose such as "the PPO rival" and the CONFIGURATION Training/Evaluation/Known-limits rows without a per-row label; the A0 note covers them. The Tech Lead already disclosed this. A reader skimming a single row could take ppo-run-1 as current. Not blocking.
- minor (note): the #213 sentence and D2 qualifier (pooled Wilson passes; start-clustered lower bound about 37.0% vs 38.5%; TR-1/TR-2 overlap) appear nowhere in the docs. That is acceptable now because no TR-2 result is quoted, but any later edit that quotes TR-2 numbers must add it (#225).

## Not checked
Full suite (brief). Browser playthrough of `?play=ai` (HTTP 200 only; no Playwright). Wording of #213 itself (not in repo; used the brief's paste). No new tests added: docs-only change, and existing doc tests passed.
