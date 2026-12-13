---
handoff_id: HO-G4-DRAFTS-tech-lead
task_id: G4-DRAFTS
date: 2026-12-12 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/G4-DRAFTS.md@4f55349; decision #308 (message from the coordinator, main @ 619b256); reports/G4-PKG-auditor.md@0a90df2; reports/G4-PKG-r1-auditor.md@6976c71; reports/G4-AUDIT-2-auditor.md@9a3bbaf
source_branch: release/G4-gold
source_commit: see the commit that holds this file (git log release/G4-gold -1); base 4f55349 fast-forwarded to main d6f8ee7 so the cited files exist
reviewed_commit: n/a
verdict: n/a
scope: documentation only: the review packet of drafts for Saad
next_action: QA checks the packet for fabricated quotes, approvals, playtests or CI; Saad reviews
student_decision_required: yes
---

# G4-DRAFTS: tech-lead report

Status: done (documentation only).

## Work completed
Wrote `docs/final/orchestration/drafts/G4-SAAD-REVIEW-PACKET.md`: inventory of placeholders (16 rows); first-person origin notes for the Bug Fix Agent and the ML Agent; the T43 chain with per-handoff evidence and drafted Student decisions; the R-C QA revision with before/after text, an applying diff and rationale; draft `other-roles.md` lines and the companion limitation statement; scope trade-offs, accepted defects, TR-3 exception wording, the P02 mapping, the Gold approval request, Hold conditions; one Approvals-needed table. Also saved the R-C patch as `docs/final/orchestration/drafts/G4-RC-qa-image-rule.diff` (`git apply --check` passes at d6f8ee7; not applied). No QA, agent, engine, test or code file was edited.

## Paths
- `docs/final/orchestration/drafts/G4-SAAD-REVIEW-PACKET.md`
- `docs/final/orchestration/drafts/G4-RC-qa-image-rule.diff`
- this report

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Inventory with path@commit | yes | packet section 1 (16 rows) |
| 2 | A. Bug Fix origin note, with the auditor's caveat | yes | section 2.1; caveat kept (and #93 is flagged as not QA-caused) |
| 2b | ML Agent origin note (#308) | yes | section 2.2 |
| 3 | B. T43 chain, per handoff, with Saad-saw evidence | yes | section 3; "no record found" where none |
| 4 | C. QA revision, before/after, official qa.md, effectiveness | yes | section 4 |
| 5 | D. other voiced sections incl. TR-3, playtest frame, Gold, Hold | yes | section 6 |
| 6 | Coverage map draft (#308) | yes | section 5 (source lines; the map itself is generated) |
| 7 | P02 facts only from his record (#308) | yes | section 6.4 |
| 8 | Approvals table last (#308) | yes | section 7 |
| 9 | No fabricated approvals, playtests, CI or quotes | yes | every quote copied from the decision rows; inferences marked |

## Tests run
```
uv run --frozen --all-extras pytest -q -p no:cacheprovider      (documentation-only change)
2396 passed, 10 skipped, 5 xfailed, 2 warnings in 714.78s (0:11:54)   [run with -x; at base d6f8ee7 plus the new docs; uv present]
```

Scope check: `git diff --name-only 4f55349..HEAD` is listed under "Scope check" below.

## Findings (things Saad should know)
- [major, process] The QA revision R-C was never made on any ref, so there is nothing to verify; the image rule reached QA only through briefs and `EVIDENCE_STORAGE.md`. The auditor's draft said "Never commit image files"; #202 says "I do not want a categorical ban on screenshot evidence". My text keeps screenshots welcome and only keeps them out of git. [INFERRED — confirm]
- [minor] `docs/final/orchestration/agents/qa.md:55-56` still routes fixes "through the orchestrator to the Tech Lead" (stale after ARCH-2). Not part of R-C; offered separately.
- [minor] The auditor's `git ls-files '*.png'` check would list the 46 tracked art files; replaced with an added-files diff.
- [minor] The packet's TR-3 statement must not be used until TR3-DEFAULT passes (#306); main is still TR-2 default (G4-AUDIT-2 section 5.1).
- [minor] The "TR-2 passed its criteria earlier" sentence is unsourced; the control's C1 is 116 against 148. Flagged in the packet.
- [minor] The friction rationale #195 calls "previously provided" is not in any committed file I read.
- [note] #93 is a playtest bug, not a QA finding; the packet says so and offers the T41/T20 pair.

## Known limitations
- Did not run `python -m team validate` or `render` (source-read only, per the auditor).
- Did not search all 992 local branches or any transcript.
- The first-person drafts are proposals; the statements that Saad did not read a report are marked [INFERRED — confirm].

## Unresolved findings
None from a reviewer.

## Requested next action
Commit to review: see source_commit on `release/G4-gold`
What changed: new drafts only; no code, test, agent or QA-instruction change.
How to check it: read the packet; spot-check each quoted decision row (`grep -n '^| 194 \|^| 202 \|^| 218 \|^| 300 ' docs/final/orchestration/DECISIONS-2026-11-28.md`), the T43 shas (`git show da00e71 91aaa92 a518c71 ec1267c --stat`), and `git apply --check docs/final/orchestration/drafts/G4-RC-qa-image-rule.diff`.
What I am unsure about: which two origin links Saad prefers; whether the #187/#192 link to T43 is right; the 80-branch image check coverage; wording of 6.3.
Touches the knowledge boundary or AI seat: no (documentation only; Gate 2 does not apply).

## Student decision required
Yes: every item in packet section 7. Never answered here.
