---
handoff_id: HO-INT-PT4-merge-qa
task_id: INT-PT4-merge-qa
date: 2026-12-07
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/INT-PT4-merge-tech-lead.md@da6bd0e
source_branch: gate/INT-PT4-merge-qa
source_commit: see branch head
reviewed_commit: 4c49715 (code identical at da6bd0e, which adds only the tech-lead report)
verdict: ACCEPT
---

# INT-PT4-merge-qa: Gate 1

Verdict: ACCEPT. No findings.

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Only resolution is VERSUS_REPIN, pinned 614b9b1, history f1b3c13/9f13b87/2bcd1a4 kept, mechanism untouched | met | `git diff 614b9b1 4c49715 -- tests` is 2 files, +4/-2: in tests/test_t44_qa.py and tests/test_t44c1_qa.py the pin changed 2bcd1a4 -> 614b9b1 and one comment line was added naming all three earlier pins. No other line differs. Existing history comments intact. |
| 2 | pop/versus.py = a94303f + exactly the PT-4 hunks reviewed at 2bcd1a4 | met | `git diff a94303f 4c49715 -- pop/versus.py` is 5 insertions, 3 deletions: the `release_sword` start-cell test (drops `start[0] == thrower.kid.room`) and the flight-stop test (drops `nxt[0] != sword["cell"][0]`), plus two comments. The `+/-` lines match `git show 2bcd1a4 -- pop/versus.py` line for line. `git diff 2bcd1a4 7fa95d5 -- pop/versus.py` is empty. The PT-5 `_cut` code (+44 lines over 7fa95d5) is retained. |
| 3 | No other diff versus 7fa95d5 ∪ a94303f | met | Changed files vs 7fa95d5 (10): RULE_SOURCE_MAP, 3 PT-5 reports, pop/versus.py, test_M3_qa_equivalence, 2 PT-5 test files, 2 pin files. Vs a94303f (12): RULE_SOURCE_MAP, 3 PT-4 reports, pop/versus.py, 3 PT-4 tests, test_swordplay, test_t19_kneel, 2 pin files. Both sets sit inside the 18-file symmetric difference of the two parents. `--stat` of each side-owned file against its source parent shows only the other side's additions (PT-5 files vs 7fa95d5: additions only, +1 line in test_M3_qa_equivalence). Nothing in `agents/`, `render/`, `server/`, `web/`, `pop/` other than versus.py. `git diff 614b9b1 4c49715 -- pop agents render server web` is empty. |
| 4 | Full suite once on 4c49715, clean tree | met | Run on da6bd0e (code identical), `git status` clean: `3983 passed, 34 skipped, 12 xfailed, 10 warnings in 1014.59s (0:16:54)`. Matches the tech lead's line. |
| 5 | PT-4/PT-5 QA and eval files explicitly | met | `uv run --all-extras pytest -q tests/test_pt4_impl_eval.py tests/test_pt4_impl_qa.py tests/test_pt4_throw_qa.py tests/test_qa_pt5_gate_crossing.py tests/test_qa_pt5_impl_gate_cut.py tests/test_t44_qa.py tests/test_t44c1_qa.py` -> `98 passed in 33.83s` |

## Notes (not findings)
- Merge commit 614b9b1 fails the pin tests by construction (the pin names a commit that cannot name itself); only the head counts. Do not squash or rewrite: the pin references 614b9b1, which must stay reachable.
- CI files (`.github/workflows/`, `ci/`) are untouched by the merge.
- The pin tests were passing at the head, so the byte-pin of pop/versus.py to 614b9b1 holds (614b9b1 and 4c49715 hold the same versus.py).

## Not checked
No new tests written; none needed for a mechanical merge. Browser/Playwright smoke not run (no web/ change). No Gate 2 asked for by the brief.
