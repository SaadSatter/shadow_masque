---
handoff_id: HO-DOCS-PT9-qa2
task_id: DOCS-PT9
date: 2026-12-08 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/DOCS-PT9-tech-lead.md@143b3b3 (task/DOCS-PT9, r3 section); docs/final/orchestration/reports/DOCS-PT9-qa.md@73fe41a
source_branch: gate/DOCS-PT9-qa2
reviewed_commit: 143b3b3
verdict: ACCEPT
scope: Gate 1 re-check of r3 (GDD decision-row restore)
next_action: orchestrator Gate 3
student_decision_required: no
---

# DOCS-PT9-qa2: QA report

Verdict: ACCEPT. No tests added.

## Acceptance criteria
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | `11cdfb3..143b3b3` touches only GDD.md and the report | yes | `git diff --stat`: `docs/final/GDD.md` (3 lines) and `docs/final/orchestration/reports/DOCS-PT9-tech-lead.md` (+6, the r3 section). Nothing else. |
| 2 | Every dated decision row byte-identical to 25f7f06 | yes | `diff` of GDD at 25f7f06 against 143b3b3: the "Disguise and guards (2026-11-17, OQ-2, OQ-5)" row no longer appears in the diff, so it is byte-identical again (r1 had amended it). The OQ-5 row and the other decision and OQ rows are also absent from the diff. The only differences are: the Update paragraph near the top (r1, prose, accepted in QA1), the new note, and the Section 5 Guards row. |
| 3 | Attributed note under the decision table, Saad's words unaltered | yes | New line 107 follows the decision table directly (after the Arena size row). It reads "Tech Lead note, 2026-12-08, per decisions #278/#282 (not part of the OQ-5 or OQ-2 decision rows above; Saad's row stands unchanged)" and gives the change (2 hearts, trap or second standing hit downs it, was one clean hit). The old end-of-file note is gone, so N1 and N2 from QA1 are resolved. |
| 4 | Section 5 "Guards" row is descriptive and accurate | yes | Row (GDD line 175) is in the Section 5 feature table, not a dated decision row; its last cell still says "OQ-5 how guards are downed" as an open pointer. Added text: two hidden hearts (`pop/guards.py:34` `GUARD_HEARTS = 2`, `_hearts` underscore, out of snapshot), a hit pushes and turns the guard (`take_hit`, `versus.py:1157`), 12 invulnerable frames (`INVULNERABLE_FRAMES = 12`, `versus.py:70`), last heart downs it; immune to spikes and springs them, as verified in QA1 (`_spike_check` tests rivals only; `_guard_near_cells`). R-V ids match QA1's mapping. |
| 5 | Targeted tests | yes | `uv run --all-extras pytest -q -p no:cacheprovider tests/test_docs_pt9_sync.py tests/test_pt9_help_panel.py`: 14 passed in 0.80s |
| 6 | Full suite once, clean tree | yes | `git status --short` empty before the run. |

## Full suite
Tree clean at 143b3b3 for the whole run (report written after it finished). `uv run --all-extras pytest -q -p no:cacheprovider -rf`: `4260 passed, 71 skipped, 49 xfailed, 10 warnings in 669.81s (0:11:09)`; 0 failed. Criterion 6 met.

## Findings
None blocking.
- N1 [trivial] The Guards row's new sentence ends without a full stop before the next cell separator; cosmetic, not worth a cycle.
- N2 [carried, unchanged] TD-2 and the `monitors.py` guard-hit metric remain open by design.

## Not checked
Decision numbers (#278, #282) were not re-verified against `DECISIONS-*.md`. No browser run.
