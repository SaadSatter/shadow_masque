---
handoff_id: HO-G4-DRAFTS-c1-bug-fix
task_id: G4-DRAFTS-c1
date: 2026-12-12 ET
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/G4-DRAFTS-qa.md@9fb4243
source_branch: fix/G4-DRAFTS-c1
base: ed841b5 (origin/release/G4-gold)
status: done
---

# G4-DRAFTS-c1: packet notes N1-N5

Files changed: `docs/final/orchestration/drafts/G4-SAAD-REVIEW-PACKET.md`, `docs/final/orchestration/drafts/G4-RC-qa-image-rule.diff`. Docs only.

| Note | Change |
| --- | --- |
| N1 | Section 6.2 row 1 and 6.3: the #300 and #303 summary text is now labelled "(recorded summary, row #n)" or unquoted. Only the strings Saad quoted in the row stay in quote marks ("Select Option 2 ...", "Preserve all nine original thresholds"). Lead-in changed to "as recorded. Quoted from you in row #300". |
| N2 | "linked to a change" replaced by unquoted "linked to a fix" (`G4-AUDIT-2` row 6, line 156, verified at 9a3bbaf). "clean in the main checkout" unquoted ("a clean main checkout"; STATUS line 671 says "local git-ignored playtest traces"). "triage findings and verify fixes" left as is: it is verbatim at `FINAL_REQUIREMENTS.md:62` (QA's parenthesis says so). |
| N3 | 8077c4a replaced in 2.1 and 4.1 by cddd4db (`fix/T43-c2`) and 43fbab1 (`fix/T44-c2`). Verified: both delete the PNG and add `browser-check.md`. |
| N4 | H1 "takes a uniform early" stance marked [INFERRED — confirm: not recorded; #194 asks for diversity], quotes removed. H3 "three changed lines" replaced by "a small change (one name added in build.py; diff +3/-1) [INFERRED — confirm the wording]". |
| N5 | Image list in the R-C diff (both hunks) and in the embedded copy of it and the official-repo line in the packet is now `.png .jpg .jpeg .gif .bmp .pal .dat`. The test comment line says the repo test checks .png/.pal/.dat/.bmp/.gif and `EVIDENCE_STORAGE.md` also bars .jpg. Line counts per hunk unchanged. `git apply --check` of the diff at origin/main e809708: exit 0. |

Also not done: N6 (cosmetic, left), N7 (unrelated load flake).

Tests: docs only; `tests/test_orchestration_config.py` run (result in the final message). No full suite, as instructed.
