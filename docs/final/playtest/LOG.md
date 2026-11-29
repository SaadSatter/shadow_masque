# Shadow Masque playtest log

> **Proposal for Saad (answers CQ-6, "Playtest log format").** Drafted by the
> Evaluation Specialist subagent for task T11. Status: Approved by Saad 2026-11-27 (decision #126); frozen from this date — a change is a new version. Saad decides the
> format, writes or approves the hypotheses, and writes every interpretation.
> Status 2026-11-28: one external session has been run (2026-11-27, session XGJT, player P01; sections 2 to 4, 6, 7 and 9 are filled). The other tables stay empty on purpose until later sessions.

This log is the course's playtest log (FINAL_REQUIREMENTS section 5,
[R]: hypotheses, consent, anonymous observations before interpretation,
build/config versions, changes, verification and future recommendations).
It is started for G2/G3 ("Initial Playtest Log") and updated at G4 and G5.
Materials: [`CONSENT.md`](CONSENT.md), [`PROTOCOL.md`](PROTOCOL.md),
[`QUESTIONNAIRE.md`](QUESTIONNAIRE.md),
[`OBSERVATION_TEMPLATE.md`](OBSERVATION_TEMPLATE.md). Raw sheets go in
`sessions/`, one file per session.

**Authorship.** Each section says who may write it. Agents may copy facts
(commits, counts from sheets and traces) into the factual sections and must
say so. Only Saad writes section 6 (interpretation) and decisions; nothing is
written in his voice by anyone else.

---

## 1. Hypotheses (written and committed before the first session)

Written by: Saad · Commit that froze them: `54445c2` (SaadSatter/shadow_masque `main`, last commit of 2026-11-27) · Date: 2026-11-27

**Test question (Saad, decision #150):** Can a first-time player understand and complete the core gameplay loop against the trained AI rival without external assistance?

Drafts for Saad to accept, change or reject (from the G1 configuration A7
and the GDD section 2 motivations; the AI rival is now the trained PPO
policy, decision of 2026-11-23 #3):

| Id | Hypothesis (draft) | Session | Measure (PROTOCOL section 3) |
|---|---|---|---|
| H1 | Players misidentify the disguised policy rival more often than the disguised scripted rival | B | Missed + false identifications per condition |
| H2 | Players rate rounds against the policy rival as more tense (1–7) than rounds against the scripted rival | B | R1 |
| H3 | Players can follow the core loop (take a uniform, blend, strike or trap, reveal) without help after one round | A | Sheet: UNI, RS/GS, STUCK, Q |
| M1 | Competition: a player asks for a rematch within 30 s of a round | A, B | `R30` |
| M2 | Mastery: after a loss, the player tries a different approach | A, B | `CA`, E1 |
| M3 | Thrill: at least one spoken reveal reaction per round with an encounter | A, B | `RV` |

The rival does not need to win, and no hypothesis needs to be confirmed.

## 2. Build and configuration per session

| Session | Build commit (full sha) | Launch command | Time limit (frames) | Baseline version | Policy weights hash | Seeds | Other config |
|---|---|---|---|---|---|---|---|
| 2026-11-27 XGJT | `main` cca7002 (pulled before the session; game code unchanged since PR #12 merge 4e20b83) | `uv run --extra online python -m server --playtest`, AI Model mode | 3600 | — (not used) | 80e4a1100fddbdbbb8a4504fc8f7a2aa1b6d8a28bb4b053519634d742b5aba4c (ppo-run-1) | 0 | telemetry on; logs `telemetry/2026-11-27/` (room XGJT, 1 duel, 0 fallbacks) |

Condition-code mapping for Session B (X/Y to rival type): sealed until the
tallies in section 5 are written; then recorded here with who sealed it.

| Sealed by (role) | Date sealed | Date opened | X = | Y = |
|---|---|---|---|---|
| | | | | |

## 3. Sessions and consent

| Session | Date | Gate | Type (A1/A2/R/B) | Player code(s) | External? | Consent read (time, by role) | Recording | Notes publishable | Completed / stopped at |
|---|---|---|---|---|---|---|---|---|---|
| 2026-11-27 XGJT | 2026-11-27 | G2/G3 | A1 (Human vs AI, trained PPO rival) | P01 | yes | yes; option (b) read and agreed (decision #130) | no (telemetry recorded to remake the recording) | yes | 1 duel (XGJT-001) |

Note on session 2026-11-27 XGJT: Session type A1 — tests H3 (core loop without help); H3 not assessed in this session. (Added 2026-11-28, decision #147.)

**Distinct external players across G2–G4** (course requires at least two):

| Player code | First session | Later sessions | External |
|---|---|---|---|
| P01 | 2026-11-27 XGJT | | yes |

## 4. Observations (before interpretation)

Written by: the observer (sheets), copied unchanged. One row per session
linking the sheet; key observations quoted from it, each with round and time.

| Session | Sheet | Key observations (verbatim from the sheet, with round and time) |
|---|---|---|
| 2026-11-27 XGJT | (no sheet committed) | Saad's playtest entry, verbatim: "The human player was able to identify the AI rival, and the AI was also able to locate the human player. The AI demonstrated strong combat abilities, particularly in disarming opponents and executing consecutive attacks. It was also effective at defeating scripted guards. The human player struggled to counter the AI's attacks and interrupt its attack sequences." |

## 5. Tallies

Written by: whoever counts (agent or Saad), naming themselves; every number
traceable to a sheet row or trace.

| Session | Round | Condition | Opportunities (decoy/solo) | Correct id | Missed | False id | Guard strikes, other intent | Unknown intent | Tension R1 | Fairness R4 | R30 (s) | CA | RV | Outcome |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | | | | | |

No-encounter rounds are listed with zero opportunities, not dropped.

## 6. Interpretation

Written by: Saad · Date: 2026-11-27

**Playtest Session — 2026-11-27** (Player code: P01 (confirm); Game mode: Human vs. AI (trained PPO rival)). Saad's words, verbatim:

> The trained PPO rival appears to be particularly effective in combat. However, its ability to repeatedly disarm and attack opponents may create an imbalance that makes combat frustrating for human players. Further playtesting should investigate whether players can develop effective counterstrategies or whether combat balancing is necessary.

(What the observations mean for each hypothesis; cite section 4 and 5 rows.)

## 7. Changes made because of playtests

| Finding (section 4/6 reference) | Decision (Saad, date) | Change | Commit / PR | Task |
|---|---|---|---|---|
| Combat balance (section 6, 2026-11-27 XGJT) | #147 (2026-11-28) | No change yet; the finding is an open question (§9) | | |

## 8. Verification of changes

| Change | How verified (test, trace, re-playtest session) | Evidence (commit, test output, session id) | Result |
|---|---|---|---|
| | | | |

## 9. Future recommendations

| Recommendation | Source (row) | For (gate or after the course) |
|---|---|---|
| Open question: "the PPO rival demonstrates strong combat abilities, but its disarming and attack sequences may create a combat balance issue. Further testing should investigate whether effective counterstrategies exist." (Saad's wording, `orchestration/inputs/G23_PRESENTATION_REQUEST.md`) | Section 6, 2026-11-27 XGJT | Beta (Alpha check A4: test plan) |

## 10. Protocol versions

| Version | Date | Change | Approved by Saad (date) | Sessions run under it |
|---|---|---|---|---|
| 0 (T11) | 2026-11-23 | Initial kit | 2026-11-27 (decision #126) | none |
