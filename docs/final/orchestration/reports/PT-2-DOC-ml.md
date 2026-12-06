---
handoff_id: HO-PT-2-DOC-ml-agent
task_id: PT-2-DOC
date: 2026-12-05
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-2-DOC.md@60e47e9; reports/PT-2-eval.md@a488ea1; proposals/H7-authorisation-package.md@f278035 (QA N1 from reports/H7-PKG-qa.md@32e7c8e)
source_branch: ml/PT-2-DOC
source_commit: cfece1ed1583ac4a8c90ae0dba2f63840b93d3c2
reviewed_commit: n/a
verdict: n/a
scope: evidence labelling, PT2_IMPACT.md, H7 package disclosures (documents only)
next_action: QA then Evaluation Specialist
student_decision_required: yes (re-measure TR-1 and TR-2 on one engine commit, or keep old-rule labels; unchanged from PT-2-eval)
---

# PT-2-DOC: ml-agent report

Status: done. Documents only. No training, no heldout access, no number, scenario, scoring or criterion changed.

## Work completed
1. Added the line "Measured under the previous combat rule (before R-V22a, #228)" (blockquote, pointer to PT2_IMPACT.md) to the TR-1/TR-2 development-result documents present on scroll: `reports/TR-2-I-ml-agent.md`, `proposals/TR-2-intervention.md`, `docs/final/MACROS.md` (TR-2-I section), `docs/final/RL_POLICY.md`. Not present on scroll afddd45, so not labelled: the TR-2-V reports, `TR-1-CONSOLIDATED-REPORT.md` and the TR-2-I eval reports (they live on other branches; label them where they land). Historical text kept, no number changed. `tr2i/` data files untouched.
2. New `docs/final/PT2_IMPACT.md`: 19 of 408; 391/10/7 unchanged; Gate 2 subset 147/10/3; R-V22a mechanic; cross-version limitations; accepted T44 replay coverage loss (#232); explicit statement that unchanged aggregates do not show the six TR-2 criteria hold; D2 qualifier (about 37.0 vs 38.5 percent) preserved.
3. H7 package (only that file, from f278035): disclosure 7 per #234, plus 8 and 9 for QA N1 (no development result as H7 evidence; only the worker Saad names opens H7 files); constraint that C must descend from f1b3c13; element 11 now reads items 1 to 9.

## Checks
Targeted: `tests/test_e1_i_docs.py tests/test_t41_docs.py tests/test_t41_fix2_docs.py tests/test_eval_t08fix1_docs.py`: 28 passed. Tests reading MACROS/RL_POLICY (`test_gate_T07fix1_qa, test_gate_t05_qa_probes, test_gate_w3_eval_T07_probes, test_macros, test_t44c1_qa, test_versus_baseline`): 119 passed. Full suite not run (another process runs it).

## Notes
- Label wording around the required phrase is mine; the phrase itself is verbatim.
- The H7 package stays a proposal; C, F and key path remain pending.
