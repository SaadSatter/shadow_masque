# G4-T43-HANDOFF — Tech Lead: the missing T43 Tech Lead→QA handoff note and the H1 materials for Saad's decision

Decision #342. Documentation only. Work on branch `drafts/G4-T43`, created from dev main, in your own worktree. Push it, but open no PR.

## Context
- T43 is the selected G4 three-role chain (#218): Tech Lead → QA → Bug Fix → QA. The chain's commits are da00e71, 91aaa92, a518c71 and ec1267c (official `agent-team/external-agents.md:21-26`).
- The audit found the gap: there is no official `agent-team/handoffs/…tech-to-qa-T43…` note, the T43 reports say no Student decision is required, and no decision of Saad's on the H1 report is recorded (audit b7b5cee, row 11; G4-SAAD-DRAFTS2 report 5fe54c8).

## Produce
1. **Draft official handoff note.** File: `docs/final/orchestration/drafts/official/agent-team-handoffs-<date>-tech-to-qa-T43.md`.
   - Follow the format of the existing official handoff notes, such as `2026-11-24-qa-to-tech.md`, and of `team/README.md`.
   - Build it only from the dated contemporaneous T43 records. Cite each by commit and date: the brief, the Tech Lead report, the QA report, and the decisions #194, #201, #202 and #218.
   - Mark it plainly as **retrospective documentation written on 2026-12-13**, citing those records. Never date it as if it were written at the time.
   - Leave the Student decision field **blank**, with a pointer to the proposal file.
2. **Materials for Saad's decision.** File: `docs/final/orchestration/drafts/T43-H1-DECISION-DRAFT.md`, containing:
   - the H1 report: what it is, its commit, its date, and where it lives;
   - its acceptance criteria, quoted from the brief;
   - the findings, from the QA and Bug Fix reports, with verdicts;
   - Saad's recorded decisions on T43, quoted with their row numbers;
   - a **PROPOSED** Student decision for the Tech→QA handoff, built only from those quoted decisions, with blanks where no recorded words exist;
   - a clear split into two labelled sections: "Contemporaneous record" (dated then) and "Retrospective documentation" (written 2026-12-13).
3. Check whether `python -m team validate` accepts the draft note format. Use a throwaway clone of the official repository with pushing disabled, add the note there temporarily, run validate, and report the output. Do not push anything to the official repository.

## Output
Commit and push `docs/final/orchestration/reports/G4-T43-HANDOFF-tech-lead.md`. Do not touch the main checkout's working tree.
