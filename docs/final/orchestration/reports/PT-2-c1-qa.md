---
handoff_id: HO-PT-2-c1-qa
task_id: PT-2-c1
date: 2026-12-05
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/PT-2-c1-bug-fix.md@d9a221d
reviewed_commit: d9a221d3b4c819be69221dad0865ee423405f039
branch: gate/PT-2-c1-qa
status: done
verdict: ACCEPT
---

# PT-2-c1 QA (Gate 1)

## Full suite (once, clean committed tree at d9a221d, `git status` empty)
`uv run --extra play --extra train --extra online pytest -q`
`3582 passed, 35 skipped, 7 xfailed, 10 warnings in 873.93s (0:14:33)`, exit 0.
Load average at start 4.59 (another session had its own pytest running on this machine at the same time; timing is approximate, no timing-sensitive result depends on it). I added no tests.

## Acceptance criteria to evidence
| Criterion (#232) | Met | Evidence |
| --- | --- | --- |
| Measurement script removed from this branch, still on ml/PT-2-ml | met | `git diff a488ea1..d9a221d --stat` shows `tools/rl/pt2ml_measure.py` deleted (66 lines); `git ls-tree ml/PT-2-ml` still lists it |
| test_t44_qa / test_t44c1_qa: only the pop/versus.py pin moved, to f1b3c13 | met | diffs show only a `VERSUS_REPIN = "f1b3c13"` constant and the `f"{VERSUS_REPIN if path == 'pop/versus.py' else BASE}:{path}"` selector; BASE 07a141e unchanged for all other files |
| f1b3c13 pin identical to current file | met | `git diff f1b3c13 HEAD -- pop/versus.py` is empty |
| test_t44_evidence replay skipped with reason citing R-V22a/#228 | met | `@pytest.mark.skip(reason="... R-V22a (decision #228, f1b3c13) ...")` added to `test_committed_episodes_replay_exactly`; no other change in file |
| Evidence files untouched | met | diff stat lists no evidence files |
| Nothing else edited | met | diff stat vs a488ea1: the bug-fix report, 3 test files, the removed script; no engine/production change |
| Full suite on clean tree | met | line above; the three failures the Bug Fix Agent saw on an uncommitted tree (decision #64 clean-tree) do not occur |

## Findings
None.

## Notes
- The skip on the replay test removes coverage of the committed T44 evidence until a post-R-V22a regeneration exists; this is a documented decision (#232), not a defect.
- Skips total 35 (includes this new one); 7 xfailed unchanged in kind.

## Not checked
Browser/Playwright smoke (no web change); Gate 2 (not in brief).
