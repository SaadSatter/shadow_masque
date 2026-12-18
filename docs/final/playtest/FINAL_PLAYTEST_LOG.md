# Shadow Masque: Final Playtest Log (G5 draft, structure first)

**Status: draft v0.3, 2026-12-17 (G5-PLG: P02 explanation, cold-start code and build, showcase window), prepared by the Tech Lead (task G5-TRK) for Saad's review. Not approved.**
Base: `g5/closure` @ e2b5098. Delivered game-code commit: dev `851241a`. Gold: tag `gold` (`eb997e6`).

This is the G5 version of the playtest log (rubric criterion 5, 10 points). It is **structure-first**: every field is in
place; each value is either copied from a record that exists (with a link) or marked **pending Saad** or **Saad to
provide**. It never fills a gap by guessing (decisions #351, #352, D8). It does not replace
[`LOG.md`](LOG.md) (v1.4, frozen by version, kept as is); it links to it and shows where this log corrects it
(section 9). Saad writes every interpretation; where this document says "Saad's words" it quotes a record, and where an
agent summarised, it says so.

## 0. Rubric map (criterion 5, decision "Final Playtest Log requirements")

| Required | Where |
| --- | --- |
| Hypotheses | section 2 (written and frozen 2026-11-27) and the "Hypothesis" row of every playtest |
| Consent | "Consent" row of every playtest; gaps are marked **pending Saad** |
| Anonymous observations | "Observations" block of every playtest, before any interpretation |
| Build and configuration versions | "Build and configuration" row of every playtest |
| Changes, and the link to the finding that prompted each | the **chain** table in every playtest, and section 8 |
| Verification | "Verification" column of each chain |
| Future recommendations | per playtest, and section 10 |
| The three assigned classmates' Gold builds | section 6 (three completed peer playtests, verified in 6.1; durations and configurations not recorded; replies are on CourseWorks) |
| Showcase feedback on Shadow Masque | section 7 (three written comments SF-1 to SF-3, verbatim, with Saad's disposition: future work) |
| Observable behaviour before interpretation | each playtest lists observations first, then findings |

## 1. Conventions and what is not in this log

- **Anonymous codes.** P01 to P04 are the codes already in [`LOG.md`](LOG.md). The informal 2026-12-14 cold-start
  session uses the code **Cold G4 Playtest**, chosen by Saad (2026-12-17: "Cold Start Player can have his own code
  (Cold G4 Playtest)"); it is written in full wherever it appears. Its source note
  ([`COLD_START_NOTES.md`](COLD_START_NOTES.md)) names the participant by first name; this log does not repeat the
  name. Anonymising a participant is **not** evidence that they consented (decision D8, #352). Where consent is not
  recorded, the row says so. On 2026-12-17 Saad answered "Verbal consent" for the sessions that were pending; the
  rows now say "verbal, no written record".
- **Human playtests only.** Sections 4 and 5 hold sessions in which a human played the game. Automated QA, Evaluation
  runs, CI and the headless browser checks are a different kind of evidence and are listed apart in section 8 and
  never counted as playtests.
- **Saad's own play.** His personal playtests and post-Gold verification sessions (section 5) are not participant
  sessions: no consent record applies to himself, and his words are quoted from the records that hold them.
- **Never invented.** No consent, date, participant, observation, build or count appears here unless a record supplies
  it. "Not recorded" means the records say so or contain nothing; it is not a claim that nothing happened.
- **Unclassified telemetry** (appendix A) is excluded from every finding.

## 2. Hypotheses (frozen 2026-11-27, decision #126; commit `54445c2`)

Test question (#150): can a first-time player understand and complete the core gameplay loop against the trained AI
rival without external assistance? The full table is in [`LOG.md` section 1](LOG.md#1-hypotheses-written-and-committed-before-the-first-session).
H1: players misidentify the disguised policy rival more often than the disguised scripted rival. H2: rounds against
the policy rival are rated more tense. H3: players can follow the core loop without help after one round. M1
(competition): rematch within 30 s. M2 (mastery): after a loss, a different approach. M3 (thrill): a spoken reveal
reaction per round with an encounter.

The later sessions (P02 to P05) record an **objective** rather than a mapping to H1 to H3 or M1 to M3. This log states
each objective as the record gives it, and, for P02 to P05, the question Saad stated on 2026-12-17 (section 2.1). Only
where an H or M defined above matches is a mapping noted; otherwise it is "Saad's stated question".

### 2.1 Questions Saad stated for P02 to P05 (Saad, 2026-12-17, verbatim)

| Code | Saad's stated question | Mapping to H1 to H3, M1 to M3 |
| --- | --- | --- |
| P02 | "how quickly can someone beat a baseline vs AI, baseline was very easy in comparison and AI was too difficult" | Saad's stated question; no matching H or M above |
| P03 | "can an easier AI and Controls Panel help guide a smoother transition into the game" | Saad's stated question; no mapping given |
| P04 | "Compared a stronger baseline against the AI" | Saad's stated question; no matching H or M above |
| P05 | "does a tutorial + different types of baselines and AI models help make stepping stones to getting into the game" | Saad's stated question; no mapping given |

These are Saad's words from 2026-12-17, written after the sessions; they are not the frozen 2026-11-27 hypotheses and
do not replace the objectives recorded at the time (below, per session). The wording about P02 ("baseline was very easy
in comparison and AI was too difficult") is his statement of the question; it is not a result from the logs.

## 3. Index of playtests

| Code | Date | Kind | Participant | Opponent | Build | Consent | Record |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P01 | 2026-11-27 | external, online server | anonymous | trained PPO (`ppo-run-1`) | `main` cca7002 | option (b), #130 | [LOG section 3 and 4](LOG.md#3-sessions-and-consent) |
| P02 | 2026-12-11 | external, remote | anonymous | TR-3 | e7a3145 | verbal, no written record (Saad, 2026-12-17); conflict with the saved files shown | [LOG 11](LOG.md#11-version-11-update-g4-2026-12-13-session-p02) |
| P03 | 2026-12-13 | external, release verification | anonymous | TR-3 | `1023d542` | verbal, no written record (Saad, 2026-12-17) | [LOG 12](LOG.md#12-version-13-update-g4-2026-12-14-session-p03) |
| P04 | 2026-12-14 about 01:00 ET | comparative, one participant | anonymous | `baseline-4-spk1`, then TR-3 | Gold plus one local change | anonymized observations only | [LOG 13](LOG.md#13-version-14-update-g4-2026-12-14-p04-comparative-human-playtest) |
| Cold G4 Playtest | 2026-12-14 | informal cold start | anonymous, code chosen by Saad | none recorded | the final G4 submission Gold build (Saad); tag `gold` `eb997e6` per the repo record, see section 4.5 | verbal, no written record (Saad, 2026-12-17) | [`COLD_START_NOTES.md`](COLD_START_NOTES.md) |
| P05 | 2026-12-17 | external, hosted server (3 rooms, 10 duels) plus observed-only GitHub Pages sessions | anonymous | `baseline-skirmisher`, `ai-easy`, and Saad (human seat) | Cloudflare server, course commit `291978a`, build `0378fa32`; Pages build not recorded | verbal, asked by Saad; no written record | section 4.6 |
| V1 to V5 | 2026-12-15 to 2026-12-16 | Saad's post-Gold verification play | Saad | Default, three baselines, three AIs | see section 5 | not applicable (Saad) | [`REVIEW_LOG.md`](../orchestration/REVIEW_LOG.md) |
| S1 to S5 | 2026-12-05 to 2026-12-10 | Saad's pre-Gold personal playtests | Saad | TR-2, `spk4` | see section 5 | not applicable (Saad) | [`PLAYTEST-FINDINGS-2026-12-05.md`](../orchestration/PLAYTEST-FINDINGS-2026-12-05.md) |
| Classmates (3) | 2026-12-14 to 12-15 (reply window) | peer playtests of their Gold builds, Saad as player | Saad | The Ninth Life, The Last Source, Gnome Heist | see section 6.1; configuration not recorded | not applicable (Saad); duration not recorded | section 6 |
| Showcase (SF-1 to SF-3) | game posted by Saad, played 2026-12-16 to 2026-12-17; comments 2026-12-17 (SF-1 time not shown) | three written comments on the course site (CourseWorks) | commenters, by code only | n/a | build stated only by SF-2 (browser build) | written comments addressed to Saad on the course site; not a consent record | section 7 |

## 4. External and participant playtests

### 4.1 P01, 2026-11-27, session XGJT

| Field | Value (source) |
| --- | --- |
| Hypothesis | Session type A1; tests H3. "H3 not assessed in this session." ([LOG section 3 note](LOG.md#3-sessions-and-consent)) |
| Consent | Option (b) read and agreed (decision #130); notes publishable: yes. |
| Participant | P01, external. Saad's own interpretation line reads "P01 (confirm)" (LOG section 6): **Saad to confirm** |
| Build and configuration | `main` cca7002; `python -m server --playtest`, AI Model mode; PPO `ppo-run-1`, SHA-256 `80e4a110...ba5c`; seed 0; 3,600 frames; telemetry on; 1 duel, 0 fallbacks. Online server, not the hosted page. |

**Observations (Saad's playtest entry, verbatim, LOG section 4; no sheet committed):** the human player identified the
AI rival, and the AI located the human player. The AI showed strong combat, particularly in disarming and consecutive
attacks, and was effective against scripted guards. The human struggled to counter its attacks and interrupt them.
Telemetry (room XGJT, duel 1): seat A lost at 38.75 s, 1 disconnect, no rematch; counts flip 2, block 1, draw 1, lunge 3,
throw 1 ([`telemetry/2026-11-27/summary.md`](telemetry/2026-11-27/summary.md)).

**Findings (Saad, LOG section 6):** the PPO rival is effective in combat; repeated disarm and attack sequences may make
combat frustrating; investigate counterstrategies or balancing.

| Observation | Finding | Student decision | Implementation | Verification |
| --- | --- | --- | --- | --- |
| Human struggled against disarm and consecutive attacks (LOG 4) | Possible combat imbalance (LOG 6) | #147 (2026-11-28): no change yet, an open question | none at the time | none |

**Resulting recommendation:** open question carried to later testing (LOG section 9). Saad's later combat changes
(PT-7, knockdown protection, 2026-12-08 and 09) are his own, from his own playtests (section 5), not recorded as
arising from P01.

### 4.2 P02, 2026-12-11: verbal consent (Saad, 2026-12-17); the record's conflicts are shown as they stand.

| Field | Value (source) |
| --- | --- |
| Hypothesis | Stated objective (record): "combat learnability, environmental hazards, and the gameplay experience against TR-3" ([P02 record](../orchestration/PLAYTEST-P02-2026-12-11.md)). Saad's stated question (2026-12-17): "how quickly can someone beat a baseline vs AI, baseline was very easy in comparison and AI was too difficult" (section 2.1). No H or M mapping. |
| Consent | Verbal consent, no written record (Saad, 2026-12-17: "2. Verbal consent"). Recorded discrepancy, not resolved: Saad's record "I verbally explained consent Option A. The participant consented to the documentation of anonymized observations, gameplay recording and telemetry collection." [`CONSENT.md`](CONSENT.md) has options (a) (nothing saved by the game) and (b) (a per-round file); "Option A" is ambiguous, and the launch record says the option read is "not recorded" ([`P02-LAUNCH-RECORD.md`](P02-LAUNCH-RECORD.md)). Telemetry was collected. A recording is not recorded as existing. Saad's "verbal consent" answer does not say which option was read, so the discrepancy stands. |
| Participant | P02, a friend of the developer, first-time player, remote. |
| Build and configuration | commit `e7a3145a`; banner build `d4d9b110`; `SM_RIVAL=tr3`; TR-3 weights SHA-256 `7723bcee...f7ab`; seed 0; 3,600 frames; local server `--playtest --neutral`, reached through a tunnel (not the hosted page). |

**Observations (Saad's record, LOG 11.3, verbatim summary of its list):** the player died to spikes early; defeated a
guard as familiarity grew; lost the first few attempts against TR-3; adapted with sword throws and repositioning;
"eventually defeated the TR-3 rival" (the record's session text: "losing their first few attempts before eventually
defeating the rival once"). Questionnaire (session-level, verbal): tension 6/10; fairness 7/7; would play again yes;
dive kick "difficult to time and took some getting used to"; guards and traps made it more interesting. About 30 minutes
(Saad's figure).

**Saad's explanation for the partial telemetry and the logged-result discrepancy (Saad, 2026-12-17, verbatim):**
"P02 some playtest were not on this device." This is Saad's statement, recorded as given. The log reads it (Saad to confirm) as the explanation
for why the telemetry on this device covers about 8 min 50 s of about 30 min and shows no P02 win. The counted facts in
the table below are unchanged. This log does not claim the results of any session that was not on this device, and no
record of those sessions was supplied.

**The conflict in the evidence (not resolved here; Saad's explanation above applies):**

| Statement | Source | Conflicting evidence |
| --- | --- | --- |
| The player "eventually defeat[ed] the rival once" | Saad's record, LOG 11.1 and 11.3 | Telemetry Analyst report [`G5-P02-telemetry.md`](../orchestration/reports/G5-P02-telemetry.md) (f8b9543): room TLTB holds two duels, both lost by seat A (TLTB-001 813 frames; TLTB-002 257 frames), confirmed by the engine's own duel traces; no other log of any room exists on the machine for 2026-12-10 to 12-14. **No logged duel is a P02 win.** Telemetry covers about 00:16:40 to 00:25:30 on 2026-12-11, about 8 min 50 s, against Saad's "approximately 30 minutes"; whether the session was one continuous block is not shown. |
| "Duel TLTB-001 ... is P02's (Saad, 2026-12-13)" | LOG 11.2 (`LOG.md:172`) | The launch record, written earlier (12-13), says no duel is attributed ([`P02-LAUNCH-RECORD.md`](P02-LAUNCH-RECORD.md)). The analyst found no decision row or quoted Saad text for the LOG.md:172 sentence. |
| Telemetry detail | `G5-P02-telemetry.md` | No spike row exists in the telemetry schema, so "died to spikes early" is neither supported nor contradicted by the logs. For TLTB-002, the seat logged a disconnect and `rematch pressed:false` about 432 s after the duel ended; the rematch was pressed after TLTB-001 (`rematch pressed:true`). |
| "Changes made because of P02: none" | LOG 11.7 and 11.6 | LOG section 7 lists the Controls panel (PR #87) as a change prompted by P02's onboarding and dive-kick feedback, and LOG section 12 verifies it with P03. Both statements are in the log. See the chain below and section 9. |

**Findings (Saad, LOG 11.5 triage):** early spike deaths, learnability, retain and monitor; difficulty defeating TR-3,
balance observation, accept for release; avoidance-oriented rival behaviour, accept with monitoring; guards and traps,
positive, retain; reduced perceived disguise advantage, proposed future investigation; dive-kick timing, proposed
future monitoring. "No reproducible software defects were identified."

| Observation | Finding | Student decision | Implementation | Verification |
| --- | --- | --- | --- | --- |
| Controls and a demonstration were needed before play; dive kick hard to time (LOG 11.1, 11.3) | Onboarding and combat-learnability (LOG 11.5) | Saad, 2026-12-13: add an accessible in-game Controls panel (LOG section 7, citing the [P03 record](../orchestration/PLAYTEST-P03-2026-12-13.md) section 2). Retain TR-3 (#307). | Controls panel, dev PR #87 `c19f500`, build `1023d542`, tag `gold-controls-panel` | Internal: CI run 49211981243 (4746 passed, 72 skipped, 49 xfailed, Python 3.11 and 3.12); external: P03 (section 4.3). A dedicated QA report for #87 was not found; task G5-QA-UI is a new check and will be labelled new. |
| TR-3 hard to defeat; avoidance-oriented | Balance, AI behaviour | #307: retain TR-3; accept with monitoring | none | none (quantitative TR-3 evaluation unchanged) |
| Early deaths to spikes | Learnability | Retain and monitor | none from P02 | none |

**Future recommendations (Saad, LOG 11.7):** monitor excessive avoidance and match pacing; investigate reduced disguise
advantage; monitor dive-kick timing.

**Pending Saad:** which consent option was read (consent is recorded as verbal only); whether a recording exists; which logged duel (if any) is P02's and
where the winning round is; whether the telemetry covers the whole session (Saad: some playtests were not on this device, above). The Telemetry Analyst's report is
[`G5-P02-telemetry.md`](../orchestration/reports/G5-P02-telemetry.md) (f8b9543), summarised in the table above; this
section does not change until Saad clarifies (#352).

### 4.3 P03, 2026-12-13, Controls-panel verification: verbal consent (Saad, 2026-12-17)

| Field | Value (source) |
| --- | --- |
| Hypothesis | The change under evaluation is the Controls panel (PR #87); the record states which findings it addresses (table below). Saad's stated question (2026-12-17): "can an easier AI and Controls Panel help guide a smoother transition into the game" (section 2.1). No H or M mapping. |
| Consent | Verbal consent, no written record (Saad, 2026-12-17: "2. Verbal consent"). Neither [LOG section 12](LOG.md#12-version-13-update-g4-2026-12-14-session-p03) nor [`PLAYTEST-P03-2026-12-13.md`](../orchestration/PLAYTEST-P03-2026-12-13.md) contains a consent line; which text was read is not recorded. |
| Participant | P03, "new external player"; relationship to the developer not recorded. |
| Build and configuration | `1023d542`, tag `gold-controls-panel`, dev commit `c19f500`; TR-3 weights unchanged (`7723bcee...`). Server or hosted page: not recorded. Session length about 15 to 25 minutes (Saad's figure). No telemetry found for this session. |

**Observations (Saad's record, LOG 12.2):** the player referenced the Controls panel while learning; adapted to the
mechanics faster than P02; defeated TR-3 on the first attempt; did not encounter the dive-kick difficulty reported in
P02; no specific bugs observed. The player found the AI an engaging starting point and the two-player mechanics
interesting; no control, dive-kick or difficulty issues, no further suggestions. Saad's session-level checks (LOG 12.3):
all seven verification areas "Pass"; action-by-action results were not recorded.

**Findings (Saad):** the panel improves access to instructions; improvement cannot be attributed only to the panel
because P02 and P03 are different players (LOG 12.4).

| Observation | Finding | Student decision | Implementation | Verification |
| --- | --- | --- | --- | --- |
| P02 needed an explanation and found dive kick hard; needed several attempts (section 4.2) | Panel should improve access to instructions | Retain the Controls panel and the existing mechanics; retain TR-3 (LOG 12.5) | PR #87 `c19f500` | P03 session (this section): pass at session level; not attributable to the panel alone |

**Future recommendation (Saad):** retain and monitor difficulty variation across players (LOG 12.4). **Pending Saad:**
telemetry or recording, session host, start time, relationship to the developer.

### 4.4 P04, 2026-12-14 about 01:00 ET, comparative playtest

**Caveat that applies to every number below.** P04's scripted opponent was the spike-aware baseline `baseline-4-spk1`
(not `versus-baseline`, and not Gold's default playable baseline), on `gold-controls-panel` `c19f500` plus one local,
unreleased change that selected it (later committed as `94083ec`). The playable spike-aware baseline was later found to
"die almost immediately by being pushed into spikes when fighting the guard" (Saad, 2026-12-15, SPK-DEATH). The records
do not say P04 was affected, and P04 had no telemetry, so this cannot be checked. It is possible that the "baseline is
easy, 2 of 2 wins" result partly reflects that defect; this is the Tech Lead's inference, labelled as such, **not**
Saad's finding. Saad confirms or rejects the caveat (item 3 of section 11).

| Field | Value (source) |
| --- | --- |
| Hypothesis | Stated objective (record): does the trained PPO rival offer a distinctive experience compared with the scripted baseline ([P04 record](../orchestration/PLAYTEST-P04-COMPARATIVE.md) section 1). Saad's stated question (2026-12-17): "Compared a stronger baseline against the AI" (section 2.1). No H or M mapping. |
| Consent | "Anonymized observations only." Who read the consent text and which version: not recorded. |
| Participant | Anonymous "P04"; previous participation unconfirmed; not counted as a distinct external player. |
| Build and configuration | as the caveat above. Launch configuration, seeds, starting conditions, server or hosted page: not recorded. Telemetry: none. Duration 20 minutes. Order fixed: baseline first, then TR-3. |

**Observations (participant-reported, LOG 13.2 and 13.3; no telemetry):**

| Opponent | Matches | Player wins | Player losses |
| --- | ---: | ---: | ---: |
| `baseline-4-spk1` | 2 | 2 | 0 |
| TR-3 | 3 | 1 | 2 |
| Total | 5 | 3 | 2 |

Participant responses, verbatim (LOG 13.3): the baseline "isn't much of a challenge, while the AI can keep up"; against
the baseline "just throw your sword or run around until they fall in a trap"; "AI avoids all traps, and must be chased
and fought to win"; the AI "was harder to predict because it sometimes run towards you and other times run away"; the
AI "treats guards and rival the same"; disguises "mostly helped to reclaim weapons rather than tricking"; preference:
"The AI because it was more challenging and interesting."

**Findings (Saad's record):** the scripted baseline was easily exploited with throws and traps; TR-3 had to be chased
and was less predictable; the participant preferred TR-3; disguises mainly recovered weapons (disguise limitation
accepted for G4).

| Observation | Finding | Student decision | Implementation | Verification |
| --- | --- | --- | --- | --- |
| Baseline easy, TR-3 preferred | TR-3 is the more engaging rival; disguise gives limited deception | Retain TR-3; accept the disguise limitation for G4 (LOG 13.4; Saad, 2026-12-14) | none | none |

**Limitations (Saad, LOG 13.5):** one participant; order fixed; no telemetry; seeds and equivalence not recorded;
participant-reported outcomes. **Pending Saad:** consent text and reader; launch configuration. See also the
SPK-DEATH row in section 5.

### 4.5 Cold G4 Playtest, 2026-12-14, informal cold-start session: verbal consent (Saad, 2026-12-17)

| Field | Value (source) |
| --- | --- |
| Hypothesis | None stated. [`COLD_START_NOTES.md`](COLD_START_NOTES.md) says it is "not a P-numbered playtest record". |
| Consent | Verbal consent, no written record (Saad, 2026-12-17: "2. Verbal consent"). No consent line in [`COLD_START_NOTES.md`](COLD_START_NOTES.md). |
| Participant | Cold G4 Playtest (the anonymous code Saad chose, 2026-12-17). The source note uses a first name; this log does not repeat it, and no first name appears anywhere in it. Anonymising is not evidence of consent (D8). |
| Build and configuration | Saad (2026-12-17): "he played on the final G4 submission Gold build". Identified from the repo's release records ([`RELEASE_ALIGNMENT.md`](../RELEASE_ALIGNMENT.md); [`RELEASE_NOTES_G5.md`](../RELEASE_NOTES_G5.md) section 1): the tag `gold`, annotated tag object `579cd8f`, development commit `eb997e601fb676e5cc77caccb87e4e5129586c1c` (2026-12-13), the original G4 Gold build. This identification is the log's, labelled as per Saad. Later G4 candidates also exist (`gold-controls-panel` `c19f500`, `gold-end-screen` `2841d2a`). The source note ([`COLD_START_NOTES.md`](COLD_START_NOTES.md)) says "earlier than `gold-end-screen` (exact build not recorded)", which agrees with `gold` (and with `gold-controls-panel`) and not with `gold-end-screen`; recommendation 1 below (end screen) was a result of this session. Date 2026-12-14. No recording, questionnaire or telemetry. |

**Observations (Saad's account, quoted in the note; the observed behaviour itself is not described beyond this):** the
participant "cold started and tried playing the game". There is no further description of what they did on screen.

**Findings (the participant's two recommendations, as Saad reports them):** (1) an end screen that makes it easy to go
back; (2) a separate tutorial, because there are many different mechanics. "Its fine for a slow start, but not a quick
cold start."

| Observation | Finding | Student decision | Implementation | Verification |
| --- | --- | --- | --- | --- |
| Cold start without introduction | 1. End screen should make going back easy | Saad finished it and added it to the Gold release ([note](COLD_START_NOTES.md)) | End-of-duel popup with Rematch and Main menu: dev PR #99 `2841d2a`, build `37566ffd`, tag `gold-end-screen` | CI (4746 passed, Python 3.11 and 3.12); no dedicated QA report found, task G5-QA-UI is a new check |
| Cold start without introduction | 2. A separate tutorial is needed | Saad: "a bug fix or polish before G5" ([note](COLD_START_NOTES.md)) | TUT-1 tutorial mode: dev PR #103 `ff4bd4a` (2026-12-15) | QA `c735322`, Eval `ad6f628`; TUT-1-c1 QA `0d59365`, Eval `d05440b` (4790 passed, 72 skipped, 49 xfailed); Saad's browser check "Tutorial looks good!" (section 5, V1) |

**Future recommendation:** none beyond the two items. **Saad to confirm:** that tag `gold` (`eb997e6`) is the build he means by "the final G4 submission Gold build", since the repo also holds the later `gold-controls-panel` and `gold-end-screen` candidates.

### 4.6 P05, 2026-12-17, final external playtest (G5-FPT)

Sources: the Telemetry Analyst's report [`G5-FPT-telemetry.md`](../orchestration/reports/G5-FPT-telemetry.md) (`6e5e882`)
and Saad's statements, quoted verbatim from [`DECISIONS-2026-12-17.md`](../orchestration/DECISIONS-2026-12-17.md)
("Final external playtest (G5-FPT)"). Traces stay in Saad's git-ignored `traces/` and are not committed.

| Field | Value (source) |
| --- | --- |
| Hypothesis | Saad's stated question (2026-12-17): "does a tutorial + different types of baselines and AI models help make stepping stones to getting into the game" (section 2.1). No H or M mapping. |
| Consent | Verbal, asked by Saad; no written record. Saad: "I verbally asked for consent, all the rooms the tester played, the human vs human rooms, I also played." Anonymisation is not treated as consent. |
| Participant | Anonymous "P05" (next free code). The playtester opened the room and was seat A in VSVY, RNRH and GKTY (Saad). Saad played the human seat in VSVY (seat B, inferred: the tester was seat A). |
| Build and configuration | Cloudflare-hosted server, course commit `291978a`, build `0378fa32` (from `server.log`, `verify.py` and `local-manifest.json`, not from the traces; not independently confirmed by the analyst). The server ran without `--playtest`: no per-seat telemetry, only 14 input traces. Seed 0 in all 14. GitHub Pages sessions (below): observed only, no logs, build not recorded (the release notes record a Pages deploy of `851241a`, but not which deploy was live at the time of these sessions). |
| Excluded | Four zero-frame files (KLKJ, NMTZ, NHEL, PJNW) are excluded; Saad: "The four empty rooms you can ignore." |

**Observations, counted from the traces (10 duels; replay of every file reproduced its recorded `state_hash`):**

| Room | Duels | Opponent of seat A | Seat A wins | Seat B wins | Frames per duel (12 = 1 s) |
| --- | ---: | --- | ---: | ---: | --- |
| VSVY | 3 | seat B keyboard (Saad, inferred) | 2 (006, 007) | 1 (005) | 908, 68, 856 |
| RNRH | 3 | `baseline-skirmisher` | 1 (010) | 2 (008, 009) | 603, 482, 527 |
| GKTY | 4 | `ai-easy` | 0 | 4 (011 to 014) | 166, 459, 398, 282 |

- All 10 duels ended with an engine result before the 3,600-frame limit (longest 908 frames); `forfeit` is null in all 10.
  Seat A won 3 of 10 and seat B 7 of 10; against an automated rival seat A won 1 of 7.
- Accepted inputs by seat A per duel: 25 to 413. No frame carries two accepted inputs for one seat.
- Mechanics started by the engine (replay): `TAKE` 0 in all 14 files; no seat was disguised in any of the 10 duels;
  `RIG` was started in 2 of 10 duels: VSVY-007 seat A (1 start) and VSVY-005 seat B (1 start); none in the 7 duels
  against an automated rival. `SWEEP` by seat A in 2 duels (GKTY-013 14 starts, GKTY-014 3); `LUNGE` by seat A in 4;
  `THROW` by seat A in 4; `KICK` by seat A in 4; `DRAW` by seat A in 8 of 10.
- Gaps of 36 or more frames with no accepted input (a rough stall signal; it cannot tell stuck from waiting from a refused
  input): 7 gaps in the 10 duels, 5 of them seat A (longest 62 frames, 5.2 s, GKTY-012) and 2 seat B in VSVY-007
  (longest 76 frames, 6.3 s). Seat A spent 343 of 459 frames in one room in GKTY-012 and 348 of 398 in GKTY-013.
- Not shown by the traces: why a seat stopped, who left or when, wall-clock time, who the persons were, rematch use,
  per-duel build. Refused inputs are not recorded.

**Facilitator observations (Saad, verbatim):**

- "They never quit cause each duel reached the end"
- "GKTY was him but he was trying to beat the guard"
- "During the github pages he played the tutorial which got him a quick handle on things. The End screen allowed for a quick fall back to the main menu to try different play options. He couldn't beat the guards so didn't use disguises"
- "He tried laying traps which was an interesting addition in the game that no one else tried"
- "He also used the github pages for more platesting before I figures out the logs." The Pages sessions left no logs
  (browser-only build, no server); Saad: "The github pages doesn't allow for a room being used to play against someone".

**Trap placement (Saad's clarification, 2026-12-17, replaces the earlier "Saad to reconcile" note):** Saad: "I meant no
other play tester except P05 tried placing traps before." That is, among the play testers, P05 was the only one who had
tried placing traps. This is consistent with the traces: `RIG` was started by seat A (P05) in VSVY-007 and by seat B in
VSVY-005, and seat B in VSVY is the human seat Saad played as host; none in the three RNRH or four GKTY duels the
tester played against an automated rival. The seat-B reading rests on the trace (the tester was seat A) and Saad's
statement that he played the human seat in the rooms with two humans; the traces do not name persons.

**Findings, Student decision, implementation, verification:** none written. This log adds no finding or Student decision
for P05. No changes were made to the game after this playtest, so there is no observation, finding, decision,
implementation or verification chain for it.

**Pending Saad:** any findings and interpretation; the Pages build.

## 5. Saad's own play: post-Gold verification and earlier personal playtests

These are single-player or developer sessions. They carry no consent field. Hypothesis: the records state **none** for
any of them; the change under verification is named instead.

### 5.1 Post-Gold sessions (REVIEW_LOG, 2026-12-15 to 2026-12-16)

| Code | Date | Build and configuration (as recorded) | Saad's words (verbatim from the record) | Chain (Observation to Verification) |
| --- | --- | --- | --- | --- |
| V1 | 2026-12-15 | browser, `origin/task/TUT-1` @ `37b94fa` | "Tutorial looks good!" ([REVIEW_LOG](../orchestration/REVIEW_LOG.md), TUT-1 Saad play-through row) | Cold G4 Playtest recommendation 2, then TUT-1 PR #103, QA and Eval (section 4.5). The tutorial was not opened in a browser by QA or Evaluation ("Not opened in a browser", "Not clicked in a browser", Gate 3 rows); V1 is the human browser evidence. |
| V2 | 2026-12-15 | online server `--lan --port 8766`, Baseline mode, seed 0; trace `evidence/SPK-DEATH/duel-VEPF-001-seed0.json` (rival `baseline`, won:A at 87 frames, 0 fallbacks) | "There is an issue or bug with the existing baseline, it dies almost immediately by being pushed into spikes when fighting the guard"; after playing the spike-aware build: "Yes the spike aware is still dying immediately" ([`tasks/SPK-DEATH.md`](../orchestration/tasks/SPK-DEATH.md)) | Observation (V2) to Finding (QA reproduction: death at frame 86 against an idle seat, seeds 0 to 11) to decision (Saad: name it "Default", keep the lobby label "Baseline", edit the tests; Gate 2 waived, #349) to PR #105 `f5b339b` (`web/spike_backed.py` GuardWaryFieldView; `tests/test_spk_death_guard.py`, 10 new tests) to verification (`reports/SPK-DEATH-qa.md`, gate commit `903c27f`: 0 spike deaths in 90 runs; caveat: early sword losses against an active opponent). Saad did not record a post-fix play of Default in a session; his 12-16 statement below covers it. |
| V3 | 2026-12-16 | local server (port not recorded), after playing Hunter, Skirmisher, Disarmer and Default | "Okay the three baselines are good, and the default" (recorded in REVIEW_LOG 2026-12-17, #347) | Saad's request (BL3) to PR #104 `6b3f840` to QA `a3753e3`, `e9b02d3`; Eval `e5ef082`, `c65a3a7` (4839 passed). A statement of approval of the implementation, not a claim about comparative strength. |
| V4 | 2026-12-16 | local server port 8768 on `2c31b21` | "I played all three and its good, aggressive isn't necessarily the hardest, but different which is what I was going for. A different play style that makes user try to adapt to throwing swords" | Saad's request (AI3) to PR #106 `24a0452` to QA `cf6e4d5`, Eval `3bbb102` (46-14, 70-12, 50-26 of 96 pairwise; all beat Default about 90-6; Easy weakest head to head). TR-4 was not evaluated on the held-out test set (#359). |
| V5 | 2026-12-16 | WEB-PARITY page at 127.0.0.1:8790, built from `task/WEB-PARITY` (commit not recorded), after he asked why it was slower than the Cloudflare server | "Okay this is fine then, you can merge it, it is running normal now" (#347) | Saad's complaint (the hosted page looked different and could not pick baselines or AI models) to PR #107 `851241a` to QA `f5288ec` (real Chromium and Pyodide), Eval `393da2d` (21 of 21 parity games identical; 0 over budget at 1x and 4x CPU throttle) (4933 passed). |

Saad's 2026-12-17 statement that he approved all post-Gold changes, and his stated reason ("to improve onboarding,
provide greater opponent variety, and address gameplay issues"), are in
[`DECISIONS-2026-12-17.md`](../orchestration/DECISIONS-2026-12-17.md) (#347). **Not found in the records:** a post-fix
play-through of Default or of the Hunter, Skirmisher and Disarmer pickers on the Pages build, a dated play-through of
the Pages page beyond V5, and whether V4 also covered the hosted build (it covers a local server at `2c31b21`).
**Saad to provide** these if he wants them cited.

### 5.2 Pre-Gold personal playtests (verbatim quotations are in the cited records)

| Code | Date as recorded | Build | Observation (Saad's words, in the record) | Decision, change and verification |
| --- | --- | --- | --- | --- |
| S1 | 2026-12-05 | `experiment/scroll` c604be6 vs TR-2 | PT-1 side-scroll visibility; PT-2 jump over opponent interrupted; PT-3 request (opponent health) ([findings section 1](../orchestration/PLAYTEST-FINDINGS-2026-12-05.md)) | #226, #227, #228 to #231; PT-2 PR #56 `afddd45`; PT-3 PR #57 `8f0560d`; QA and Evaluation reports named in [`PT-ISSUE-DRAFTS.md`](../orchestration/g5/PT-ISSUE-DRAFTS.md) |
| S2 | 2026-12-06 | candidate `b3f84ac` | "I reject PT-1's current visual design" ([section 3](../orchestration/PLAYTEST-FINDINGS-2026-12-05.md)); screenshot referenced, not attached | #240 to #246; PT-1R PR #62 `4568dbf` |
| S3 | 2026-12-09 as recorded (see section 9, item 6) | RC3 `cb15ff2` | "The side-scrolling and full-screen visibility are acceptable for now"; PT-4 sword drops in front; PT-5 gate flip; PT-6 spikes; PT-7 knockdown (section 4 of the findings) | #247 to #251, #254, #258, #259, #264 to #281; PRs #71, #72/#73, #74, #75, #76, #79 (see `PT-ISSUE-DRAFTS.md`) |
| S4 | 2026-12-08 | RC4 engine `25f7f06`, TR-2, `spk4` | Throw animation stops at the winding frame; heart loss should happen when the sword hits; dive kick "stops midway and does a roundhouse kick" ([RC4 record](../orchestration/PLAYTEST-RC4-2026-12-08.md)) | #289, #290-RC4; RC4-THROW and RC4-DK work, PR #82 `967f9d9`; QA `RC4-THROW-fix2-qa` ACCEPT, `RC4-DK-qa` |
| S5 | 2026-12-10 (decision #295; the record file is named 2026-12-09) | RC5 `d312a56` | No issues reported; "I have completed RC5 human playtesting and am satisfied with the gameplay" ([RC5 record](../orchestration/PLAYTEST-RC5-2026-12-09.md)) | #295: human playtest gate passed (old dive-kick strip used) |

Other personal sessions exist in the decision records (online playtest 2026-11-25, decision #94; scrolling builds
2026-11-30 and 12-01, #173, #178). They are not summarised here; **Saad to say** whether to include them.

## 6. Three assigned classmates' Gold builds (decision #351; content from Saad, 2026-12-17)

Source of every observation, recommendation and decision below: Saad's message of 2026-12-17, copied verbatim in
[`DECISIONS-2026-12-17.md`](../orchestration/DECISIONS-2026-12-17.md), "Classmates' Gold builds (G5-PEER)". Nothing is
added to it. Saad says he personally played all three games before writing his peer-review replies on 2026-12-14 to
2026-12-15, and supported Gold approval for all three. These are **three completed peer playtests**; Saad is the
player (and the reviewer), the classmates were not present as participants.

Conventions for this section: the three peers are public course submissions, so they are named by game and repository,
not given anonymous codes (the existing participant codes P01 to P05 and Cold G4 Playtest are unchanged). Feedback channel: Saad's
written peer review, submitted on CourseWorks (Canvas), 2026-12-14 to 12-15. Session length and configuration (browser
or local, device, settings) are **not recorded** for all three; Saad is the player, so no participant consent applies.
Quotation: may quote: yes (Saad allows his words to be used verbatim or paraphrased). Observation, interpretation and recommendation are kept in separate fields. No field below
says that a peer playtest caused a change to Shadow Masque, and no record establishes one.

| Field | Peer A: The Ninth Life | Peer B: The Last Source | Peer C: Gnome Heist |
| --- | --- | --- | --- |
| Repository | `final-nicoh-yay` | `final-rogerwangdev` | `final-jarrettchen217` |
| Commit Saad names | Gold commit `dc9fd3b` | **Recording** commit `402485c` (not the Gold release commit) | Gold candidate commit `7ae27c5` |
| Verified Gold release and commit (section 6.1) | release `gold`, tag commit `dc9fd3b` (matches) | release `gold`, tag commit **`e0bfc84`** (differs from `402485c`) | tag `gold`, commit `7ae27c5` (matches); no Release object |
| Date of play | 2026-12-14 to 12-15 (Saad's reply window; per-game date not recorded) | same | same |
| Duration | not recorded | not recorded | not recorded |
| Build actually played | commit `dc9fd3b` named by Saad as Gold; build played not separately recorded | tag `gold`, commit `e0bfc84` (Saad's statement; tag checked 2026-12-17); `402485c` is the recording commit, kept for context only | commit `7ae27c5` named by Saad as Gold; build played not separately recorded |
| Configuration (browser or local, device, settings) | not recorded | not recorded | not recorded |
| Consent and anonymity | not applicable (Saad is the player); may quote: yes (Saad) | same | same |
| Feedback channel | Saad's written peer review, submitted on CourseWorks (Canvas), 2026-12-14 to 12-15 | same | same |
| **Observation** (third-person restatement of Saad's message, nothing added) | The gameplay was smooth and interesting. He found the kneeling/lowering-guard mechanic unclear in the context of the battle controls. | The animations and sound design were polished. The gameplay was smooth and successfully created a scary atmosphere. Some controls only became relevant later in the game, the pill-mixing mechanic was unclear (this note applies to `e0bfc84`), and placing the thermos was somewhat finicky. | The gameplay was smooth, and the tutorial introduced the mechanics particularly well. The actual gameplay had a considerably smaller field of view than the tutorial. Otherwise he did not encounter significant issues. |
| **Interpretation** | none supplied by Saad | none supplied by Saad | none supplied by Saad |
| **Recommendation** | Clarify the purpose and usage of this combat action. | Improve contextual instructions for item interactions and make placement interactions more intuitive. | Better prepare players for the field-of-view transition between the tutorial and actual gameplay. |
| **Decision** (Saad's, in the reply) | Support Gold approval. | Support Gold approval. | Support Gold approval. |
| Change to Shadow Masque it caused | none established | none established | none established |

### 6.1 Verification against the course repositories (read-only `gh`, 2026-12-17, by the Tech Lead)

The three repositories are private to the course organisation `columbia-university-ai-games`; the checks used the
GitHub API only and posted nothing. Commit dates are UTC committer dates.

| Item | Result |
| --- | --- |
| `final-nicoh-yay`, `dc9fd3b` | Exists on `main`: full sha `dc9fd3b9bd81e7ff7b603079cb57b41ee757ede6`, 2026-12-13T08:22:08Z, "Merge pull request #34 from ... tech/defect-fixes". |
| `final-nicoh-yay`, Gold | Tag `gold` = `dc9fd3b9...`. Release "The Ninth Life, Gold", https://github.com/columbia-university-ai-games/final-nicoh-yay/releases/tag/gold (created 2026-12-13T08:32:58Z, **published 2026-12-17T19:44:47Z**, so after Saad's 12-14 to 12-15 play; it targets `main`, and the tag is what fixes the commit). The release notes say the tag does not move and that `main` carries later changes not in the release (PRs #45, #46, #49). |
| `final-rogerwangdev`, `402485c` | Exists on `main`: `402485c816f8a8b1ca723d799bd66aabeb643bbd`, 2026-12-08T03:40:23Z, "README: the G4 section with the recording, the chain it shows, and one item per line (#62) (#250)". It is a README commit for the **recording**, not the Gold release. |
| `final-rogerwangdev`, Gold | Tag `gold` = `e0bfc84d7a8304f31a496a21e4beba9040f66242` (2026-12-15T02:29:06Z, "Playtest hints: [Tab] to mix the pills into the thermos, and a fixed [T] phone line under the objective (#264) (#265)"). Release "The Last Source: Gold (e0bfc84)", https://github.com/columbia-university-ai-games/final-rogerwangdev/releases/tag/gold, published 2026-12-15T17:15:03Z. Between `402485c` and `e0bfc84` the repository made 7 commits (2026-12-09 to 12-15), among them a pill-mixing hint and a phone-line hint (issue #264, PR #265); One commit message says the `gold` tag was moved to the final build, so the tag may have pointed elsewhere earlier in Saad's 12-14 to 12-15 window; the log does not establish that independently. It relies on Saad's statement (2026-12-17) that the build he played is the tag `gold`, commit `e0bfc84` (checked today against GitHub), so the pill-mixing note applies to `e0bfc84`; `402485c` is only the recording commit. |
| `final-jarrettchen217`, `7ae27c5` | Exists on `main`: `7ae27c5e88a28f3f3494ad0ad982511b35b3f763`, 2026-12-15T04:39:03Z, "Merge pull request #16 from ... dev" (G4 resubmission: teach the heist). It is not the tip of `main`. |
| `final-jarrettchen217`, Gold | Tag `gold` = `7ae27c5e...` (tree: https://github.com/columbia-university-ai-games/final-jarrettchen217/tree/gold). **No GitHub Release object exists** for it ("release not found"), so there is no Release URL to cite. Saad's "Gold candidate" wording is consistent with the tag. |
| Reply URLs and timestamps | On CourseWorks (Canvas), not publicly linkable; location per Saad. They are not in any of the three repositories (Discussions are disabled in all three and in `game-dev-f26`; no issue or comment by Saad's account exists in them). |
| Assignment source (CourseWorks list or message) | Not verified; not in any repository. |

## 7. Showcase feedback on Shadow Masque (decision #351; content from Saad, 2026-12-17)

Source and channel: this was not a specific showcase event. Saad (2026-12-17): "Showcase wasn't a specific showcase, I
posted the game and people played it between Dec16 to today." People played the posted game from 2026-12-16 to
2026-12-17, and the comments below are three written comments on Shadow Masque posted to the course site on CourseWorks (Canvas), pasted by
Saad on 2026-12-17 ([`DECISIONS-2026-12-17.md`](../orchestration/DECISIONS-2026-12-17.md), "Showcase feedback, consent,
hypotheses, P05 traps (G5-SHOW)"). Commenters appear by code only (SF-1 to SF-3); their names are not in this log.
Timestamps are as shown in the paste (time zone not stated). The comments are written comments addressed to Saad
on the course site. This log does not treat them as a consent record. Saad's permission to use words verbatim covers his own
words (G5-PEER follow-up); the commenters' text is quoted here as feedback addressed to him.

Disposition of every item, from Saad: "any issues here we will call out future work due to not enough time". Each item
below is therefore **future work, not addressed before G5**. No Student decision was written for any item, nothing was
implemented, and no change to Shadow Masque is claimed to arise from them. The findings are paraphrases of the comment,
not interpretation beyond it.

| Code | Posted | Build stated | Gameplay evidence given |
| --- | --- | --- | --- |
| SF-1 | not shown in the paste | not stated | a rematch against the Aggressive AI (the commenter's account) |
| SF-2 | Dec 17, 4:25am | browser build | a backtrack near a gap (the commenter's account) |
| SF-3 | Dec 17, 3:23pm | not stated | the start of play, the instructions at the top of the page (the commenter's account) |

### 7.1 SF-1

**Observation (the commenter's account, verbatim):** "During a rematch against the Aggressive AI, I opened the Controls
panel to figure out how to perform a dive kick. I had all three hearts at the time, but when I closed the panel, I was
already looking at the "You Lost" screen. The first time I opened the panel, I noticed the warning that the match
would keep running. However, when I reopened it, the panel remembered my previous scrolling position, so the warning
was no longer visible."

**What the commenter liked, verbatim:** "I really appreciate the variety of moves available in the game".

**Commenter's own statement of effect, verbatim:** "This made me a little hesitant to check the controls during combat."

**Commenter's suggestion, verbatim:** "I think making it easier for new players to explore those moves could make the
learning experience even more enjoyable."

**Finding (restating the comment):** the Controls panel keeps its previous scroll position when reopened, so the
warning that the match keeps running was not visible on the second opening; the commenter lost a match while the panel
was open. The Controls panel is described in section 4.3. The commenter attributes the missed warning to the remembered scroll
position; the lost match is the commenter's account of events while the panel was open. Neither was reproduced for
this log.

**Disposition (Saad):** future work, not addressed before G5.

### 7.2 SF-2

**Observation (the commenter's account, verbatim):** "I tried the browser build, and I think the idea of disguising
yourself as a guard in a duel was really cool. What I noticed is that when I backtracked near a gap, the screen briefly
flashed and the platform next to my character looked different. I couldn't tell whether I'd dropped to another floor or
whether the platform itself had changed."

**Commenter's suggestion, verbatim:** "A clearer camera transition around drops would help me keep track of where I am."

**Finding (restating the comment):** around a drop near a gap the screen flashed and the platform looked different,
and the commenter could not tell whether they had dropped to another floor. Not reproduced for this log; no build
other than "browser build" is given.

**Disposition (Saad):** future work, not addressed before G5.

### 7.3 SF-3

**Observation (the commenter's account, verbatim):** "At the start my eyes went straight to the game window so I missed
the instructions at the top and for a moment I thought there wasn't anything telling me what to do. When I did look up
I got a little confused by 'careful-step key' because I didn't realise it meant Shift."

**Positive remarks, verbatim:** "I liked the little 'Done!' message when I got a move right." "What I liked about the
idea is that it's a duel where you don't always want the other person to know you're there. Being able to disguise
yourself as a guard makes me think about when to blend in and when to make a move, which feels like a fun twist on a
sword fight. Good work overall!"

**Commenter's suggestion, verbatim:** "Perhaps you could show 'Hold Shift + D' near the character when the player needs
it and leave the extra text on the right for later."

**Finding (restating the comment):** the on-page instructions at the top were missed at the start, and the label
"careful-step key" was not understood to mean Shift. The comment refers to a "Done!" message when a move is performed
correctly; it does not say which mode it saw, and this log does not assume one.

**Disposition (Saad):** future work, not addressed before G5.

### 7.4 What is not recorded

The "showcase" is Saad's posting of the game, played 2026-12-16 to 2026-12-17 (no event date or format exists to
record). Whether the three comments are all the comments or a selection (the paste holds three); the SF-1 posting time; the builds for SF-1 and SF-3; any Student decision beyond "future work".
These are not invented here.

## 8. Automated QA and evaluation (kept apart; not human playtests)

These verify code and behaviour; they are not participant evidence and are not counted in sections 4 or 5. The log
reports them only where a chain needs a verification link.

- Gate reports by task: [`REVIEW_LOG.md`](../orchestration/REVIEW_LOG.md) and `docs/final/orchestration/reports/`.
- Post-Gold: TUT-1 and TUT-1-c1, BL3 and BL3-EVAL-1, SPK-DEATH, AI3 and WEB-PARITY rows (2026-12-15 to 2026-12-17).
- CI for Gold and successors: run 49094967543 (Gold `eb997e6`, 4745 passed, 72 skipped, 49 xfailed); 49211981243
  (`c19f500`, 4746 passed); WEB-PARITY 4933 passed (REVIEW_LOG).
- The pre-Gold sessions S1 to S5 are Saad's own play; the QA and Evaluation reports that followed them are listed in
  [`PT-ISSUE-DRAFTS.md`](../orchestration/g5/PT-ISSUE-DRAFTS.md).
- Internal QA verification is a different kind of evidence from external playtest verification (LOG 11.7 makes the
  same point).

## 9. Corrections and discrepancies in historical records (shown, not rewritten)

[`LOG.md`](LOG.md) is kept exactly as it is (v1.4). Where this log differs from it, the difference is listed here. No
earlier record has been edited. Items marked **pending Saad** change nothing until he clarifies.

| # | Record | Issue | Treatment here |
| --- | --- | --- | --- |
| 1 | LOG 11.1 and 11.3 versus the TLTB host logs | P02 "eventually defeating the rival" has no matching logged win | Both shown (4.2). **Pending Saad (#352)**; the Telemetry Analyst's report (`G5-P02-telemetry.md`) finds the logs cover about 8 min 50 s of about 30 min. |
| 2 | P02 consent "Option A" versus [`CONSENT.md`](CONSENT.md) options (a) and (b); launch record "not recorded" | wording ambiguous; telemetry was collected | Shown (4.2). **Pending Saad.** |
| 3 | LOG 11.7 ("Changes made because of P02: none") versus LOG 7 (Controls panel from P02 feedback) | the log states both | Chain in 4.2 gives the panel as the change; the contradiction is named. Saad decides the wording. |
| 4 | LOG 11.2 attributes TLTB-001 to P02; the earlier launch record says the duels are not attributed | attribution unclear | Shown (4.2). **Pending Saad.** |
| 5 | LOG 6 "P01 (confirm)" | Saad's own marker | Kept; **Saad to confirm** the code. |
| 6 | Dates of the RC3 playtest and findings PT-4 to PT-7: the findings file and decisions say 2026-12-09; the GitHub issues for them were created 2026-12-06 and decisions #265 to #274 are dated 2026-12-07 and 12-08 | the dates cannot all be right | Quoted as recorded; **Saad to say** the date. |
| 7 | P04's opponent identity | LOG 13 already carries a correction note: the opponent was `baseline-4-spk1`, not `versus-baseline` and not Gold's default playable baseline | Kept; this log adds the SPK-DEATH caveat (4.4) as an inference. |
| 8 | [`PLAYTEST-P04-COMPARATIVE.md`](../orchestration/PLAYTEST-P04-COMPARATIVE.md) "Release" line still reads "candidate release; confirm session build" | stale header | The correction note and LOG 13.1 supply the confirmed build. |
| 9 | `G4_EVALUATION_SUMMARY.md` sentence "Both P04 opponents avoid spikes" | qualified by the later SPK-DEATH finding | Not edited. **Saad decides** whether to amend it. |
| 10 | `baseline-4-spk1` after SPK-DEATH-c1 means only the TR-3 and evaluation opponent; the playable scripted baseline is now **Default** | name drift | P04 keeps its historical name; readers should not equate it with Default. |
| 11 | LOG section 3 lists XGJT as the only 2026-11-27 session | the local telemetry holds seven rooms from that date | Appendix A. |
| 12 | GitHub issues PT-1 to PT-9 all open although gates closed long ago | stale issue state | Not a playtest record; closure drafts are in [`PT-ISSUE-DRAFTS.md`](../orchestration/g5/PT-ISSUE-DRAFTS.md). |

## 10. Future recommendations (only those already in a record)

| Recommendation | Source |
| --- | --- |
| Investigate counterstrategies to the PPO rival's disarm and attack sequences (open question) | LOG 9 (P01) |
| Monitor excessive avoidance and match pacing alongside the TR-3 evaluation | LOG 11.6 and 11.7 (P02) |
| Investigate the reduced perceived advantage of disguising | LOG 11.5 (P02), 13 (P04) |
| Monitor dive-kick timing | LOG 11.5 (P02) |
| Retain and monitor difficulty variation across players | LOG 12.4 (P03) |
| Further testing with more than one participant and a fixed order; record seeds and telemetry | LOG 13.5 (P04 limitations) |
| Showcase comments SF-1 to SF-3 (Controls-panel scroll position and match-running warning; camera transition around drops; start-of-play instruction placement and the "careful-step key" label): future work, not addressed before G5 | Saad, 2026-12-17; section 7 |
| TR-4 styles are additional opponents; TR-3 remains the default; TR-4 was not evaluated on the held-out test set; no claim that they outperform TR-3 or that Aggressive is the hardest | decision #359; V4 |

## 11. What Saad still has to supply or confirm

Answered on 2026-12-17 (Saad, including G5-PLG: the P02 explanation, the Cold G4 Playtest code and build, the showcase window): verbal consent for P02, P03 and Cold G4 Playtest (recorded as "verbal, no written record"); the
questions for P02 to P05 (section 2.1); the P05 trap statement (section 4.6); the showcase comments and their
disposition (section 7: future work).

1. **P02:** which consent option was read (the discrepancy with the saved files stands); whether a recording exists;
   which logged duel is P02's and where the winning round is; whether the telemetry covers the whole session; his
   decision after the Telemetry Analyst's report (`G5-P02-telemetry.md`).
2. **P03:** whether telemetry or a recording existed; server or hosted page; start time; relationship to the developer;
   which consent text was read.
3. **P04:** who read the consent text and which text; whether the participant played any other session; launch
   configuration; hardware; his view of the SPK-DEATH caveat; whether to amend "Both P04 opponents avoid spikes".
4. **Cold G4 Playtest:** that tag `gold` is the build meant (section 4.5); how to count the session (not a distinct-player
   count); which consent text was read. The code and the build label are Saad's (2026-12-17).
5. **P01:** confirm the code; explain the five unpublished 2026-11-27 rooms (appendix A).
6. **Hypotheses:** whether Saad wants his 2026-12-17 questions for P02 to P05 (section 2.1) mapped to any of H1 to H3
   and M1 to M3 (none is mapped here).
7. **Classmates (three):** the reply timestamps, the assignment source, session lengths and configurations. Content is in section 6; none of these is invented.
8. **Showcase (section 7.4):** not an event (answered); whether the three comments are all of them; the SF-1 posting
   time; the builds for SF-1 and SF-3. His disposition (future work) is recorded.
9. **Post-Gold:** whether he played the fixed Default, the three-baseline picker and the Pages page himself and when
   (V2 to V5 cover part); whether V4 also covered the hosted build; dates and comments to cite.
10. **Wording:** approve the LOG version bump (a v1.5 that points here) or keep this file as the G5 log;
    approve every interpretation (this draft adds none of its own: interpretations are Saad's quoted words, and the two
    inferences that are not his, the P04 caveat and the P04 to SPK-DEATH link, are labelled).
11. **RC3 playtest date** (section 9, item 6).
12. **P05:** findings and interpretation (none written here); the GitHub Pages build; whether to add a written consent
    record.
13. **Written consent:** consent for P02, P03, P05 and Cold G4 Playtest is verbal with no written record; whether to add a
    written note, and to which text each was read, is Saad's choice.

## Appendix A: Unclassified telemetry (excluded from all findings, decision D8)

The repository publishes two rooms from 2026-11-27: XGJT (1 duel, P01) and XUKM (6 duels, human against human)
([`telemetry/2026-11-27/README.md`](telemetry/2026-11-27/README.md); `summary.md` counts 13 seat logs). Saad's local,
git-ignored `traces/playtest/` directory holds seven rooms from that date (37 files): CKUM, EDGX, KTYV, SRRV, XGJT,
XRBW, XUKM. **The five unexplained rooms are CKUM, EDGX, KTYV, SRRV and XRBW.** Their provenance (who played, whether
anyone consented, which build) is not recorded anywhere, so they are not P-coded, not counted as sessions, and used in no
finding or tally. They are listed only so the discrepancy with LOG section 3 is visible. Who played XUKM is also
not stated in [`LOG.md`](LOG.md). **Saad to provide** the provenance if he wants any of these promoted to a session.

## Appendix B: Sources

[`LOG.md`](LOG.md) v1.4; [`PROTOCOL.md`](PROTOCOL.md); [`CONSENT.md`](CONSENT.md); [`COLD_START_NOTES.md`](COLD_START_NOTES.md);
[`P02-LAUNCH-RECORD.md`](P02-LAUNCH-RECORD.md); the P02, P03, P04, RC4 and RC5 records and
[`PLAYTEST-FINDINGS-2026-12-05.md`](../orchestration/PLAYTEST-FINDINGS-2026-12-05.md) in `docs/final/orchestration/`;
[`REVIEW_LOG.md`](../orchestration/REVIEW_LOG.md); [`DECISIONS-2026-11-28.md`](../orchestration/DECISIONS-2026-11-28.md) and
[`DECISIONS-2026-12-17.md`](../orchestration/DECISIONS-2026-12-17.md); task briefs `tasks/SPK-DEATH.md`,
`SPK-DEATH-c1.md`, `TUT-1-c1.md`, `BL3.md`, `AI3.md`, `WEB-PARITY.md`; the P05 telemetry report [`G5-FPT-telemetry.md`](../orchestration/reports/G5-FPT-telemetry.md); and the read-only audit
[`g5/C-playtest-evidence.md`](../orchestration/g5/C-playtest-evidence.md) (2026-12-17), whose headline findings 1 to 9
this document follows.
