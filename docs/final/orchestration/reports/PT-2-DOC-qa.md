---
handoff_id: HO-PT-2-DOC-qa
task_id: PT-2-DOC
date: 2026-12-05
from: qa
to: evaluation-specialist
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/PT-2-DOC-ml.md@3d4e86c
reviewed_commit: 3d4e86c6960f2a91d258da98cd467a632df47d67
source_commit: see git log of gate/PT-2-DOC-qa (report and test commit)
verdict: ACCEPT WITH NOTES
scope: documents only; targeted doc tests
next_action: Evaluation Specialist, then Gate 3
---

# PT-2-DOC: QA report

Verdict: ACCEPT WITH NOTES. No blocker or major finding.

## Acceptance criteria to evidence

| Criterion (#234) | Met | Evidence |
| --- | --- | --- |
| Label line on TR-1/TR-2 development documents present on scroll | met | Blockquote "Measured under the previous combat rule (before R-V22a, #228)" in TR-2-I-ml-agent.md, TR-2-intervention.md, MACROS.md (TR-2-I section only), RL_POLICY.md; each points to PT2_IMPACT.md. Test `test_labels_present_and_point_to_impact`. |
| No number or historical text changed | met | `git diff --numstat afddd45 3d4e86c` on the four files: 0 deletions each (2 added lines each). Test `test_only_additions_no_deleted_lines_in_labelled_docs`. `tr2i/` data untouched. |
| PT2_IMPACT.md: 19 of 408; 391/10/7; 147/10/3; R-V22a mechanic (frame 7, standing and running, guards unchanged, parry kept); cross-version limitations; T44 replay loss (#232) | met | All present (test `test_impact_required_elements`). Figures match PT-2-eval/PT-2-ml as quoted in the brief. |
| States unchanged aggregates do NOT show the six criteria hold | met | Dedicated heading plus "No criterion has been re-evaluated under R-V22a"; no unnegated claim (test `test_impact_does_not_claim_criteria_hold`). |
| D2 cluster-aware qualifier preserved | met | About 37.0 percent (ML 36.3, QA 36.5) vs 38.5 threshold, intervals overlap. |
| H7 disclosures 7 to 9, C descends from f1b3c13 | met | Item 7 contains every #234 element (earlier rules, R-V22a included, weights/observations/interface unchanged, environment dynamics, impact analysis before H7 execution); items 8 and 9 cover QA N1; constraint line present; element 11 reads "items 1 to 9". Diff against f278035 shows only these additions. Test `test_h7_disclosures_7_to_9`. |
| Scenarios, scoring, criteria, single-claim policy unchanged | met | Diff touches only 7 files, all under `docs/`; none define scenarios or scoring. Test `test_scope_no_heldout_or_rule_files_touched`. |
| No heldout access | met | No `evaluation/heldout` path in the diff or in the ML report. Not provable beyond the diff and report. |
| List documents still needing the label | met | See below. |

## Documents still needing the label (not on this branch)

- TR-2-V: `reports/TR-2-V-ml-agent.md`, `TR-2-V-qa.md`, `TR-2-V-evaluation-specialist.md`, `TR-2-consolidated.md` on `ml/TR-2-V` and `gate/TR-2-V-eval`/`gate/TR-2-V-qa`; plus `tr2v/` data.
- TR-1: `reports/TR-1-ml-agent.md`, `proposals/TR-1-training-spec.md` (`ml/TR-1`), `TR-1-eval.md` (`gate/TR-1-eval`), `TR-1A-eval.md`, `TR-1A-qa.md`, `TR-1A-training-report.md` (`ml/TR-1A`, `gate/TR-1A-*`). `docs/final/orchestration/TR-1-CONSOLIDATED-REPORT.md` is on `main`.
- TR-2-I eval and QA: `reports/TR-2-I-eval.md`, `TR-2-I-qa.md` (`gate/TR-2-I-eval`, `gate/TR-2-I-qa`).
- Also TR-2-R reports (`ml/TR-2-R`, `gate/TR-2-R-*`) and `docs/final/RL_POLICY.md` / `TRACKER.md` copies on those branches, if they carry TR numbers.

## Findings

- N1 (minor, wording) `MACROS.md`: the label sits in the TR-2-I section only and says "every ... number in this document"; earlier sections hold no TR results, so it is accurate but the scope phrase is slightly broader than the placement. No action required.
- N2 (minor) The brief says "TR-1 consolidated" lives with the reports; it is at `docs/final/orchestration/TR-1-CONSOLIDATED-REPORT.md` on main, and TR-2 consolidated is `reports/TR-2-consolidated.md` on ml/TR-2-V. Both need the label when they land.
- N3 (note) Figures (19/408, 147/10/3) were checked for consistency with the brief and the consumed report only; I did not re-run the measurement (documents-only task).

## Checks run

`uv run pytest -q tests/test_pt2_doc_qa.py tests/test_e1_i_docs.py tests/test_t41_docs.py tests/test_t41_fix2_docs.py tests/test_eval_t08fix1_docs.py`: 34 passed (load average about 3.7 at start). Full suite not run (brief: targeted only).

## Not checked

Full suite; re-measurement of the 19/408 and 147/10/3 figures; branches other than the labelled files.
