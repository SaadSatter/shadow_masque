# T18 Student decision: original handoff, evidence, G4 requirement check, proposed decision

**DRAFT for Saad's review. Nothing here is signed, and nothing is a Student decision.** The only words attributed to Saad are quotations from his recorded decisions, each with its row number. Prepared 2026-12-13 under decision #341 (Saad's text is in `DECISION-340-G4-PUBLICATION-2026-12-13.md`, section 3: "For T18, provide the original handoff, its evidence and a proposed Student decision for my review. Determine whether T18 is required for G4 given the completed T43 chain. Do not sign anything on my behalf.").

Paths are relative to `docs/final/orchestration/` on the development repository unless marked "official". Commit ids are the ones the committed records cite; I confirmed with `git cat-file` that every development commit id named in section 2 exists.

## 1. The original handoff

- Official: `agent-team/handoffs/2026-11-24-qa-eval-to-tech-T18.md` at tag `gold` (tag object 02f224a, commit f5c2cc064372c4e64ae502b97bb06498396e8bf8). Added to official by commit 76d2039 ("Tailor tech and QA roles, add T18 handoff, README, CI test step").
- Development source: `handoff-drafts/2026-11-24-qa-eval-to-tech-T18.md`. I compared the two with `diff`. They are byte-identical, so the official copy still carries the dev text: its header says "Draft. The orchestration repository holds it until `agent-team/` exists in the official repository", and its **Student decision** section holds only the comment `<!-- Saad writes this section in his own words. Agents leave it empty. -->`.
- Its header: `from: qa`, `to: tech`, `column: prototype`, `date: 2026-11-24`. It names two roles, QA (with Evaluation) and Tech.

The handoff text, unchanged:

```
---
from: qa
to: tech
column: prototype
date: 2026-11-24
---

# Handoff: QA (+ Evaluation) → Tech. T18 room codes: one room's error stops every room

Draft. The orchestration repository holds it until `agent-team/` exists in the
official repository. T03 then copies it to
`agent-team/handoffs/2026-11-24-qa-eval-to-tech-T18.md`.
**Student decision** is Saad's to write. No agent fills it (Saad, 2026-11-26, option A).

## Route

Tech Lead (T18, report `reports/T18-tech-lead.md`@a3e96b4)
→ QA, Gate 1 (`reports/T18-qa.md`@7f3525e on `gate/T18-qa`, ACCEPT WITH NOTES)
→ Evaluation Specialist, Gate 2 (`reports/T18-evaluation-specialist.md`@f4dc475 on `gate/T18-eval`, ACCEPT WITH NOTES)
→ Saad (decisions #62, #63, `DECISIONS-2026-11-24.md`)
→ Tech Lead (T18-fix1, brief `tasks/T18-fix1.md`).

## Findings handed over

- **EVAL-T18-1 (minor, strict xfail):** an exception in one room's `on_finish` (for example an unwritable `--trace-dir`) escapes `pump()` and stops every room on the server.
- **QA-T18-1 (minor, strict xfail):** `normalize_code` reads the ligature "ﬀ" as "FF".
- Observations: room cap 50 against a measured safe level of about 40 rooms on the M4; room creates are not rate-limited; "full" versus "No room" tells a guesser that a code exists.

## Acceptance criteria for the follow-up (T18-fix1)

An error in one room's finish or trace write is logged and contained to that room; every other room keeps ticking; EVAL-T18-1's strict xfail passes and its author removes the mark at Gate 2.

## Follow-up evidence

T18-fix1: QA Gate 1 3124e13, Evaluation Gate 2 2062af4 (ACCEPT WITH NOTES), integrated at Gate 3 as `orch/reviewed` b2203c3; on `main` since PR #11 (a93d36a). Session record `docs/agent-sessions/T18-fix1-room-error-boundary.md`.

Saad's recorded answers at the time (AskUserQuestion, verbatim): #62 "Its fine the way it is"; #63 "let's add the server crash fix".

## Student decision

<!-- Saad writes this section in his own words. Agents leave it empty. -->
```

One observation about the handoff itself, not a change to it: unlike the G2/G3 handoff `2026-11-24-qa-to-tech.md`, it has no `## Use`, `## Produce`, `## Accepted when` or `## Evidence` headings (the course template has them). Official `team validate` does not check those headings or the Student decision section (`team/validate.py` at `gold` has no test on either; the official dry run on `release/G4-OFFICIAL-DRY` 6b0aceb reported "agents=3 origin_notes=1" with no warnings, REVIEW_LOG 2026-12-13).

## 2. Evidence (each item cited)

### 2.1 The task chain

| Step | Record | Commit | Verdict or result |
| --- | --- | --- | --- |
| Request | Saad's chat request, item 1: "When performing online play, let's use a room code" | `DECISIONS-2026-11-24.md` addendum "Tue 2026-11-24, night", coordination commit 53e7ece | decision #52 "Many rooms, 4-letter code (Recommended)" |
| Tech Lead | `reports/T18-tech-lead.md` | first pass d643007 (tests 24320d0, work e30d868); amended a3e96b4 (tests de044ee, work 6bb906a) | first pass `2 failed, 1345 passed, 12 skipped, 2 xfailed`; after #56/#57 `1350 passed, 12 skipped, 2 xfailed, 2 warnings` (REVIEW_LOG 2026-11-24 rows) |
| Saad on the TL report | `DECISIONS-2026-11-24.md` #56, #57 | 5e0025e (brief amendment) | see section 4 |
| QA Gate 1 | `reports/T18-qa.md` | 7f3525e on `gate/T18-qa`, reviewed 6bb906a | ACCEPT WITH NOTES; 9 passed, 1 strict xfail (QA-T18-1) |
| Evaluation Gate 2 | `reports/T18-evaluation-specialist.md` | f4dc475 on `gate/T18-eval` | ACCEPT WITH NOTES; no leak across rooms or seats (REVIEW_LOG 2026-11-24 Gate 2 row); raised EVAL-T18-1 |
| Gate 3 | REVIEW_LOG 2026-11-24 "**Gate 3**" row | `orch/reviewed` 6a4b8b5, then fc02687 | closed (STATUS.md line 117) |
| Saad on the findings | `DECISIONS-2026-11-24.md` #62, #63 | brief `tasks/T18-fix1.md` @ d5f51d4, dispatch 8dfc1bb | see section 4 |
| T18-fix1 Tech Lead | `reports/T18-fix1-tech-lead.md` | work 057504c, report f49b9dd | first suite run without `--extra play`: `1 failed, 1365 passed, 15 skipped, 3 xfailed`, the failure being the expected strict XPASS (REVIEW_LOG 2026-11-25) |
| T18-fix1 QA | `reports/T18-fix1-qa.md` | 3124e13 on `gate/T18-fix1-qa` | ACCEPT WITH NOTES; `1 failed, 1381 passed, 12 skipped, 3 xfailed` (the expected EVAL-T18-1 XPASS) |
| T18-fix1 Evaluation | `reports/T18-fix1-evaluation-specialist.md` | 2062af4 on `gate/T18-fix1-eval` | ACCEPT WITH NOTES; clean tree `1384 passed, 12 skipped, 4 xfailed`; EVAL-T18-1 closed; new minor EVAL-T18-2 (below) |
| Gate 3 | REVIEW_LOG 2026-11-25 T18-fix1 Gate 3 row | `orch/reviewed` b2203c3; on `main` via PR #11 (a93d36a) per the handoff's own text | closed (STATUS.md line 118) |

Session records: `docs/agent-sessions/T18-room-codes.md`, `docs/agent-sessions/T18-fix1-room-error-boundary.md`.

### 2.2 Findings and what happened to each

| Finding | Severity and source | Outcome in the record |
| --- | --- | --- |
| EVAL-T18-1, one room's `on_finish` error stops every room | minor, strict xfail, `reports/T18-evaluation-specialist.md` | fixed by T18-fix1 on Saad's #63; xfail mark removed by its author at Gate 2 (REVIEW_LOG 2026-11-25) |
| QA-T18-1, the ligature "ﬀ" read as "FF" | minor, strict xfail, `reports/T18-qa.md` | left as built on Saad's #62 ("QA-T18-1 stays a strict xfail") |
| Room cap 50 vs measured safe about 40; creates not rate-limited; "full" vs "No room" | observations | left as built on Saad's #62 |
| EVAL-T18-2, a room that fails mid-tick ends without telling its players; a persistent error logs every tick | minor, `reports/T18-fix1-evaluation-specialist.md` lines 54 and 71, strict xfail | STATUS.md line 153 asks "Fix it in a small follow-up? (Recommended by Gate 2.)". I found no decision row answering it (searched `DECISIONS-*.md`, `STATUS.md`, `REVIEW_LOG.md` for "EVAL-T18-2", "T18-2", "mid-tick"). **No recorded decision.** The handoff does not mention this finding either |

## 3. Is a T18 Student decision required for G4?

**Short answer: no. The record does not support calling it required, and the course text I checked does not ask for it.** It is optional, and it is Saad's choice. The reasons, each with its source:

1. **The G4 rule.** Official `team/README.md` at `gold`, line 7 (the same text is `FINAL_REQUIREMENTS.md` lines 47 and 79 in the working checklist): "**G4 (recording Monday, December 14, 11:59 p.m.):** direct at least three production agents, at least one of them added with an origin note; run at least one chain of three roles (two handoffs, each with your decision); and revise at least one agent because a handoff exposed a weakness. Your in-game agent is separate." The G2/G3 rule in the line before it is: "tailor both starters to your game, and pass one handoff between two agents with your decision recorded on it." `FINAL_REQUIREMENTS.md` line 46 says the same for G2/G3: "two tailored starter agents and at least one routed handoff with student decision." Neither text says every handoff in `agent-team/handoffs/` needs a decision, and neither names T18.
2. **T18 is not part of the G4 chain.** It is one QA/Evaluation to Tech handoff from 2026-11-24, so it spans two course roles (`qa` and `tech`). The G4 chain must span three roles. The chain Saad chose in decision #218 ("Use T43 (Recommended)") is Tech Lead (da00e71) to QA (91aaa92) to Bug Fix (a518c71) to QA (ec1267c), indexed in official `agent-team/external-agents.md`. T18 plays no part in it and cannot stand in for a missing link of it, because QA to Tech twice is still two roles (the readiness audit made the same point: "both QA to Tech = two roles", `reports/G4-readiness-audit.md` item 5, on branch `audit/G4-readiness`).
3. **The G2/G3 requirement is already met by a different file.** The routed handoff with a decision is `agent-team/handoffs/2026-11-24-qa-to-tech.md` (T02 to T01, R-V23 re-review); Saad wrote its decision, recorded in decision #120 ("Saad wrote his Student decision in `handoff-drafts/2026-11-24-qa-to-tech.md`"), and the official README names it as G2/G3 deliverable 4.
4. **The project's own earlier determination agrees.** The review packet row P6 says: "open; not needed for G4 if the T43 chain is used (#218); Saad's choice whether to fill or leave" (`drafts/G4-SAAD-REVIEW-PACKET.md` line 59). The final audit lists it as I-36 (severity M) with the fix "Saad writes the decision or marks it 'no decision recorded'; agents must not write it" (`reports/G4-FINAL-AUDIT-requirements-auditor.md` on branch `audit/G4-FINAL-AUDIT` d5b568e, item I-36 and its action list line "T18 handoff Student decision (I-36): only he writes it").

**Where the picture is not clean, so you can weigh it.**

- The course tool counts every file in `agent-team/handoffs/` as a handoff. A grader who opens the T18 file will see an empty Student decision under a header that says "Draft". Nothing in `team/validate.py` fails on that, but it is visible. The final audit rated it M for that reason.
- The audit's row 11 ("Chain of three roles, two handoffs, each with the student's decision") is **PARTIAL**, not met. The reasons it gives are about the T43 chain, not T18: the tool sees one representable handoff only; no `agent-team/handoffs/...tech-to-qa-T43.md` exists officially; the T43 reports say "Student decision required: None"; and the packet records that no decision about the H1 or H3 report itself is recorded. Filling in T18 does nothing for that gap. I am flagging it because it is the real G4 chain risk, and it is a different question from T18.
- Saad signed the packet as a whole (#325, "Record the student-decision packet as fully signed"), which includes section 3.2 with the T43 decisions. I did not re-read what he signed beyond that record.

**Options for you (not recommendations to sign):** (a) leave the T18 Student decision empty, as an older G2/G3-era handoff outside the G4 chain; (b) fill it using the proposed text in section 4, in your own words; (c) write one line such as "no decision recorded", which is the form the audit suggests. Any change to the official file needs a documentation commit on official `main`, which decision #341 routes through an official docs PR that you approve. The tag `gold` stays where it is (#340: "Both existing gold tags must remain unchanged").

## 4. PROPOSED Student decision (not signed; for Saad's review)

**PROPOSED. Not a Student decision until Saad writes or adopts it in his own words and signs it.** I have not written this in his voice. Every sentence below is either one of his recorded quotations, with its decision number, or a neutral pointer to a record. Where the record is silent, the line is left blank.

| Handed-over finding | Recorded decision (Saad's words, quoted) | Row | Effect recorded |
| --- | --- | --- | --- |
| Room codes, many rooms | "Many rooms, 4-letter code (Recommended)" | #52, `DECISIONS-2026-11-24.md`, AskUserQuestion, 2026-11-24 | Player 1 gets a 4-letter code; player 2 types it; task T18 |
| T18 report: old CLI test pins the code-less lobby | "Keep a code-less default room" | #56, same file | server keeps one default room entered by a code-less join; the old T13 test stays unchanged and passing |
| T18 limits | "Accept all (Recommended)" | #57, same file | 10 failed joins per connection per minute; at most 50 rooms; expiry 10 min with no second player or 15 s after both seats are gone |
| Room cap 50, creates not rate-limited, "full" vs "No room", ligature QA-T18-1 | "Its fine the way it is" | #62, same file; chat after T18's Gate 3, 2026-11-24 | all stay as built; QA-T18-1 stays a strict xfail |
| EVAL-T18-1, one room's `on_finish` error stops every room | "let's add the server crash fix" | #63, same file | task T18-fix1; the finding closed at Gate 2 (2062af4) and Gate 3 (b2203c3) |
| EVAL-T18-2, a failed room ends silently for its two players | (no recorded decision) | none found | Saad's answer: ______________________________ |

The verbatim chat sentence that produced #62 and #63, from `DECISIONS-2026-11-24.md`: "Its fine the way it is, let's add the server crash fix".

**Blank for Saad.** What I decided about this handoff, and why, in my own words:

```
(Saad writes here. Left empty on purpose.)
```

**Whether to fill it at all:** (a) leave empty / (b) fill / (c) "no decision recorded". Saad's choice: ______

Note on the record, so nothing is overstated: the table shows the decisions Saad recorded as AskUserQuestion answers and one chat sentence on 2026-11-24. They are decisions about T18's behaviour and findings. They are not a statement of why, and they do not say whether he read the QA and Evaluation reports. (`DECISIONS-2026-11-26.md` #116: the orchestrator gave a sample of #62 and #63 reasoning in chat only, and it is not recorded as his; #116 text: "tell me a sample of what #62 and 63 reasoning would be, and then give me the file path to fill it in".)
