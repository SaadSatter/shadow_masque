---
from: tech
to: qa
column: production
date: 2026-12-13
---

# Handoff: Tech Lead → QA. T43, the disguise-specialist scripted opponent (`baseline-disguise`)

**Retrospective documentation, written on 2026-12-13.** The handoff itself took place on 2026-12-02. No note in this format existed at the time: the Tech Lead's handoff was the development repository's report `docs/final/orchestration/reports/T43-tech-lead.md` (commit `da00e71`, 2026-12-02 21:38:47 -0500). This file was prepared afterwards, from the dated records listed under Evidence, to place that handoff in `agent-team/handoffs/`. It is not a contemporaneous note, its `date` is the day it was written, and it adds no fact that the dated records do not hold. Nothing here says what anyone read or thought at the time. The development repository is `SaadSatter/shadow_masque`; every `path@commit` below is in it.

## Use

What the Tech Lead handed to QA (from `reports/T43-tech-lead.md@da00e71`, code at `65f8fde`, branch `task/T43`):

- A new scripted rival, `baseline-disguise` (`agents/disguise_baseline.py`), a subclass of baseline-4's policy with its own disguised branch. It is selectable by name in `agents/modes.py`, the server `--rival` option and the web bridge and `?play=` query, with no default changed.
- Baseline-4 unchanged byte for byte, pinned by three SHA-256 hashes and by input traces from four fixed starts taken at the base commit `aa2c0dd`.
- Failing tests first (`9cac308`), then the module and registrations (`65f8fde`); three recorded episodes under `docs/final/orchestration/evidence/T43/`.
- The report's own disclosed gap: `tools/web/build.py` (not in the brief's write set) did not list the new module, so the hosted build would not load it (Known limitation 1; finding "minor").
- The report's other findings: weak evidence for "takes a uniform early", inherited SEARCH pacing, the draw range unchanged.

## Produce

QA's review of `task/T43` at `da00e71`: each of the brief's nine acceptance criteria checked, behaviour re-measured on tuning and validation starts, the information boundary checked, a verdict, and, on a reject, a defect handoff to the Bug Fix Agent.

## Accepted when

The nine criteria of the brief `docs/final/orchestration/tasks/T43.md@fb9a410` (QA's report cites the same file at `ecac198`; the content is identical). In short: `baseline-disguise` plays the disguise game; baseline-4 is unchanged byte for byte; no engine, observation or action-contract change; it sees only its own seat's observation; it is selectable by name wherever baseline-4 is (runner, server `--rival`, web `?play=`) with defaults unchanged; its behaviour differs from baseline-4 on the same tuning or validation seeds; two to three recorded episodes are committed; failing tests were committed first; the full suite ran once at the end. Per decision #194 the standard for the opponent is strategic diversity, not dominance over baseline-4.

## Evidence

All dated records; times are New York (ET).

- Brief: `docs/final/orchestration/tasks/T43.md@fb9a410` (2026-12-02 21:19:11 -0500).
- Tech Lead report: `docs/final/orchestration/reports/T43-tech-lead.md@da00e71` (2026-12-02 21:38:47 -0500). Full suite at `65f8fde`: 2810 passed, 33 skipped, 6 xfailed in 475.94 s. Its "Student decision required" section says "None."
- QA report and verdict: `docs/final/orchestration/reports/T43-qa.md` and `T43-qa-defects.md@91aaa92` (2026-12-02 22:43:53 -0500): REJECT on one major defect, QA-F1 (the hosted archive lacks `agents/disguise_baseline.py`); acceptance criteria 1 to 4 and 6 to 9 met, criterion 5 not met for the hosted web build; three minor findings F2 to F4. Suite at QA's commit: 2823 passed, 33 skipped, 7 xfailed in 499.05 s.
- Repair and re-check (later links of the chain, not this handoff): Bug Fix `a518c71` (2026-12-02 23:37:59 -0500), QA re-check `ec1267c` (2026-12-03 00:03:06 -0500, ACCEPT WITH NOTES); Evaluation Specialist `07a141e` (ACCEPT WITH NOTES, 2026-12-03); Gate 3 closed in `REVIEW_LOG.md` (2026-12-03).
- Saad's decisions on T43 are listed under Student decision, and in `docs/final/orchestration/DECISIONS-2026-11-28.md` rows #187, #188, #194, #201, #202, #218.
- Not claimed: this note does not claim the handoff carried a Student decision at the time. The report records none.

## Student decision

<!-- Intentionally blank. Saad has not recorded a decision on this handoff.
     Proposed wording, built only from his recorded decisions, is in the development repository:
     docs/final/orchestration/drafts/T43-H1-DECISION-DRAFT.md (section "PROPOSED Student decision").
     It is for him to edit, sign or strike. Do not fill this field on his behalf. -->
