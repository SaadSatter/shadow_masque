# Shadow Masque playtest log

> **Proposal for Saad (answers CQ-6, "Playtest log format").** Drafted by the
> Evaluation Specialist subagent for task T11. Status: Approved by Saad 2026-11-27 (decision #126); frozen from this date — a change is a new version. Saad decides the
> format, writes or approves the hypotheses, and writes every interpretation.
> Status 2026-11-28: one external session has been run (2026-11-27, session XGJT, player P01; sections 2 to 4, 6, 7 and 9 are filled). The other tables stay empty on purpose until later sessions.
> Status 2026-12-13 (version 1.1, approved by Saad in decision #339, Item 2 (verbatim): "Incorporate P02 into the consolidated Playtest Log using my approved observations, interpretation, triage, and verified launch record. Preserve P01 and distinguish internal QA verification from external playtest verification."): section 11 adds the second external session, P02. Sections 1 to 10 are unchanged except the one-row additions in sections 3 and 10 and the draft labels in section 1 (the hypotheses are Saad's and were approved with the kit, #126).
> Status 2026-12-14 (version 1.4): section 13 adds P04, a comparative playtest: the spike-aware scripted baseline `baseline-4-spk1` (present in Gold but not its default playable baseline), then TR-3; session 2026-12-14, about 01:00 ET, on Gold plus a local baseline-selection change (per Saad). P04 is not counted as an additional distinct external player (previous participation unconfirmed). P01 to P03 are unchanged.
> Status 2026-12-14 (version 1.3): section 12 adds the third external session, P03 (2026-12-13), a release verification playtest of the Controls-panel build `1023d542` (tag `gold-controls-panel`, commit `c19f500`); the P02 finding, the change and the P03 verification are linked in sections 7 and 8. P01 and P02 are unchanged.
> Status 2026-12-13 (version 1.2): section 11 now follows Saad's consolidated P02 record (session details, consent and procedure, questionnaire responses, two further triage rows). P01 and sections 1 to 9 are unchanged.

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

Approved and frozen by Saad 2026-11-27 (decision #126; label corrected 2026-12-13, text unchanged). Originally drafted for Saad to accept, change or reject (from the G1 configuration A7
and the GDD section 2 motivations; the AI rival is now the trained PPO
policy, decision of 2026-11-23 #3):

| Id | Hypothesis (approved, #126) | Session | Measure (PROTOCOL section 3) |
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
| P02 | 2026-12-11 (see section 11) | none recorded | yes (a friend of the developer, per Saad's record) |
| P03 | 2026-12-13 (see section 12) | none recorded | yes (a new external player, per Saad's record) |

P04 (section 13) is a comparative session; whether the participant played before is unconfirmed, so P04 is **not** counted as a distinct external player.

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
| P02 onboarding (controls explained and a playthrough demonstrated before play) and dive-kick timing (P02 E5, "difficult to time"); section 11 | Saad, 2026-12-13 (P03 record, section 2) | In-game Controls panel, available before and during online matches; gameplay, AI, weights and evaluation configuration unchanged | PR #87, merge `c19f500`, build `1023d542`, tag `gold-controls-panel` | Controls panel |

## 8. Verification of changes

| Change | How verified (test, trace, re-playtest session) | Evidence (commit, test output, session id) | Result |
|---|---|---|---|
| Controls panel (PR #87) | Internal: focused tests and two-seat browser check; full suite in CI on `c19f500` | `tests/test_online_controls_panel.py`; CI run 49211981243 (Python 3.11 and 3.12, each 4746 passed, 72 skipped, 49 xfailed) | pass (internal QA, not external verification) |
| Controls panel (PR #87) | External re-playtest with a new player on build `1023d542` | Session P03, 2026-12-13 (section 12) | Saad's assessment: pass (the player used the panel, reported no dive-kick difficulty and won the first match). P02 and P03 are different players, so the difference is not attributed to the panel alone (Saad's record, section 7) |

## 9. Future recommendations

| Recommendation | Source (row) | For (gate or after the course) |
|---|---|---|
| Open question: "the PPO rival demonstrates strong combat abilities, but its disarming and attack sequences may create a combat balance issue. Further testing should investigate whether effective counterstrategies exist." (Saad's wording, `orchestration/inputs/G23_PRESENTATION_REQUEST.md`) | Section 6, 2026-11-27 XGJT | Beta (Alpha check A4: test plan) |

## 10. Protocol versions

| Version | Date | Change | Approved by Saad (date) | Sessions run under it |
|---|---|---|---|---|
| 0 (T11) | 2026-11-23 | Initial kit | 2026-11-27 (decision #126) | none |
| 1.1 (G4-FINAL-FIX) | 2026-12-13 | Section 11 added (P02); one row each in sections 3 and 10; draft labels in section 1 corrected. P01 and sections 4 to 9 untouched | 2026-12-13 (decision #339) | P02 |
| 1.2 | 2026-12-13 | Section 11 updated to Saad's consolidated P02 record (session, consent and procedure, questionnaire, additional findings, triage rows 5 and 6) | 2026-12-13 (Saad) | P02 |
| 1.4 | 2026-12-14 | Section 13 added (P04 comparative session); header status line; note under section 3 | 2026-12-14 (Saad) | P04 |
| 1.3 | 2026-12-14 | Section 12 added (P03); one row each in sections 3, 7 and 10, two rows in section 8; 11.7 points to section 12 | 2026-12-14 (Saad) | P03 |

---

## 11. Version 1.1 update (G4, 2026-12-13): session P02

Added by the Tech Lead worker (task G4-FINAL-FIX) on Saad's approval in decision #339 (Item 2 (verbatim): "Incorporate P02 into the consolidated Playtest Log using my approved observations, interpretation, triage, and verified launch record. Preserve P01 and distinguish internal QA verification from external playtest verification."). Sections 1 to 10 above are unchanged except the edits listed in the version 1.1 row of section 10 (the header status line, the hypotheses label in section 1, one P02 row in section 3, and the new row in section 10). Authorship: sections 11.1 and 11.2 facts are copied from the sources named; 11.3 to 11.6 are Saad's text, copied verbatim and unedited from `docs/final/orchestration/PLAYTEST-P02-2026-12-11.md` (his record, pasted 2026-12-12 under decision #307; observations and interpretation signed 2026-12-13 under decision #324). No agent text is written in his voice here. Version 1.2 (2026-12-13): 11.1 and 11.3 to 11.6 now follow Saad's consolidated record, completed 2026-12-13 at the same path.

### 11.1 Session, consent and procedure (Saad's record, sections 1 and 2, verbatim)

| Field | Details |
|---|---|
| Date | December 11, 2026 |
| Milestone | G4 — Post-Alpha release playtest |
| Participant | P02 — external player, a friend of the developer |
| Prior experience | First-time Shadow Masque player |
| Session format | Remote online playtest |
| Location | Developer and participant connected from their respective homes |
| Duration | Approximately 30 minutes |
| Build | TR-3 playtest build |
| Feedback collection | Verbal feedback and follow-up questions |

> Before the session, I verbally explained consent Option A. The participant consented to the documentation of anonymized observations, gameplay recording and telemetry collection.
>
> I provided the full set of controls and demonstrated a playthrough before the participant began playing.
>
> The participant subsequently played independently against TR-3 without assistance during gameplay. They played multiple rounds, losing their first few attempts before eventually defeating the rival once.

Session row, in the format of section 3: 2026-12-11 | G4 (post-Alpha release playtest) | remote online session against TR-3, about 30 minutes (decision #301) | P02 | external: yes (a friend of the developer) | consent: Option A, read verbally by Saad before the session | completed: yes (multiple rounds; the player won once).

### 11.2 Build and configuration

Build commit `e7a3145a1ced376304ccfddbfc2f6643ce5a8ce5`; rival weights `rival_weights/tr3-run-1.json`, SHA-256 `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`; rival selection `SM_RIVAL=tr3`; engine seed 0; 3,600-frame duel limit (12 ticks per second); server banner build `d4d9b110`; Pyodide 0.27.7, Phaser 3.88.2, Playwright 1.49.1.

Telemetry: duel TLTB-001 (seat A, 813 frames, a loss for seat A) is P02's (Saad, 2026-12-13). The questionnaire answers in 11.3 are session-level verbal responses.

### 11.3 Observations (before interpretation; Saad's record, sections 3 and 4, verbatim)

- The player died to environmental spikes early in the playtest.
- As the player became more familiar with the combat mechanics, they successfully defeated a guard.
- The player was unable to defeat the TR-3 rival during their first few attempts.
- The player adapted their strategy by throwing swords and repositioning throughout the environment rather than relying exclusively on direct combat.
- The player eventually defeated the TR-3 rival.

Player feedback (Saad's section 3):

> The player found the game very fun but challenging. They described the AI rival as difficult to defeat because of its avoidance-oriented tactics combined with its ability to disarm opponents and fight effectively.
>
> The player found that adopting a longer-term strategy involving sword throws and movement around the environment helped against the rival.
>
> They also felt that the inclusion of traps and guards made the experience more interesting than a conventional one-on-one duel.
>
> The participant particularly appreciated the quick gameplay and interesting mechanics.

Questionnaire (Saad's record, section 5, verbatim; collected through verbal feedback and follow-up questions, describing the overall session rather than single rounds):

| ID | Question | Player response |
|---|---|---|
| R1 | How tense was the gameplay? | 6/10, using the player's stated scale. |
| R2 | Were you able to identify the rival when disguised? | It did not really matter because all guards could be considered enemies. |
| R3 | Why did you attack the guards? | To steal their uniforms or weapons. |
| R4 | How fair did the gameplay feel? | 7/7 — completely fair. |
| R5 | Would you like to play again? | Yes. |
| E1 | How did your strategy change from the first round to the last? | Shifted from direct combat toward throwing swords and repositioning to counter the rival's avoidance tactics. |
| E2 | What surprised you during gameplay? | The intricacies of playing around traps that could instantly kill a player. |
| E3 | How did the different rival types compare? | Not applicable — TR-3-only session. |
| E4 | Was the rival difficult to identify when disguised? | The rival gained little perceived advantage from disguising because all guards were considered enemies. |
| E5 | Was anything about the controls or screen confusing? | The dive kick was difficult to time and took some getting used to. |
| E6 | Additional feedback | Enjoyable quick gameplay, interesting mechanics, and environmental hazards that made combat more engaging. |

### 11.4 Interpretation (Saad's record, section 6, verbatim)

> The player's progression from dying to spikes and struggling against the rival to eventually defeating it suggests that the game rewards learning and strategic adaptation.
>
> I found it particularly encouraging that the player adjusted their playstyle in response to the AI's behavior. Rather than repeatedly attempting direct combat, they incorporated ranged attacks and repositioning into their strategy.
>
> Although TR-3 demonstrated avoidance-oriented behavior, I do not consider avoidance inherently undesirable. Both defensive and aggressive strategies are valid approaches within Shadow Masque. What matters is whether the rival presents a meaningful challenge while remaining beatable.
>
> The positive feedback regarding traps and guards also supports my design decision to make the environment an active component of combat rather than simply a backdrop for a duel.
>
> **Strategic adaptation:** The participant developed an effective counterstrategy without assistance during gameplay. Their fairness rating of 7/7 and willingness to play again suggest that the difficulty provided an engaging challenge.
>
> **Disguise effectiveness:** The participant treated guards as potential enemies rather than attempting to distinguish them from the rival. This suggests that the effectiveness of disguising depends on the player's approach to guard encounters.
>
> **Combat learnability:** The participant found the dive kick difficult to time. This highlights the learning curve associated with advanced combat mechanics.
>
> **Environmental strategy:** The participant's surprise at the instant-kill traps and positive feedback about environmental hazards support their role in creating a more strategically interesting combat experience.

### 11.5 Triage (Saad's record, section 7, verbatim)

| Finding | Player consequence | Classification | Owner | Disposition |
|---|---|---|---|---|
| Early deaths from spikes | Initial difficulty navigating hazards | Learnability observation | Design Lead | Retain and monitor |
| Difficulty defeating TR-3 | Multiple unsuccessful attempts before victory | Balance observation | Design Lead / Evaluation Specialist | Accept for release |
| Avoidance-oriented rival behavior | Encourages alternative combat strategies but may prolong encounters | AI behavior / balance observation | Evaluation Specialist | Accept with monitoring |
| Guards and traps | Adds variety and environmental strategy | Positive design validation | Design Lead | Retain |
| Reduced perceived disguise advantage | Less incentive to distinguish the rival from guards | Strategic depth | Design Lead | Proposed future investigation |
| Dive-kick timing | Requires practice to execute effectively | Combat learnability | Design Lead | Proposed future monitoring |

> No reproducible software defects were identified during this session. Consequently, no defect-specific reproduction procedure, corrective implementation, or post-fix verification was performed.

### 11.6 Student decision, verification and release recommendation (Saad's record, sections 8 and 9, verbatim)

> I recommend retaining the current TR-3 behavior based on this playtest. The player's eventual victory and adaptation to the rival's tactics provide qualitative evidence that the AI creates a challenging but achievable experience.
>
> I do not want to force the AI into an exclusively aggressive playstyle simply because avoidance makes it more difficult to fight. Defensive positioning and strategic retreat are legitimate combat strategies that players should also be able to exploit.
>
> However, I recognize that excessive avoidance could negatively affect match pacing. This remains a balance risk to monitor alongside the existing evaluation results.

> The player successfully defeated both a guard and the TR-3 rival during the session.
>
> No new fixes were requested or implemented as a direct result of P02. Therefore, this session provides qualitative release-playtest evidence, but not verification of a corrective change.
>
> The findings represent one external player's experience and should not be generalized to the entire intended audience or treated as overriding the quantitative TR-3 evaluation results.
>
> **Release recommendation:** No new release-blocking defects identified during P02.

### 11.7 Changes and verification (facts; kept separate)

- **Changes made because of P02 (section 7 of this log):** none.
- **External playtest verification (section 8 of this log):** P03 (2026-12-13, section 12) verified the Controls panel made after P02's onboarding and dive-kick feedback. The fixes listed in the next point were checked by P03 only at session level (Saad's record, section 5).
- **Internal QA verification, a different kind of evidence and not external playtest verification:** the dive-kick, spike and throw fixes made after Saad's own playtests were verified by QA reports (PT-DK-qa5, PT-6-impl-qa, RC4-THROW-fix2-qa) under `docs/final/orchestration/reports/`. Those reports test code, not a second external player.
- **Future recommendation (section 9 of this log):** Saad's own: monitor excessive avoidance and match pacing against the quantitative TR-3 evaluation results (11.6); investigate the reduced disguise advantage and monitor dive-kick timing (11.5).

---

## 12. Version 1.3 update (G4, 2026-12-14): session P03

Saad's record, copied verbatim from [`../orchestration/PLAYTEST-P03-2026-12-13.md`](../orchestration/PLAYTEST-P03-2026-12-13.md). Observations (12.2) are kept apart from his assessment (12.3) and interpretation (12.4).

### 12.1 Session and build (Saad's record, section 1)

| Field | Details |
|---|---|
| Date | December 13, 2026 |
| Milestone | G4 — Post-Alpha release verification |
| Participant | P03 — new external player |
| Duration | Approximately 15–25 minutes |
| Build | `1023d542` |
| Release tag | `gold-controls-panel` |
| Development commit | `c19f5004f76c183b127e99c331769c67a5fbc2c2` |
| AI rival | TR-3 (weights SHA-256 `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`, unchanged) |
| Feedback collection | Gameplay observations and verbal feedback |

Change under evaluation (Saad's record, section 2): the in-game Controls panel, PR #87, added after P02's onboarding and dive-kick feedback. Gameplay mechanics, combat rules, AI behavior, model weights and evaluation configuration remain unchanged.

### 12.2 Observations and feedback (before interpretation; sections 3 and 4, verbatim)

- The player referenced the newly available Controls panel while learning the game.
- The player adapted to the gameplay mechanics more quickly than observed during P02.
- The player successfully defeated the trained TR-3 rival on their first attempt.
- The player did not encounter the dive-kick difficulties reported during P02.
- The player did not experience the same difficulty defeating the AI rival as the previous participant.
- No specific software bugs were observed during the session.

> The participant found the game interesting and felt that the trained AI provided an engaging starting point for learning and experiencing the game.
>
> They also felt that the gameplay mechanics made the two-player experience more interesting.
>
> The participant did not report specific issues with the controls, dive-kick execution or AI difficulty. No additional suggestions were raised.

### 12.3 External verification results (Saad's assessment; section 5, verbatim)

| Verification area | Result | Observed evidence |
|---|---|---|
| Controls panel usability | Pass | The player referenced the panel and adapted to the gameplay. |
| Spike hazards and traversal | Pass | Reported as passing during the session; no specific issue observed. |
| Dive-kick execution and timing | Pass | The player did not encounter the dive-kick difficulties reported during P02. |
| Knockdown and disarm protection | Pass | Reported as passing during the session; no specific issue observed. |
| Sword throws and finishing animation | Pass | Reported as passing during the session; no specific issue observed. |
| Human visibility and navigation | Pass | Reported as passing during the session; no specific issue observed. |
| Complete match against TR-3 | Pass | The player defeated TR-3 on their first attempt. |

> The strongest direct observations concern the Controls panel, dive-kick usability and successful completion of a match. The other gameplay areas passed the session-level checks without a reported defect; detailed action-by-action reproduction results were not recorded.

### 12.4 Interpretation, revised experience and triage (sections 6 to 8)

See Saad's record, sections 6 to 8, for his full interpretation. The evidence chain (section 7 of his record, verbatim):

| Earlier finding | Change | P03 outcome |
|---|---|---|
| P02 required an initial controls explanation and gameplay demonstration. | Added an accessible in-game Controls panel. | The player referenced the panel and adapted quickly. |
| P02 reported difficulty timing dive kicks. | Made the existing context-dependent combat controls readily accessible during online play. | P03 reported no dive-kick difficulties. |
| P02 required multiple attempts to defeat TR-3. | Improved access to gameplay instructions while retaining the same trained AI. | P03 defeated TR-3 on their first attempt. |

> These observations support retaining the Controls panel. Because P02 and P03 involved different participants, the improvement cannot be attributed exclusively to the panel.

| Finding | Player consequence | Classification | Owner | Proposed disposition |
|---|---|---|---|---|
| Controls panel improves access to instructions | Players can reference controls during gameplay | Usability improvement | Design Lead / Tech Lead | Retain |
| Previously reported dive-kick difficulty was not encountered | Advanced combat actions appear more accessible | Combat learnability | Design Lead | Retain current implementation |
| Different outcomes against TR-3 across P02 and P03 | Difficulty varies between players | AI balance observation | Evaluation Specialist | Retain and monitor |
| No reported issues across tested gameplay areas | No new interruption to the gameplay experience | Release verification | QA | Accept tested build |
| Positive feedback regarding AI and multiplayer gameplay | Supports the intended gameplay experience | Positive design validation | Design Lead | Retain |

> No new reproducible defects were identified during P03. No additional corrective implementation is proposed.

### 12.5 Student decision and release recommendation (sections 9 and 10, verbatim)

> I recommend retaining the Controls panel and the existing gameplay mechanics.
>
> The difference between P02 and P03 demonstrates why I wanted to improve the accessibility of the controls rather than immediately simplify the combat system or change the trained AI. Players should have the opportunity to understand the available mechanics before their performance is used to justify balance changes.
>
> I also recommend retaining TR-3. The different experiences of P02 and P03 suggest that the rival can provide different levels of challenge depending on the player's approach to the game.

> **No new release-blocking defects identified during P03.**
>
> The Controls-panel build is recommended for release consideration based on the observed onboarding experience, successful completion of a match against TR-3, and absence of newly reported defects.
>
> The existing quantitative evaluation results and previously accepted TR-3 limitations remain unchanged.

---

## 13. Version 1.4 update (G4, 2026-12-14): P04, comparative human playtest

Saad's record, copied verbatim from [`../orchestration/PLAYTEST-P04-COMPARATIVE.md`](../orchestration/PLAYTEST-P04-COMPARATIVE.md), except that in 13.1 the Release row is annotated and a Scripted opponent row is added, per the correction note below. The session date and build are as Saad confirmed (correction note); launch configuration, seeds and starting conditions were not recorded.

> **Correction note (2026-12-14, added with Saad's approval; Saad's record and the responses below are unchanged).** The scripted opponent in P04 was the spike-aware baseline **`baseline-4-spk1`** ("Baseline-4, spike-aware v1 (scripted)", `agents/spike_aware.py`), **not** `versus-baseline`. `baseline-4-spk1` already exists, unchanged, in both Gold tags (`gold` eb997e6 and `gold-controls-panel` c19f500), and it was one of the opponents in the TR3-EVAL suite. It is **not** Gold's default playable baseline: in Gold, the "baseline" mode plays `versus-baseline`, and the hosted Gold archive does not include `spike_aware.py`. **Session date:** 2026-12-14, early morning (about 01:00 ET), confirmed by Saad. **Build:** the `gold-controls-panel` release (c19f500) plus one local, unreleased change selecting the spike-aware `baseline-4-spk1` as the playable scripted baseline (confirmed by Saad; the change was later committed locally as 94083ec). TR-3 and everything else as released. Launch configuration and seeds: not recorded. The record's "Release" line ("confirm session build") is answered by this; P04 is not a test of the released default baseline. The baseline's spike avoidance is a scripted planner rule; the TR-3 behaviour the participant describes (approach and retreat, keeping up in combat, having to be chased) is consistent with TR-3's learned policy; P04 by itself does not show that this behaviour was learned. "The scripted baseline" in sections 1 to 8 means `baseline-4-spk1`.


### 13.1 Session and consent

| Field | Details |
|---|---|
| Milestone | G4 — Gold Candidate |
| Session type | Comparative trained-versus-scripted rival playtest |
| Release | gold-controls-panel (candidate release; confirm session build), as written in Saad's record. Confirmed by Saad: `gold-controls-panel` (c19f500) plus one local, unreleased change selecting `baseline-4-spk1` (later committed locally as 94083ec) |
| Session date | 2026-12-14, early morning (about 01:00 ET), confirmed by Saad |
| Scripted opponent | `baseline-4-spk1` (spike-aware; in Gold, but not Gold's default `versus-baseline`) |
| Duration | 20 minutes |
| Participant | Anonymous; previous participation status unconfirmed (not counted as a distinct external player) |
| Consent | Anonymized observations only |
| Telemetry | Not collected |
| Condition order | Scripted baseline followed by TR-3 |

### 13.2 Match outcomes (before interpretation; participant-reported, human player's perspective)

| Opponent | Matches | Player wins | Player losses | Player win rate |
|---|---:|---:|---:|---:|
| Scripted baseline | 2 | 2 | 0 | 100% |
| TR-3 | 3 | 1 | 2 | 33.3% |
| Total | 5 | 3 | 2 | 60% |

### 13.3 Participant responses (verbatim, before interpretation)

| Question | Response |
|---|---|
| Q1. What differences did you notice between the two opponents? | The baseline isn't much of a challenge, while the AI can keep up. |
| Q2. Did you have to change your strategy between opponents? How? | The baseline, its easy, just throw your sword or run around until they fall in a trap. AI avoids all traps, and must be chased and fought to win. |
| Q3. Was either opponent easier to predict or exploit? Why? | AI was harder to predict because it sometimes run towards you and other times run away. |
| Q4. Did either opponent surprise you with something it did? | The AI treats guards and rival the same, and tries to win either way. |
| Q5. Did you interact with traps, guards, disguises or combat differently depending on the opponent? | Disguises mostly helped to reclaim weapons rather than tricking. Because at the end we have to win the fight. Avoiding all guards or fighting all guards doesnt help. But forcing baseline to hit a trap is easier. |
| Q6. Which opponent would you prefer to play against again, and why? | The AI because it was more challenging and interesting |

### 13.4 Interpretation, findings and decision

Saad's interpretation (tactical adaptation, predictability and engagement, environmental interactions, disguise limitations), findings table and student decision are in his record, sections 4, 5 and 7. In summary, against the spike-aware scripted baseline `baseline-4-spk1` the player still relied on sword throws and luring it into traps; against TR-3 the player had to pursue and fight it, found it harder to predict, and preferred to play it again. Disguises mostly served to recover weapons, not to deceive; Saad accepts this as a G4 design limitation. No software defect was identified, and no change was made.

### 13.5 Limitations (Saad's record, section 6)

One participant and five matches; previous participation unconfirmed; the baseline was always played first, so order and learning effects cannot be excluded; responses and outcomes are participant-reported; no telemetry; seeds and starting-condition equivalence not recorded. The result is a qualitative comparison with Shadow Masque's implemented scripted baseline. It is not statistically significant and makes no claim about every possible scripted opponent.

