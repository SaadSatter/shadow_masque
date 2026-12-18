# Shadow Masque: Final Playtest Log (G5)

**Version 1.0, 2026-12-17. Approved by Saad (v1.0, 2026-12-17; his G5-FINAL clarifications,
[`SAAD-2026-12-17-G5-FINAL.md`](../orchestration/inputs/SAAD-2026-12-17-G5-FINAL.md), sections 1 to 12).**
Base: `g5/closure`. Delivered game-code commit: dev `851241a`. Gold: tag `gold` (`eb997e6`).

This is the authoritative G5 playtest deliverable (rubric criterion 5). [`LOG.md`](LOG.md) (v1.4) is kept unchanged as a
historical record; this log links to it and, in section 9, shows where it differs. Interpretations are Saad's: where this
document says "Saad", it quotes or restates his record or his 2026-12-17 clarifications; nothing is added to them.
Consent for the sessions after P01 was verbal; no signed or contemporaneous written consent record exists for any of
them, and none is claimed.

## 0. Rubric map (criterion 5)

| Required | Where |
| --- | --- |
| Hypotheses | section 2 (frozen 2026-11-27; session questions, wording supplied 2026-12-17) and the "Hypothesis" row of each playtest |
| Consent | "Consent" row of every playtest |
| Anonymous observations | "Observations" block of every playtest, before any finding or interpretation |
| Build and configuration versions | "Build and configuration" row of every playtest |
| Changes, and the link to the finding that prompted each | the Observation, Finding, Student decision, Implementation, Verification chain in each playtest, and section 8 |
| Verification | "Verification" column of each chain; human verification (section 5) is kept apart from automated tests (section 8) |
| Future recommendations | per playtest, and section 10 |
| The three assigned classmates' Gold builds | section 6 |
| Showcase feedback on Shadow Masque | section 7 (SF-1 to SF-3, verbatim, with Saad's disposition) |
| Observable behaviour before interpretation | each playtest lists observations first |

## 1. Conventions

- **Anonymous codes.** P01 to P05 are participant codes. The informal 2026-12-14 cold-start session uses the code
  **Cold G4 Playtest**, chosen by Saad; its source note ([`COLD_START_NOTES.md`](COLD_START_NOTES.md)) identifies the
  participant only by this code, and no name is recorded in this log. Anonymising is not evidence of consent; each session's
  consent row states what Saad recorded.
- **Human playtests only** in sections 4 to 7. Automated QA, Evaluation runs, CI and headless browser checks are a
  different kind of evidence and are listed apart in section 8.
- **Saad's own play** (section 5) is not participant evidence: no consent applies to himself.
- **"Not recorded"** means no record supplies the detail; it does not claim nothing happened.
- **Unclassified telemetry** (appendix A) is excluded from every finding.

## 2. Hypotheses

### 2.1 Frozen 2026-11-27 (decision #126, commit `54445c2`)

Test question (#150): can a first-time player understand and complete the core gameplay loop against the trained AI
rival without external assistance? Full table: [`LOG.md` section 1](LOG.md#1-hypotheses-written-and-committed-before-the-first-session).
H1: players misidentify the disguised policy rival more often than the disguised scripted rival. H2: rounds against the
policy rival are rated more tense. H3: players can follow the core loop without help after one round. M1 (competition):
rematch within 30 s. M2 (mastery): after a loss, a different approach. M3 (thrill): a spoken reveal reaction per round with
an encounter.

### 2.2 Session questions for P02 to P05 (Saad's intent; wording supplied 2026-12-17)

These are the questions Saad intended to investigate in each session. He supplied their wording on 2026-12-17, after the
sessions; no record shows they were committed before the sessions, and they are not claimed as pre-registered. They are
not new retrospective research questions, and they do not replace the objectives recorded at the time (per-session rows).

| Code | Saad's question (verbatim) | Relation to H1 to H3, M1 to M3 |
| --- | --- | --- |
| P02 | "how quickly can someone beat a baseline vs AI, baseline was very easy in comparison and AI was too difficult" | none; not mapped |
| P03 | "can an easier AI and Controls Panel help guide a smoother transition into the game" | related to H3 (following the core loop without help); not a test of H3 as worded |
| P04 | "Compared a stronger baseline against the AI" | none; not mapped |
| P05 | "does a tutorial + different types of baselines and AI models help make stepping stones to getting into the game" | related to H3 (onboarding); not a test of H3 as worded |

Mapping approved by Saad on 2026-12-17 as his interpretation: P03 and P05 are related to H3 but do not directly test it as originally formulated; P02 and P04 stay unmapped ([decision](../orchestration/DECISIONS-2026-12-17.md#g5-final-follow-up-saad-2026-12-17-verbatim)).

The P02 wording states the question; it is not a result from the logs (see 4.2 and 4.6 for what was observed).

## 3. Index of playtests

| Code | Date | Kind | Participant | Opponent | Build | Consent | Record |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P01 | 2026-11-27 | external, online server, room XGJT | anonymous | trained PPO (`ppo-run-1`) | `main` cca7002 | option (b), #130 | [LOG 3 and 4](LOG.md#3-sessions-and-consent) |
| P02 | 2026-12-11 | external, remote | anonymous | TR-3 | e7a3145 | verbal: anonymous observations, telemetry, gameplay recording | 4.2 |
| P03 | 2026-12-13 | external, Controls-panel verification | anonymous | TR-3 | `gold-controls-panel` (`c19f500`) | verbal: anonymous observations only | 4.3 |
| P04 | 2026-12-14 about 01:00 ET | comparative | anonymous, new participant | `baseline-4-spk1`, then TR-3 | `gold-controls-panel` plus one local change | verbal: anonymous observations only | 4.4 |
| Cold G4 Playtest | 2026-12-14 | informal cold start | anonymous, new and distinct | none recorded | `gold-controls-panel` (`c19f500`) | verbal: anonymous observations and telemetry | 4.5 |
| P05 | 2026-12-17 | external; GitHub Pages sessions (unlogged) and online-server matches (recorded) | anonymous | human, `baseline-skirmisher`, `ai-easy` (TR-3) | Pages: latest deployed G5 build (`851241a`); server: course commit `291978a`, build `0378fa32` | verbal: anonymous observations, telemetry, gameplay recording | 4.6 |
| V1 to V9 | 2026-12-15 to 2026-12-17 | Saad's post-Gold verification play | Saad | Default, baselines, AIs, tutorial, hosted page | section 5.1 | not applicable | 5.1 |
| S1 to S5 | 2026-12-05 to 2026-12-10 | Saad's pre-Gold playtests | Saad | TR-2, `spk4` | section 5.2 | not applicable | 5.2 |
| Classmates (3) | 2026-12-14 to 12-15 | Saad played the three assigned Gold builds | Saad | The Ninth Life, The Last Source, Gnome Heist | section 6 | not applicable | 6 |
| Showcase SF-1 to SF-3 | 2026-12-16 to 12-17 | three written comments (CourseWorks) | commenters, by code | n/a | SF-1 without the tutorial; SF-2 and SF-3 with it | not a consent record | 7 |

## 4. External and participant playtests

### 4.1 P01, 2026-11-27, room XGJT

| Field | Value (source) |
| --- | --- |
| Hypothesis | Session type A1; tests H3 (frozen, 2.1). "H3 not assessed in this session." ([LOG section 3 note](LOG.md#3-sessions-and-consent)) |
| Consent | Option (b) read and agreed (decision #130); notes publishable: yes. Not a signed record. |
| Participant | P01, external; Saad confirms P01 was the participant in room XGJT (2026-12-17). |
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

### 4.2 P02, 2026-12-11

| Field | Value (source) |
| --- | --- |
| Hypothesis | Recorded objective: "combat learnability, environmental hazards, and the gameplay experience against TR-3" ([P02 record](../orchestration/PLAYTEST-P02-2026-12-11.md)). Session question: section 2.2. |
| Consent | Verbal, obtained by Saad: anonymous observations, telemetry collection and gameplay recording (Saad, 2026-12-17). The exact historical option label is not reconstructed. |
| Participant | P02, external, first-time player, remote. |
| Build and configuration | commit `e7a3145a`; banner build `d4d9b110`; `SM_RIVAL=tr3`; TR-3 weights SHA-256 `7723bcee...f7ab`; seed 0; 3,600 frames; local server `--playtest --neutral`, reached through a tunnel (not the hosted page). |
| Recording and telemetry | No gameplay recording was saved (Saad). Available telemetry: room TLTB; only duel TLTB-001 is confirmed by Saad as P02's. It is incomplete and does not represent the whole session. |

**Observations (Saad's record, [LOG 11.3](LOG.md#11-version-11-update-g4-2026-12-13-session-p02)):** the player died to
spikes early; defeated a guard as familiarity grew; lost the first few attempts against TR-3; adapted with sword throws
and repositioning; "losing their first few attempts before eventually defeating the rival once". Questionnaire
(session-level, verbal): tension 6/10; fairness 7/7; would play again yes; dive kick "difficult to time and took some
getting used to"; guards and traps made it more interesting. About 30 minutes (Saad's figure).

**Telemetry and the reported victory.** The Telemetry Analyst's report
([`G5-P02-telemetry.md`](../orchestration/reports/G5-P02-telemetry.md), `f8b9543`) reads the available room TLTB:
TLTB-001 (813 frames) was lost by seat A, confirmed by the engine's own duel trace. Saad's clarification (2026-12-17):
only TLTB-001 belongs to P02 (TLTB-002 is not attributed to P02), and the reported victory against TR-3 occurred on
another device, which is why no win appears in the available telemetry. Two kinds of evidence are therefore kept apart:
the win is **Saad's firsthand observation, not verified by telemetry**; TLTB-001 is **independently logged** and shows a
loss. The winning match has not been independently verified. The telemetry schema has no spike row, so "died to spikes
early" is neither supported nor contradicted by the logs.

**Findings (Saad, LOG 11.5 triage):** early spike deaths, learnability, retain and monitor; difficulty defeating TR-3,
balance observation, accept for release; avoidance-oriented rival behaviour, accept with monitoring; guards and traps,
positive, retain; reduced perceived disguise advantage, proposed future investigation; dive-kick timing, proposed future
monitoring. "No reproducible software defects were identified."

| Observation | Finding | Student decision | Implementation | Verification |
| --- | --- | --- | --- | --- |
| Controls and a demonstration were needed before play; dive kick hard to time | Onboarding and combat learnability | Saad, 2026-12-13: add an accessible in-game Controls panel; the panel was a direct response to P02's onboarding and combat-learnability feedback (Saad, 2026-12-17). Retain TR-3 (#307) | Controls panel, dev PR #87 `c19f500`, build `1023d542`, tag `gold-controls-panel` | Internal: CI run 49211981243 (4746 passed, 72 skipped, 49 xfailed). Human: P03 (4.3). A dedicated QA report for #87 was not found |
| TR-3 hard to defeat; avoidance-oriented | Balance, AI behaviour | #307: retain TR-3; accept with monitoring | none | none |
| Early deaths to spikes | Learnability | Retain and monitor | none from P02 | none |

[LOG 11.7](LOG.md#11-version-11-update-g4-2026-12-13-session-p02) says "Changes made because of P02: none"; this log
resolves that against Saad's clarification: the Controls panel was a change made in response to P02 (section 9, item 3).

**Future recommendations (Saad, LOG 11.7):** monitor excessive avoidance and match pacing; investigate reduced disguise
advantage; monitor dive-kick timing.

### 4.3 P03, 2026-12-13, Controls-panel verification

| Field | Value (source) |
| --- | --- |
| Hypothesis | The change under evaluation is the Controls panel (PR #87). Session question: section 2.2. |
| Consent | Verbal, obtained by Saad: anonymous observations only (Saad, 2026-12-17). |
| Participant | P03, external, new external player. |
| Build and configuration | `1023d542`, tag `gold-controls-panel`, dev commit `c19f500`; TR-3 weights unchanged (`7723bcee...`). Played through the online server using Cloudflare. Session length about 15 to 25 minutes (Saad's figure). Session start time: not recorded. |
| Recording and telemetry | Neither gameplay recording nor telemetry was collected (Saad). |

**Observations (Saad's record, [LOG 12.2](LOG.md#12-version-13-update-g4-2026-12-14-session-p03)):** the player
referenced the Controls panel while learning; adapted to the mechanics faster than P02; defeated TR-3 on the first
attempt; did not encounter the dive-kick difficulty reported in P02; no specific bugs observed. The player found the AI an
engaging starting point and the two-player mechanics interesting; no control, dive-kick or difficulty issues, no further
suggestions. Saad's session-level checks (LOG 12.3): all seven verification areas "Pass"; action-by-action results were
not recorded.

**Findings (Saad):** the panel improves access to instructions; the improvement cannot be attributed only to the panel
because P02 and P03 were different participants (LOG 12.4).

| Observation | Finding | Student decision | Implementation | Verification |
| --- | --- | --- | --- | --- |
| P02 needed an explanation and found dive kick hard; needed several attempts (4.2) | Panel should improve access to instructions | Retain the Controls panel and the existing mechanics; retain TR-3 (LOG 12.5) | PR #87 `c19f500` | Human: this session, pass at session level, not attributable to the panel alone |

**Future recommendation (Saad):** retain and monitor difficulty variation across players (LOG 12.4).

### 4.4 P04, 2026-12-14 about 01:00 ET, comparative playtest

**Caveat that applies to every number below (consistent with the final [AAR](../AAR.md)).** P04's scripted opponent was
the spike-aware baseline `baseline-4-spk1` (not `versus-baseline`, and not Gold's default playable baseline), on
`gold-controls-panel` `c19f500` plus one local, unreleased change that selected it (later committed as `94083ec`). The
baseline incorporated spike-avoidance behaviour but could still be pushed onto spikes while fighting a guard
(Saad's SPK-DEATH report, 2026-12-15; fixed in [PR #105](https://github.com/SaadSatter/shadow_masque/pull/105)). This is
not a general failure of spike avoidance and not a confirmed defect affecting the P04 matches. Whether it influenced P04's
results cannot be established from the available evidence, because P04 has no telemetry. Historical evaluation records
are unchanged.

| Field | Value (source) |
| --- | --- |
| Hypothesis | Recorded objective: does the trained PPO rival offer a distinctive experience compared with the scripted baseline ([P04 record](../orchestration/PLAYTEST-P04-COMPARATIVE.md) section 1). Session question: section 2.2. |
| Consent | Verbal, obtained by Saad: anonymous observations only (Saad, 2026-12-17). |
| Participant | P04, a new participant. |
| Build and configuration | As the caveat above, played on a local server. Launch settings and seeds: not recorded. Telemetry: none. Duration 20 minutes. Order fixed: baseline first, then TR-3. |

**Observations (participant-reported, [LOG 13.2 and 13.3](LOG.md#13-version-14-update-g4-2026-12-14-p04-comparative-human-playtest); no telemetry):**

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

**Findings (Saad's record):** the scripted baseline was easily exploited with throws and traps; TR-3 had to be chased and
was less predictable; the participant preferred TR-3; disguises mainly recovered weapons (disguise limitation accepted for
G4). The preference for TR-3 is valid qualitative feedback; the comparison is not controlled evidence of learned-agent
superiority.

| Observation | Finding | Student decision | Implementation | Verification |
| --- | --- | --- | --- | --- |
| Baseline easy, TR-3 preferred | TR-3 is the more engaging rival; disguise gives limited deception | Retain TR-3; accept the disguise limitation for G4 (LOG 13.4; Saad, 2026-12-14) | none | none |

**Limitations (Saad, LOG 13.5):** one participant; order fixed; no telemetry; seeds and equivalence not recorded;
participant-reported outcomes.

### 4.5 Cold G4 Playtest, 2026-12-14, informal cold-start session

| Field | Value (source) |
| --- | --- |
| Hypothesis | None stated. [`COLD_START_NOTES.md`](COLD_START_NOTES.md) says it is "not a P-numbered playtest record". |
| Consent | Verbal, obtained by Saad: anonymous observations and telemetry (Saad, 2026-12-17). Consent to telemetry is not evidence that telemetry was collected. |
| Participant | Cold G4 Playtest, a new, distinct participant. |
| Build and configuration | `gold-controls-panel`, development commit `c19f500` (Saad, 2026-12-17). Date 2026-12-14. What exists: [`COLD_START_NOTES.md`](COLD_START_NOTES.md) records no recording, questionnaire or telemetry for this session; no telemetry file for it is known. |

**Observations.** Saad's account, quoted in the note: the participant "cold started and tried playing the game". Saad's
firsthand observation (2026-12-17): the participant repeatedly pressed Space expecting to jump and kept forgetting that W
was the jump key. The participant's two recommendations, as Saad reports them: (1) an end screen that makes it easy to go
back to the main menu; (2) a separate tutorial, because there are many different mechanics. "Its fine for a slow start,
but not a quick cold start."

**Findings.** (1) Returning to the main menu was difficult. (2) The Space/W observation shows that providing a Controls
panel alone was insufficient for an intuitive cold start. Saad's interpretation: the game needed a dedicated tutorial that
let players practise the mechanics rather than only read about them. This session motivated both the end-of-game screen
and the separate tutorial mode.

| Observation | Finding | Student decision | Implementation | Verification |
| --- | --- | --- | --- | --- |
| Participant had difficulty going back to the menu | An end screen should make going back easy | Saad finished it and added it to the Gold release ([note](COLD_START_NOTES.md)) | End-of-duel popup with Rematch and Main menu: dev PR #99 `2841d2a`, build `37566ffd`, tag `gold-end-screen` | Automated: CI (4746 passed, Python 3.11 and 3.12); no dedicated QA report found. Later human: P05 used the end screen to return to the menu (4.6) |
| Repeated Space presses; forgot W is jump, despite the Controls panel | A Controls panel alone is not enough; a practice tutorial is needed (Saad's interpretation) | Saad: "a bug fix or polish before G5" ([note](COLD_START_NOTES.md)) | TUT-1 tutorial mode: dev PR #103 `ff4bd4a` (2026-12-15) | Automated: QA `c735322`, Eval `ad6f628`; TUT-1-c1 QA `0d59365`, Eval `d05440b` (4790 passed, 72 skipped, 49 xfailed). Human: Saad's browser check "Tutorial looks good!" (V1, 5.1); P05 (4.6) |

**Future recommendation:** none beyond the two items.

### 4.6 P05, 2026-12-17, final external playtest (G5-FPT)

Sources: the Telemetry Analyst's report [`G5-FPT-telemetry.md`](../orchestration/reports/G5-FPT-telemetry.md) (`6e5e882`),
Saad's statements in [`DECISIONS-2026-12-17.md`](../orchestration/DECISIONS-2026-12-17.md) ("Final external playtest
(G5-FPT)") and his clarifications (G5-FINAL section 6). Traces stay in Saad's git-ignored `traces/` and are not committed.

| Field | Value (source) |
| --- | --- |
| Hypothesis | Session question: section 2.2. |
| Consent | Verbal, obtained by Saad: anonymous observations, telemetry and gameplay recording (Saad, 2026-12-17). |
| Participant | P05, external; the tester opened the room and was seat A in VSVY, RNRH and GKTY. Saad played the human seat B in VSVY. |

Timing of the GitHub Pages sessions: they took place before PR #108 (merged to dev `main` at 2026-12-18T00:27Z, 7:27 p.m. ET on 17 Dec) changed the site, so they ran on the G5 build `851241a` (Saad, 2026-12-17, [decision](../orchestration/DECISIONS-2026-12-17.md)).
| Build and configuration | **GitHub Pages sessions (unlogged):** the latest deployed G5 build, associated with dev commit `851241a` (Saad); browser-only build, so no server logs. **Online-server matches (recorded):** Cloudflare-hosted server, course commit `291978a`, build `0378fa32` (from `server.log`, `verify.py` and `local-manifest.json`); run without `--playtest`, so no per-seat telemetry, only 14 input traces; seed 0 in all 14. |
| Excluded | Four zero-frame files (KLKJ, NMTZ, NHEL, PJNW); Saad: "The four empty rooms you can ignore." |

**Observations, counted from the traces (10 duels; replay of every file reproduced its recorded `state_hash`):**

| Room | Duels | Opponent of seat A | Seat A wins | Seat B wins | Frames per duel (12 = 1 s) |
| --- | ---: | --- | ---: | ---: | --- |
| VSVY | 3 | human (Saad, seat B) | 2 (006, 007) | 1 (005) | 908, 68, 856 |
| RNRH | 3 | `baseline-skirmisher` | 1 (010) | 2 (008, 009) | 603, 482, 527 |
| GKTY | 4 | `ai-easy` (TR-3) | 0 | 4 (011 to 014) | 166, 459, 398, 282 |

Recorded results for the participant: Human vs Human 2 wins, 1 loss; Skirmisher baseline 1 win, 2 losses; Easy AI (TR-3)
0 wins, 4 losses.

- All 10 recorded duels ended with an engine result before the 3,600-frame limit (longest 908 frames); `forfeit` is null
  in all 10. Accepted inputs by seat A per duel: 25 to 413.
- Mechanics started by the engine (replay): `TAKE` 0 in all 14 files; no seat was disguised in any duel; `RIG` was started
  in 2 of 10 duels (VSVY-007 seat A, VSVY-005 seat B); none against an automated rival. `SWEEP` by seat A in 2 duels,
  `LUNGE`, `THROW` and `KICK` in 4, `DRAW` in 8 of 10.
- Gaps of 36 or more frames with no accepted input (a rough stall signal): 7 in the 10 duels, longest 76 frames (6.3 s).
- Not shown by the traces: wall-clock time, who the persons were, rematch use, per-duel build, refused inputs.

**Facilitator observations (Saad, verbatim):**

- "They never quit cause each duel reached the end"
- "GKTY was him but he was trying to beat the guard"
- "During the github pages he played the tutorial which got him a quick handle on things. The End screen allowed for a quick fall back to the main menu to try different play options. He couldn't beat the guards so didn't use disguises"
- "He tried laying traps which was an interesting addition in the game that no one else tried"
- "He also used the github pages for more platesting before I figures out the logs." The Pages sessions left no logs
  (browser-only build, no server).

Trap placement (Saad): "no other play tester except P05 tried placing traps before." The traces agree: `RIG` was
started by seat A (P05) in VSVY-007; the other `RIG` (VSVY-005) was seat B, the human seat Saad played. The traces do not
name persons.

**Findings (Saad, approved 2026-12-17).** The tutorial and the improved end-of-game navigation gave a smoother
introduction: the participant quickly became familiar with the controls through the tutorial and used the ending screen to
return to the main menu and try different options. The participant attempted to place traps, which previous external
playtesters had not; this showed exploration beyond basic sword fighting. The participant struggled to defeat guards and
therefore did not experience the disguise mechanic: understanding the controls does not necessarily translate into
mastering combat and the more advanced strategic mechanics. The four Easy AI (TR-3) losses are not evidence that the Easy
AI was too challenging: the participant mainly used that mode to try to defeat guards, so the difficulty was associated
with guard combat rather than necessarily the learned rival. The results are valid recorded outcomes but establish no
reliable difficulty ranking. Overall the playtest gives qualitative support for the tutorial, the improved navigation and
the expanded opponent selection. It does not establish that the tutorial alone caused improved learning, or that the
opponents form a consistent difficulty progression.

| Observation | Finding | Student decision | Implementation | Verification |
| --- | --- | --- | --- | --- |
| Tutorial played on Pages; end screen used to return to the menu; 10 of 10 recorded duels ended | Smoother introduction (qualitative); no causal claim | Retain the tutorial, end-of-game navigation and expanded opponent selection for G5; no additional gameplay changes before submission (Saad) | none new from P05 (features already built: PR #103, #99, #104, #106) | Human: this session. Automated: replay reproduced the recorded `state_hash` of all 10 duels |
| Struggled to defeat guards; disguise not used; traps tried | Control mastery does not imply combat or strategic mastery | Recommendations below are deferred | none; deferred | none |

**Future recommendations (Saad approved; deferred to future development, not implemented):**

1. Introduce additional guidance for defeating guards and obtaining disguises.
2. Explore more approachable starting opponents for inexperienced players.
3. Investigate whether players progressively explore more advanced mechanics after completing the tutorial.
4. Conduct further onboarding and opponent-selection playtests with multiple participants and consistent telemetry
   collection.

These are not evidence that TR-3 itself was too difficult during P05.

## 5. Saad's own play: post-Gold verification and earlier personal playtests

These are developer sessions with no consent field. The records state no hypothesis for them; the change under
verification is named instead.

### 5.1 Post-Gold sessions (REVIEW_LOG, 2026-12-15 to 2026-12-17)

| Code | Date | Build and configuration (as recorded) | Saad's words (verbatim from the record) | Chain (Observation to Verification) |
| --- | --- | --- | --- | --- |
| V1 | 2026-12-15 | browser, `origin/task/TUT-1` @ `37b94fa` | "Tutorial looks good!" ([REVIEW_LOG](../orchestration/REVIEW_LOG.md), TUT-1 Saad play-through row) | Cold G4 Playtest finding 2, then TUT-1 PR #103, QA and Eval (4.5). QA and Evaluation did not open the tutorial in a browser; V1 is the human browser evidence. |
| V2 | 2026-12-15 | online server `--lan --port 8766`, Baseline mode, seed 0; trace `evidence/SPK-DEATH/duel-VEPF-001-seed0.json` (rival `baseline`, won:A at 87 frames, 0 fallbacks) | "There is an issue or bug with the existing baseline, it dies almost immediately by being pushed into spikes when fighting the guard"; after playing the spike-aware build: "Yes the spike aware is still dying immediately" ([`tasks/SPK-DEATH.md`](../orchestration/tasks/SPK-DEATH.md)) | Observation (V2) to Finding (QA reproduction: death at frame 86 against an idle seat, seeds 0 to 11) to decision (Saad: name it "Default", keep the lobby label "Baseline", edit the tests; Gate 2 waived, #349) to PR #105 `f5b339b` to automated verification (`reports/SPK-DEATH-qa.md`, gate commit `903c27f`: 0 spike deaths in 90 runs; caveat: early sword losses against an active opponent). |
| V3 | 2026-12-16 | local server (port not recorded), after playing Hunter, Skirmisher, Disarmer and Default | "Okay the three baselines are good, and the default" (REVIEW_LOG 2026-12-17, #347) | Saad's request (BL3) to PR #104 `6b3f840` to QA `a3753e3`, `e9b02d3`; Eval `e5ef082`, `c65a3a7` (4839 passed). An approval of the implementation, not a claim about comparative strength. |
| V4 | 2026-12-16 | local server port 8768 on `2c31b21` | "I played all three and its good, aggressive isn't necessarily the hardest, but different which is what I was going for. A different play style that makes user try to adapt to throwing swords" | Saad's request (AI3) to PR #106 `24a0452` to QA `cf6e4d5`, Eval `3bbb102` (46-14, 70-12, 50-26 of 96 pairwise; all beat Default about 90-6; Easy weakest head to head). TR-4 was not evaluated on the held-out test set (#359). |
| V5 | 2026-12-16 | WEB-PARITY page at 127.0.0.1:8790, built from `task/WEB-PARITY` (commit not recorded) | "Okay this is fine then, you can merge it, it is running normal now" (#347) | Saad's complaint (the hosted page could not pick baselines or AI models) to PR #107 `851241a` to QA `f5288ec` (real Chromium and Pyodide), Eval `393da2d` (21 of 21 parity games identical; 0 over budget at 1x and 4x CPU throttle) (4933 passed). |

**Additional firsthand confirmations (Saad, 2026-12-17).** These supplement the local-server evidence above and the
automated QA in section 8. No date, commit, match result or observation is recorded for them, and none is supplied here.

| Code | Saad confirms he personally |
| --- | --- |
| V6 | played Default after the spike-death fix |
| V7 | played Hunter, Skirmisher and Disarmer on the hosted page |
| V8 | played Easy, Average and Aggressive on the hosted page |
| V9 | verified the deployed GitHub Pages version after WEB-PARITY |

Saad's 2026-12-17 statement that he approved all post-Gold changes, and his reason ("to improve onboarding, provide
greater opponent variety, and address gameplay issues"), are in
[`DECISIONS-2026-12-17.md`](../orchestration/DECISIONS-2026-12-17.md) (#347).

### 5.2 Pre-Gold personal playtests (verbatim quotations are in the cited records)

| Code | Date as recorded | Build | Observation (Saad's words, in the record) | Decision, change and verification |
| --- | --- | --- | --- | --- |
| S1 | 2026-12-05 | `experiment/scroll` c604be6 vs TR-2 | PT-1 side-scroll visibility; PT-2 jump over opponent interrupted; PT-3 request (opponent health) ([findings section 1](../orchestration/PLAYTEST-FINDINGS-2026-12-05.md)) | #226, #227, #228 to #231; PT-2 PR #56 `afddd45`; PT-3 PR #57 `8f0560d`; QA and Evaluation reports named in [`PT-ISSUE-DRAFTS.md`](../orchestration/g5/PT-ISSUE-DRAFTS.md) |
| S2 | 2026-12-06 | candidate `b3f84ac` | "I reject PT-1's current visual design" ([section 3](../orchestration/PLAYTEST-FINDINGS-2026-12-05.md)); screenshot referenced, not attached | #240 to #246; PT-1R PR #62 `4568dbf` |
| S3 | 2026-12-09 (Saad's confirmed date; section 9, item 6) | RC3 `cb15ff2` | "The side-scrolling and full-screen visibility are acceptable for now"; PT-4 sword drops in front; PT-5 gate flip; PT-6 spikes; PT-7 knockdown (section 4 of the findings) | #247 to #251, #254, #258, #259, #264 to #281; PRs #71, #72/#73, #74, #75, #76, #79 (see `PT-ISSUE-DRAFTS.md`) |
| S4 | 2026-12-08 | RC4 engine `25f7f06`, TR-2, `spk4` | Throw animation stops at the winding frame; heart loss should happen when the sword hits; dive kick "stops midway and does a roundhouse kick" ([RC4 record](../orchestration/PLAYTEST-RC4-2026-12-08.md)) | #289, #290-RC4; RC4-THROW and RC4-DK work, PR #82 `967f9d9`; QA `RC4-THROW-fix2-qa` ACCEPT, `RC4-DK-qa` |
| S5 | 2026-12-10 (decision #295; the record file is named 2026-12-09) | RC5 `d312a56` | No issues reported; "I have completed RC5 human playtesting and am satisfied with the gameplay" ([RC5 record](../orchestration/PLAYTEST-RC5-2026-12-09.md)) | #295: human playtest gate passed (old dive-kick strip used) |

Other personal sessions exist in the decision records (online playtest 2026-11-25, decision #94; scrolling builds
2026-11-30 and 12-01, #173, #178). They are not summarised here.

## 6. Three assigned classmates' Gold builds (content from Saad, 2026-12-17)

Source of every observation, recommendation and decision below: Saad's message of 2026-12-17, copied verbatim in
[`DECISIONS-2026-12-17.md`](../orchestration/DECISIONS-2026-12-17.md), "Classmates' Gold builds (G5-PEER)". Nothing is
added to it. Saad confirms he personally played all three games before writing his peer-review replies on 2026-12-14 to
2026-12-15, and supported Gold approval for all three. These are **three completed peer playtests**; Saad is the
player (and the reviewer), the classmates were not present as participants.

Conventions for this section: the three peers are public course submissions, so they are named by game and repository,
not given anonymous codes (the existing participant codes P01 to P05 and Cold G4 Playtest are unchanged). Feedback channel: Saad's
written peer review, submitted on CourseWorks (Canvas), 2026-12-14 to 12-15. The classmates were assigned through the CourseWorks assignment/discussion. The configuration is "Gold", with approximate playtimes below. Browser or local, device and settings are not recorded; Saad is the player, so no participant consent applies.
Quotation: may quote: yes (Saad allows his words to be used verbatim or paraphrased). Observation, interpretation and recommendation are kept in separate fields. No field below
says that a peer playtest caused a change to Shadow Masque, and no record establishes one.

| Field | Peer A: The Ninth Life | Peer B: The Last Source | Peer C: Gnome Heist |
| --- | --- | --- | --- |
| Repository | `final-nicoh-yay` | `final-rogerwangdev` | `final-jarrettchen217` |
| Commit Saad names | Gold commit `dc9fd3b` | **Recording** commit `402485c` (not the Gold release commit) | Gold candidate commit `7ae27c5` |
| Verified Gold release and commit (section 6.1) | release `gold`, tag commit `dc9fd3b` (matches) | release `gold`, tag commit **`e0bfc84`** (differs from `402485c`) | tag `gold`, commit `7ae27c5` (matches); no Release object |
| Date of play | 2026-12-14 to 12-15 (Saad's reply window; per-game date not recorded) | same | same |
| Approximate playtime (Saad) | 20 minutes | 25 minutes | 10 minutes |
| Build actually played | commit `dc9fd3b` named by Saad as Gold; build played not separately recorded | tag `gold`, commit `e0bfc84` (Saad's statement; tag checked 2026-12-17); `402485c` is the recording commit, kept for context only | commit `7ae27c5` named by Saad as Gold; build played not separately recorded |
| Configuration | Gold (Saad); browser or local, device: not recorded | Gold (Saad); same | Gold (Saad); same |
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
| Reply URLs and timestamps | On CourseWorks (Canvas), not publicly linkable; timestamps not recorded. They are not in any of the three repositories. Saad supplied a ChatGPT share link to his three Braintrust replies; it was not accessible (it returned no reply text) and is not cited as evidence. |
| Assignment source | The CourseWorks assignment/discussion (Saad); not in any repository. |

## 7. Showcase feedback on Shadow Masque (decision #351; content from Saad, 2026-12-17)

Source and channel: this was not a specific showcase event. Saad (2026-12-17): "Showcase wasn't a specific showcase, I
posted the game and people played it between Dec16 to today." People played the posted game from 2026-12-16 to
2026-12-17, and the comments below are three written comments on Shadow Masque posted to the course site on CourseWorks (Canvas), pasted by
Saad on 2026-12-17 ([`DECISIONS-2026-12-17.md`](../orchestration/DECISIONS-2026-12-17.md), "Showcase feedback, consent,
hypotheses, P05 traps (G5-SHOW)"). Commenters appear by code only (SF-1 to SF-3); their names are not in this log.
Timestamps are as shown in the paste (time zone not stated). The comments are written comments addressed to Saad
on the course site. This log does not treat them as a consent record. Saad's permission to use words verbatim covers his own
words (G5-PEER follow-up); the commenters' text is quoted here as feedback addressed to him.

Saad confirms the three supplied comments are all the showcase feedback he received. Disposition of every item, from Saad: "any issues here we will call out future work due to not enough time". Each item
below is therefore **future work, not addressed before G5**. No Student decision was written for any item, nothing was
implemented, and no change to Shadow Masque is claimed to arise from them. The findings are paraphrases of the comment,
not interpretation beyond it.

| Code | Posted | Build (Saad, 2026-12-17) | Gameplay evidence given |
| --- | --- | --- | --- |
| SF-1 | not shown in the paste | a version without the tutorial | a rematch against the Aggressive AI (the commenter's account) |
| SF-2 | Dec 17, 4:25am | browser build; a version that included the tutorial | a backtrack near a gap (the commenter's account) |
| SF-3 | Dec 17, 3:23pm | a version that included the tutorial | the start of play, the instructions at the top of the page (the commenter's account) |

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
and the commenter could not tell whether they had dropped to another floor. Not reproduced for this log; the exact build commit is not recorded.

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

Exact build commits for SF-1 to SF-3 and the SF-1 posting time are not supplied; no commit is inferred from whether the
tutorial was available. The "showcase" is Saad's posting of the game, played 2026-12-16 to 2026-12-17; no event date or
format exists.

## 8. Automated QA and evaluation (kept apart; not human playtests)

These verify code and behaviour; they are not participant evidence and are not counted in sections 4 or 5. The log
reports them only where a chain needs a verification link.

- Gate reports by task: [`REVIEW_LOG.md`](../orchestration/REVIEW_LOG.md) and `docs/final/orchestration/reports/`.
- Post-Gold: TUT-1 and TUT-1-c1, BL3 and BL3-EVAL-1, SPK-DEATH, AI3 and WEB-PARITY rows (2026-12-15 to 2026-12-17). None of these is a human playtest; Saad's human verification is in section 5.1.
- CI for Gold and successors: run 49094967543 (Gold `eb997e6`, 4745 passed, 72 skipped, 49 xfailed); 49211981243
  (`c19f500`, 4746 passed); WEB-PARITY 4933 passed (REVIEW_LOG).
- The pre-Gold sessions S1 to S5 are Saad's own play; the QA and Evaluation reports that followed them are listed in
  [`PT-ISSUE-DRAFTS.md`](../orchestration/g5/PT-ISSUE-DRAFTS.md).
- Internal QA verification is a different kind of evidence from external playtest verification (LOG 11.7 makes the
  same point).

## 9. Corrections and discrepancies in historical records (shown, not rewritten)

[`LOG.md`](LOG.md) v1.4 and every earlier record are unchanged. Where this log differs from them, the difference is
listed here.

| # | Record | Issue | Treatment here |
| --- | --- | --- | --- |
| 1 | LOG 11.1 and 11.3 versus the TLTB host logs | P02 "eventually defeating the rival" has no matching logged win | Resolved by Saad's clarification (4.2): the win occurred on another device; it is his firsthand observation, not verified by telemetry. |
| 2 | P02 consent "Option A" versus [`CONSENT.md`](CONSENT.md) options (a) and (b) | wording ambiguous | The actual scope of verbal consent is recorded (4.2); the option label is not reconstructed. |
| 3 | LOG 11.7 ("Changes made because of P02: none") versus LOG 7 (Controls panel) | the log states both | The Controls panel was a direct response to P02's feedback (Saad); LOG 11.7 is not edited. |
| 4 | LOG 11.2 attributes TLTB-001 to P02; the launch record ([`P02-LAUNCH-RECORD.md`](P02-LAUNCH-RECORD.md)) attributes none | attribution unclear | Saad confirms TLTB-001 only; TLTB-002 is not attributed to P02. |
| 5 | LOG 6 "P01 (confirm)" | Saad's own marker | Saad confirmed P01 was room XGJT; LOG is not edited. |
| 6 | Date of the RC3 playtest and findings PT-4 to PT-7 | the findings file and Saad's confirmation say 2026-12-09; the GitHub issues for them were created 2026-12-06 and decisions #265 to #274 are dated 2026-12-07 and 12-08 | Saad confirms 2026-12-09 as his playtest date. The earlier issue and decision dates remain as recorded; this log does not claim the difference is independently resolved. |
| 7 | P04's opponent identity | LOG 13 carries a correction note: `baseline-4-spk1`, not `versus-baseline`, not Gold's default playable baseline | Kept; the AAR-consistent spike caveat is in 4.4. |
| 8 | [`PLAYTEST-P04-COMPARATIVE.md`](../orchestration/PLAYTEST-P04-COMPARATIVE.md) "Release" line reads "candidate release; confirm session build" | stale header | The correction note and LOG 13.1 supply the build. |
| 9 | `G4_EVALUATION_SUMMARY.md` sentence "Both P04 opponents avoid spikes" | qualified by the later SPK-DEATH finding | Not edited; qualified in 4.4. |
| 10 | `baseline-4-spk1` after SPK-DEATH-c1 means only the TR-3 and evaluation opponent; the playable scripted baseline is now **Default** | name drift | P04 keeps its historical name; do not equate it with Default. |
| 11 | LOG section 3 lists XGJT as the only 2026-11-27 session | the local telemetry holds seven rooms from that date | Appendix A. |
| 12a | LOG 13 header: P04 "not counted as an additional distinct external player (previous participation unconfirmed)" | Saad (2026-12-17) states P04 was a new participant | Shown as a distinction; LOG.md is not edited. This log uses Saad's statement (4.4). |
| 12b | [`COLD_START_NOTES.md`](COLD_START_NOTES.md) Build row: "earlier than `gold-end-screen` (exact build not recorded)" | Saad (2026-12-17) states the build was `gold-controls-panel`, `c19f500` | Compatible with the note (`c19f500` precedes `gold-end-screen`); the note is not edited. This log uses Saad's statement (4.5). |
| 12 | GitHub issues PT-1 to PT-9 all open although gates closed long ago | stale issue state | Not a playtest record; closure drafts: [`PT-ISSUE-DRAFTS.md`](../orchestration/g5/PT-ISSUE-DRAFTS.md). |

## 10. Future recommendations

| Recommendation | Source |
| --- | --- |
| Investigate counterstrategies to the PPO rival's disarm and attack sequences (open question) | LOG 9 (P01) |
| Monitor excessive avoidance and match pacing alongside the TR-3 evaluation | LOG 11.6 and 11.7 (P02) |
| Investigate the reduced perceived advantage of disguising | LOG 11.5 (P02), 13 (P04) |
| Monitor dive-kick timing | LOG 11.5 (P02) |
| Retain and monitor difficulty variation across players | LOG 12.4 (P03) |
| Further testing with more than one participant and a fixed order; record seeds and telemetry | LOG 13.5 (P04) |
| P05, deferred (Saad): more guidance for defeating guards and obtaining disguises; more approachable starting opponents; investigate whether players explore advanced mechanics after the tutorial; further onboarding and opponent-selection playtests with multiple participants and consistent telemetry | 4.6 |
| Showcase SF-1 to SF-3: future work, not addressed before G5 | section 7 |
| Classmate recommendations: addressed to the classmates, not to Shadow Masque | section 6 |
| TR-4 styles are additional opponents; TR-3 remains the default; TR-4 was not evaluated on the held-out test set; no claim that they outperform TR-3 or that Aggressive is the hardest | decision #359; V4 |

## 11. Limitations

- Consent after P01 was verbal and is recorded here from Saad's statements; there is no written consent record.
- The P02 telemetry is incomplete; the P02 win is Saad's firsthand observation, not independently verified. P05's
  GitHub Pages sessions left no logs, and its server matches have traces but no per-seat telemetry.
- P03 and P04 had no telemetry or recording. P04 is one participant with a fixed order; seeds and launch settings are not
  recorded; its baseline caveat (4.4) means the comparison is qualitative only.
- Participants differ across sessions, so improvements cannot be attributed to a single change (P02 and P03; P05).
  P05's results establish no difficulty ranking.
- The three session-question sets in 2.2 were supplied after the sessions.
- Not recorded: P03 session start time; the classmates' reply timestamps and exact configurations; SF-1 to SF-3 build
  commits and posting times other than those shown; dates, commits and results of V6 to V9.
- Five unexplained 2026-11-27 telemetry rooms are informal, unattributed playtests (appendix A) and are outside every
  finding.

## Appendix A: Unclassified telemetry (excluded from all findings)

The repository publishes two rooms from 2026-11-27: XGJT (1 duel, P01) and XUKM (6 duels, human against human)
([`telemetry/2026-11-27/README.md`](telemetry/2026-11-27/README.md)). Saad's local, git-ignored `traces/playtest/`
directory holds seven rooms from that date: CKUM, EDGX, KTYV, SRRV, XGJT, XRBW, XUKM. Saad confirms the five unidentified
rooms (CKUM, EDGX, KTYV, SRRV, XRBW) were informal human playtests. They are not attributed to participants, give no
participant count, and are used in no finding or tally, because provenance and consent records are not available.

## Appendix B: Sources

[`LOG.md`](LOG.md) v1.4; [`PROTOCOL.md`](PROTOCOL.md); [`CONSENT.md`](CONSENT.md); [`COLD_START_NOTES.md`](COLD_START_NOTES.md);
[`P02-LAUNCH-RECORD.md`](P02-LAUNCH-RECORD.md); the P02, P03, P04, RC4 and RC5 records and
[`PLAYTEST-FINDINGS-2026-12-05.md`](../orchestration/PLAYTEST-FINDINGS-2026-12-05.md) in `docs/final/orchestration/`;
[`REVIEW_LOG.md`](../orchestration/REVIEW_LOG.md); [`DECISIONS-2026-11-28.md`](../orchestration/DECISIONS-2026-11-28.md) and
[`DECISIONS-2026-12-17.md`](../orchestration/DECISIONS-2026-12-17.md); Saad's clarifications
[`SAAD-2026-12-17-G5-FINAL.md`](../orchestration/inputs/SAAD-2026-12-17-G5-FINAL.md); task briefs `tasks/SPK-DEATH.md`,
`SPK-DEATH-c1.md`, `TUT-1-c1.md`, `BL3.md`, `AI3.md`, `WEB-PARITY.md`; the telemetry reports
[`G5-P02-telemetry.md`](../orchestration/reports/G5-P02-telemetry.md) and
[`G5-FPT-telemetry.md`](../orchestration/reports/G5-FPT-telemetry.md); the final [AAR](../AAR.md). The ChatGPT share link
Saad supplied for his Braintrust replies was not accessible and is not cited as evidence.
