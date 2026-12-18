# G5 Workstream C: Final Playtest Log evidence map (read-only, 2026-12-17)

Sources read: dev `origin/main` 851241a (git show, no checkout edits); course repo copy at `scratchpad/g5/course-ro` (main 291978a); GitHub issues/PRs via `gh` (read); Saad's local git-ignored trace directories (counted only, not opened beyond host-summary JSON). Nothing was committed, pushed, commented, trained or played.

Notation: `LOG` = `docs/final/playtest/LOG.md` at origin/main (byte-identical to `game/docs/final/playtest/LOG.md` in the course repo, `diff` clean). Line numbers are for `git show origin/main:<path>`. "not found" means I searched `origin/main`, all `origin/*` branches (docs only), the course repo copy, and the open/closed issue list.

## 0. Headline findings (read first)

1. **Sections (b) three classmates' Gold builds and (c) showcase feedback: no record exists anywhere.** Only the requirement text exists (`docs/final/orchestration/inputs/FINAL_REQUIREMENTS.md:64,84`). Grep for classmate / showcase / peer across all `origin/*` docs, the decisions index, REVIEW_LOG, STATUS, issues and the course repo found nothing about Saad playing a classmate's build or receiving showcase feedback. Every field below for (b) and (c) is Saad-only information.
2. **P04 (flag).** Every record I found states correctly that the scripted opponent was `baseline-4-spk1`, not `versus-baseline`, and not Gold's default baseline (LOG:355-366; `PLAYTEST-P04-COMPARATIVE.md:3`; `G4_EVALUATION_SUMMARY.md:57`; `TRACKER.md:26`; `G4_RELEASE_TRIAGE.md:31`; `G4_DISCUSSION_POST.md:67`). **But the brief's phrase "P04 was played against the spike-aware baseline, not the trained rival" is incomplete versus the records.** Records say P04 played the spike-aware baseline FIRST (2 matches, 2 wins) and then TR-3, the trained rival (3 matches, 1 win) (LOG:371,375-379; P04 record section 2). The G5 log must not say "not the trained rival" without that qualification. No record says P04 was played against `versus-baseline`; no record contradicts the spike-aware identity. One record header is stale: the P04 record's own "Release" line still reads "gold-controls-panel (candidate release; confirm session build)" (`PLAYTEST-P04-COMPARATIVE.md:8`), answered by the correction note at line 3 and LOG:364.
3. **P04 caveat created after the fact (my inference, labelled).** On 2026-12-15 Saad reported the playable spike-aware baseline "dies almost immediately by being pushed into spikes when fighting the guard" (`tasks/SPK-DEATH.md:7-8`). The bug-fix report reproduces a death at frame 86 vs an idle seat on seeds 0 to 11 (`reports/SPK-DEATH-bugfix.md`, Reproduction). P04's build was Gold plus the unfixed baseline selection (later commit 94083ec, 2026-12-14 02:31 -0500, verified with `git log`). So P04's "baseline is easy / 2 of 2 wins" may partly reflect that defect. No record makes this link; P04 had no telemetry (LOG:370), so it cannot be checked. Also `G4_EVALUATION_SUMMARY.md:59` says "Both P04 opponents avoid spikes"; the later SPK-DEATH finding qualifies that sentence. Confidence: medium that the linkage matters; high that the records do not mention it.
4. **P02 consent wording conflict (flag).** Saad's P02 record says he read "consent Option A" and the participant consented to "anonymized observations, gameplay recording and telemetry collection" (`PLAYTEST-P02-2026-12-11.md:27`; LOG:160). In `CONSENT.md:32-39`, option (a) is "the game itself does not save anything" and option (b) is the per-round file. Telemetry was collected (two TLTB duels exist). A or (a)/(b) labelling is ambiguous; `P02-LAUNCH-RECORD.md:48` says the option read is "not recorded". Saad must state which was read.
5. **P02 outcome vs logs (flag).** Saad's record: P02 played multiple rounds and "eventually defeated the rival once" (LOG:164, 11.3). Local logs: `sm-play-rc4-tr3/traces/playtest/` has 2 duels, room TLTB, both lost by seat A (`engine_reason won:B`; TLTB-001 813 frames, TLTB-002 257 frames with 1 disconnect, 1 rematch event) (host JSON read; `P02-LAUNCH-RECORD.md:24-26,44`). No logged duel shows a P02 win. LOG:172 attributes TLTB-001 to P02 "(Saad, 2026-12-13)" while the launch record (12-13, earlier) says the duels are not attributed (`P02-LAUNCH-RECORD.md:44`). The winning duel is not logged or not attributable.
6. **An unlisted informal session exists: "Cold G4 Playtest" (flag).** `docs/final/playtest/COLD_START_NOTES.md` (PR #101, 2026-12-14): a named first-name playtester, cold start, build "from before the end-of-duel popup (exact build not recorded)", findings (end screen to go back; separate tutorial). It is explicitly "not a P-numbered playtest record" (line 30), is not in LOG, and uses a real first name, not an anonymous code. This contradicts the anonymity promise in `CONSENT.md:21-24` unless Saad has the Cold G4 Playtest participant's consent to be named. It is the evidential origin of TUT-1 (the tutorial) and the end screen.
7. **LOG.md has not been updated for anything after P04 (version 1.4, 2026-12-14).** Nothing in LOG covers Cold G4 Playtest, TUT-1, BL3, SPK-DEATH, AI3, WEB-PARITY, the classmates or showcase. LOG header says changes are a new version (line 4).
8. **Eleven-room telemetry discrepancy (low severity).** The repo publishes rooms XGJT (1 duel) and XUKM (6 duels, human vs human) from 2026-11-27 (`telemetry/2026-11-27/README.md:5-8`; `summary.md:3` "13 seat log(s)" = 1 + 12, verified). Saad's local `traces/playtest/` holds 7 rooms from that date (CKUM, EDGX, KTYV, SRRV, XGJT, XRBW, XUKM; 37 files). The 5 unpublished rooms and who played XUKM are not explained in LOG (LOG section 3 lists only XGJT). Confidence: high on counts, none on attribution.
9. **GitHub issues PT-1..PT-9 are all still OPEN** (`gh issue list`: #52, 53, 54, 63, 64, 65, 66, 67 OPEN; no PT-8 issue found) even though PT-1..PT-3 and PT-DK/PT-4..PT-6 have closed gates in REVIEW_LOG (e.g. 423-435). Only comment on #52 is Saad's 12-06 playtest rejection. Issue state is stale relative to repo records (possible cleanup for G5; Saad's call).

## (a) Internal playtests (human, Saad or external participant, including pre-Gold)

Participant-identity rule used here: only codes already in the records.

### a1. P01, 2026-11-27, session room XGJT
| Field | Value | Citation |
|---|---|---|
| Id / date | P01, 2026-11-27 | LOG:66 |
| Hypothesis | Test question: can a first-time player complete the core loop vs the trained AI unaided. Session type A1 tests H3, "H3 not assessed in this session" | LOG:32, 66-68 |
| Consent | Option (b) read and agreed (decision #130); "Notes publishable: yes" | LOG:66; `_dec_index` #130, #132 |
| Anonymous id | P01; "(confirm)" appears in Saad's interpretation line | LOG:3, 104 |
| Build / config | `main` cca7002; `python -m server --playtest`, AI Model mode; PPO ppo-run-1 weights SHA 80e4a110...ba5c; seed 0; 3600 frames; online server (not Pages); 1 duel, 0 fallbacks | LOG:53 |
| Observations | Saad's entry (verbatim): human identified the AI and vice versa; AI strong in disarming and consecutive attacks; effective vs guards; human struggled to counter | LOG:87 |
| Log counts | XGJT duel 1: seat A lost, 38.75 s, 1 disconnect, no rematch; flip 2, block 1, draw 1, lunge 3, throw 1 | `telemetry/2026-11-27/summary.md:27-29,63-69` |
| Findings / interpretation | Saad: PPO rival effective in combat; disarm/attack may frustrate; investigate counterstrategies | LOG:104-106 |
| Resulting changes | None at the time; open question | LOG:114 (decision #147) |
| Verification | none | LOG |
| Future recommendation | Open question carried to Beta test plan | LOG:128 |
| Gaps | No observation sheet committed ("no sheet committed", LOG:87); recording: none | LOG:66, 87 |

### a2. P02, 2026-12-11, remote online, TR-3
| Field | Value | Citation |
|---|---|---|
| Hypothesis | Stated objective: "combat learnability, environmental hazards, and the gameplay experience against TR-3". No H1-H3 mapping recorded | `PLAYTEST-P02-2026-12-11.md:23`; LOG:144 |
| Consent | Verbal "Option A": anonymized observations, gameplay recording and telemetry (see headline 4, ambiguous) | P02 record:27; LOG:160 |
| Participant | P02, external, "friend of the developer", first-time player | LOG:152-154 |
| Build / config | commit e7a3145a (P02-TR3-BUILD), banner build d4d9b110, `SM_RIVAL=tr3`, TR-3 weights 7723bcee...f7ab..., seed 0, 3600 frames; local server port 8791 with `--playtest --neutral`, reached over a quick tunnel (tunnel link to P02 not attributed); not Pages | LOG:170; `P02-LAUNCH-RECORD.md:11-18,33-40,51` |
| Observations | died to spikes early; defeated a guard; lost first attempts; adapted with sword throws; eventually defeated TR-3 (record) | LOG:176-180 |
| Questionnaire | R1 6/10; R4 7/7; R5 yes; E5 dive kick hard to time (all verbal, session level) | LOG:194-206 |
| Log counts | 2 duels, room TLTB: 813 frames (loss, seat A) and 257 frames (loss, disconnect); no win logged; duration of session "about 30 minutes" is Saad's | `sm-play-rc4-tr3/traces/playtest/*host.json`; `P02-LAUNCH-RECORD.md:24-26` |
| Findings / triage | spikes (learnability), TR-3 difficulty, avoidance, guards/traps positive, disguise value reduced, dive-kick timing | LOG:228-235 |
| Decision | retain TR-3; no fix from P02; no release-blocking defect (decision #307) | LOG:241-253; `_dec_index` #307 |
| Changes resulting | Controls panel (PR #87, merge c19f500, build 1023d542, tag `gold-controls-panel`) from P02 onboarding + dive-kick feedback | LOG:115; contradiction: LOG:257 says "Changes made because of P02: none", LOG:115 lists the panel; both exist in the log |
| Verification | internal QA: tests and CI run 49211981243 (4746 passed); external: P03 (below) | LOG:121-122 |
| Future recommendations | monitor avoidance/pacing; investigate disguise advantage; monitor dive-kick | LOG:260 |
| Not recorded | which duel is P02's winning duel; start/end times; rounds played; observer notes on engagement/stall | `P02-LAUNCH-RECORD.md:44-51` |

### a3. P03, 2026-12-13, Controls-panel verification
| Field | Value | Citation |
|---|---|---|
| Hypothesis | change under evaluation: the Controls panel fixes the P02 onboarding/dive-kick finding | LOG:282 |
| Consent | **not found** (LOG section 12 and `PLAYTEST-P03-2026-12-13.md` contain no consent line; the only match for "record/consent/telemetry" is line 60 on "action-by-action results") | P03 record grep |
| Participant | P03, "new external player" (no relationship stated) | LOG:274 |
| Build / config | `1023d542`, tag `gold-controls-panel`, c19f5004f76c183b127e99c331769c67a5fbc2c2, TR-3 SHA 7723bcee... unchanged. Server vs Pages: **not recorded** | LOG:276-279 |
| Observations | used Controls panel; adapted faster; beat TR-3 first attempt; no dive-kick difficulty; no bugs observed | LOG:286-291 |
| Telemetry / counts | none found (no P03 trace in repo or local traces: local playtest dirs hold only 2026-11-27 and 2026-12-11 logs) | directory listings |
| Findings | all verification areas "Pass" at session level; detailed action-by-action results not recorded | LOG:301-311 |
| Decision | retain Controls panel and TR-3; no release-blocking defects | LOG:337-347 |
| Caveat | P02 and P03 are different players; improvement not attributable to the panel alone | LOG:323 |

### a4. P04, 2026-12-14 about 01:00 ET, comparative (spike-aware baseline, then TR-3)
| Field | Value | Citation |
|---|---|---|
| Hypothesis | whether the trained PPO rival offers a distinctive experience vs the scripted baseline (Creativity and Innovation criterion) | P04 record "1. Objective" |
| Consent | "Anonymized observations only"; read-aloud script version / who read it: not recorded | LOG:369 |
| Participant | anonymous "P04"; previous participation unconfirmed; not counted as a distinct external player | LOG:368, 78 |
| Build / config | `gold-controls-panel` c19f500 + one local unreleased change selecting `baseline-4-spk1` as the playable scripted baseline (committed later as 94083ec, 2026-12-14 02:31 -0500); TR-3 as released; launch config, seeds, server vs Pages: **not recorded** | LOG:355, 364-366; `git log 94083ec` |
| Opponents / order | spike-aware baseline `baseline-4-spk1` first, then TR-3 (see headline 2) | LOG:366, 371 |
| Counts (participant-reported, no telemetry) | baseline 2 matches, 2 wins; TR-3 3 matches, 1 win; total 5 matches, 3 wins; duration 20 min | LOG:370-379 |
| Observations / responses | verbatim Q1-Q6 | LOG:383-390 |
| Findings | baseline easily exploited with throws and traps; TR-3 had to be chased and was less predictable; preferred TR-3; disguises mainly recover weapons | LOG:394; P04 record sections 4-5 |
| Decision | retain TR-3; disguise limitation accepted for G4; no change made | LOG:394; P04 record section 7 |
| Verification | none (no corrective change) | LOG:394 |
| Limitations | one participant; order fixed; no telemetry; seeds not recorded | LOG:398 |
| Later fact | the playable spike-aware baseline was found defective (see headline 3) | `tasks/SPK-DEATH.md:7-12`; `reports/SPK-DEATH-bugfix.md` |

### a5. Saad's own personal playtests (pre-Gold; human, not anonymous participants, no consent needed per records but not stated)
These are Saad's playtests, quoted as his words in the repo; they are not P-coded.
| Date | Build | Record | What is recorded |
|---|---|---|---|
| 2026-11-25 | T22-fix2 online | REVIEW_LOG:216 (decision #94) | online playtest, kneel issues; details not read here |
| 2026-11-30 / 2026-12-01 | scrolling build on local web port 8000 | `_dec_index` #173, #178 | feedback about side visibility and camera; Saad satisfied with smooth camera (#178) |
| 2026-12-05 | experiment/scroll c604be6 vs TR-2 | `PLAYTEST-FINDINGS-2026-12-05.md:5-11` | PT-1 side-scroll visibility, PT-2 jump over opponent, PT-3 opponent health HUD (issues #52, #53, #54) |
| 2026-12-06 | candidate b3f84ac | `PLAYTEST-FINDINGS...:25-32` | rejected PT-1 visual design; screenshot referenced but not attached (line 30) |
| 2026-12-08 (RC4) | engine 25f7f06, TR-2 254690a8, spk4 baseline, servers 8471-8473 | `PLAYTEST-RC4-2026-12-08.md:7-43` | three issues (throw animation, heart timing, dive kick) |
| 2026-12-09 (RC3 build cb15ff2) | cb15ff2 | `PLAYTEST-FINDINGS...:34-43` | PT-1R accepted ("acceptable for now", #247); new findings PT-4 sword throw, PT-5 gate flip, PT-6 spikes, PT-7 knockdown balance (issues #63-#66) |
| 2026-12-09/10 (RC5) | d312a56 | `PLAYTEST-RC5-2026-12-09.md:28-33` | "satisfied", human playtest gate passed (#295); no issues reported; old dive-kick strip |
Local logs: Saad's RC4 telemetry `sm-play-rc4/traces/rc4/`: 2 seat logs in `ai/` (room DKWG, 1 duel) and 20 in `none/` (human vs human); RC5 `traces/rc5/none`: 6 seat logs (file counts only, local and git-ignored, not in any repo).
Other related items: PT-9 (gameplay instructions panel, issue #67) is an open feature request; origin not read.
**Automated QA/evaluation for these (do not mix with human playtest):** PT-1..PT-7, PT-DK, RC4 QA/eval reports under `docs/final/orchestration/reports/` (e.g. REVIEW_LOG:423-435, 436-441); LOG:259 itself separates them.

### a6. Cold G4 Playtest cold-start session, 2026-12-14 (informal)
See headline 6. Date 2026-12-14 (`COLD_START_NOTES.md:12`); consent: **not found**; participant: "Cold G4 Playtest" (named); build: not recorded, "before `gold-end-screen`"; telemetry/questionnaire: none (line 13). Observations: Saad's account verbatim (line 17). Findings: end-screen return to menu (done, `gold-end-screen`, PR #99, 2841d2a, build 37566ffd); separate tutorial (done later as TUT-1, PRs #103). Verification: the end screen was part of Gold candidate gates (RELEASE_ALIGNMENT); the tutorial verified in a Saad browser look (d4 below). Hypothesis: none stated.

## (b) Three assigned classmates' Gold builds that Saad played

**Not found.** Searches: dev origin/main docs, all remote branches (docs), decisions index (350 rows), REVIEW_LOG, STATUS, GitHub issues, course repo copy, PR titles. The only mentions are requirement text (`FINAL_REQUIREMENTS.md:64`: "Between G4 and G5: play three assigned classmates' builds and collect showcase feedback"; line 84: "Three assigned peer playtests and showcase feedback; G5 peer review of draft AAR/showcase evidence"). The unchecked boxes there are not evidence. The midterm peer-playtest mentions (`docs/MIDTERM_GUIDELINES.md:106-116`, `docs/REQUIREMENTS_CHECKLIST.md:61` "todo") concern the midterm only.
Per classmate the log needs: classmate game name and build/tag, assignment source and date, session date, consent/anonymity treatment for the classmate (note: peer feedback was to be kept anonymous per midterm rule, `MIDTERM_GUIDELINES.md:116`), hypotheses or focus, what Saad observed, findings, what he took from it, any change it caused. None exists.

## (c) Showcase feedback on Shadow Masque

**Not found.** Searched same sources. The presentation dates are in FINAL_REQUIREMENTS (`:88`, "live presentation Dec 18, 21 or 22") and PROJECT_PLAN (`:26`, Dec 14 showcase row); no feedback, no attendee comments, no Braintrust replies about Shadow Masque on or after Dec 14 were found. `G4_RECORDING_SCRIPT.md` and `G4_DISCUSSION_POST.md` are Saad's own G4 outputs, not showcase feedback. Whether the showcase has occurred relative to Dec 17: not found; the plan row and requirements disagree on dates (Dec 14 vs Dec 18/21/22) and Saad must confirm.

## (d) Post-Gold playtesting and verification

Gold tags: `gold` eb997e6 (2026-12-13 per REVIEW_LOG), `gold-controls-panel` c19f500, `gold-end-screen` 2841d2a (`git log -1`: 2026-12-14). Post-Gold dev PRs merged: #103 TUT-1 (2026-12-15 21:22Z), #104 BL3 baselines (12-16 00:12Z), #105 SPK-DEATH (12-16 00:28Z), #106 AI3 (12-16 22:59Z), #107 WEB-PARITY (12-17 02:23Z) (`gh pr list`). Course PRs #23-#26 mirror them (course git log). The brief names #104 as TUT-1 and #105 as SPK-DEATH/Default rename; the dev PR titles show #104 = BL3 and #105 = SPK-DEATH, TUT-1 = #103 (a #102 brief PR was superseded, unmerged).

### d1. Human play-throughs recorded (human evidence)
| Date | Item | What Saad said (verbatim in record) | Build | Citation |
|---|---|---|---|---|
| 2026-12-15 | Tutorial, browser | "Tutorial looks good!" | origin/task/TUT-1 @ 37b94fa | REVIEW_LOG:481; STATUS.md:4 |
| 2026-12-15 | Playable baseline defect report (before fix) | "dies almost immediately by being pushed into spikes when fighting the guard"; after he played the spike-aware build: "Yes the spike aware is still dying immediately" | online server `--lan --port 8766`, mode Baseline, seed 0 | `tasks/SPK-DEATH.md:7-12`; his trace `evidence/SPK-DEATH/duel-VEPF-001-seed0.json` (rival `baseline`, outcome won:A at 87 frames, 0 fallbacks, replay verified in bug-fix report) |
| 2026-12-15 | Name of fixed baseline | "It can just be the called Default"; "Keep \"Baseline\"" for lobby label; test edits "Yes, edit them" | n/a | `tasks/SPK-DEATH-c1.md:6-22` (design decision, not a playtest) |
| 2026-12-16 | AI3 picker, all three AIs, local server port 8768 on 2c31b21 | "I played all three and its good, aggressive isn't necessarily the hardest, but different which is what I was going for. A different play style that makes user try to adapt to throwing swords" | 2c31b21 | REVIEW_LOG:483 |
| 2026-12-16 | WEB-PARITY page request | Saad's complaint that the GitHub Pages site looked different and could not pick baselines or AI models, then chose option 1 | pre-fix Pages | `tasks/WEB-PARITY.md:7-9` (a request, not a play-through) |

### d2. Items asked for in the brief and what the record shows
- **Default baseline play-through (post-fix) by Saad:** **not found.** The record shows his pre-fix defect report; no entry where he plays the fixed Default and approves it. BL3 Gate 3 says "No browser run" (REVIEW_LOG:482).
- **BL3 Hunter / Skirmisher / Disarmer picker by Saad:** not found.
- **WEB-PARITY page by Saad:** not found. REVIEW_LOG:485 records only QA f5288ec (headless Chromium + Pyodide, real browser, all links run) and Eval 393da2d; no Saad play-through entry. Merge of #107 on 2026-12-17 02:23Z is the only human act.
- **AI3 on Pages:** AI3 is "online server only" (REVIEW_LOG:484); WEB-PARITY later added the picker to the Pages build (REVIEW_LOG:485).

### d3. Automated QA / evaluation for post-Gold work (NOT human playtests)
| Task | Gate results (REVIEW_LOG row) | Tests |
|---|---|---|
| TUT-1, TUT-1-c1 | 479-480: QA c735322, 0d59365; Eval ad6f628, d05440b; "Not opened in a browser" (479), "Not clicked in a browser" (480) | 4783, later 4790 passed, 72 skipped, 49 xfailed |
| BL3 + BL3-EVAL-1 | 482: QA a3753e3, e9b02d3; Eval e5ef082, c65a3a7 | 4839 passed |
| SPK-DEATH, SPK-DEATH-c1 | `reports/SPK-DEATH-bugfix.md` 4818 passed/72/49 (clean tree); c1 report `SPK-DEATH-c1-tech-lead.md` (not read in detail); Gate 3 row: BL3 row covers the pair (`Record BL3 Gate 3 close` 2169064) | |
| AI3 | 484: QA cf6e4d5; Eval 3bbb102; 46-14, 70-12, 50-26 of 96 pairwise; all beat Default about 90-6 | 4889 passed |
| WEB-PARITY | 485: QA f5288ec; Eval 393da2d; 21/21 parity games identical; 0 over-budget at 1x and 4x CPU throttle | 4933 passed, 72 skipped, 49 xfailed |
"Saad states QA verified post-Gold changes" matches these rows. His statement "approved all post-Gold changes": decision text found for BL3/SPK/WEB-PARITY test edits and naming (`tasks/SPK-DEATH-c1.md`, `tasks/WEB-PARITY.md:42-55`), TUT-1 Skip/Back (REVIEW_LOG:480), AI3 request (`tasks/AI3.md`). No row for the AI3 or BL3 "approval to merge"; merges are visible in `gh pr list`. Decision rows after #345 (2026-12-14): none in `_dec_index.txt` (last row is 345).

### d4. Resulting changes, verification and recommendations (post-Gold)
| Source | Change | Verification | Future recommendation recorded |
|---|---|---|---|
| Cold G4 Playtest cold start (a6) | `gold-end-screen`; TUT-1 tutorial | end screen: PR #99, CI 4746 passed (REQUIREMENTS_CHECKLIST note); tutorial: Saad "looks good" + QA/Eval | none beyond COLD_START_NOTES |
| Saad play 12-15 | SPK-DEATH guard-wary baseline named Default | regression tests (10 new), QA/Eval; no post-fix Saad play record | SPK-DEATH report "Not done": not checked against live human play (report "Not done / limits") |
| Saad request 12-15 | BL3 three baselines | QA/Eval above | Eval: Skirmisher parity vs spk4; QA-1 standoff documented limitation (REVIEW_LOG:482) |
| Saad request 12-16 | AI3 three AIs | QA/Eval above + Saad play | strength order not required (REVIEW_LOG:483) |
| Saad request 12-16 | WEB-PARITY | QA/Eval above | notes in REVIEW_LOG:485 (stutter on slow devices, no on-page fallback sign, unknown `?choice=` starts plain AI) |

## Cross-check of the "status quo" docs
- `docs/final/GDD.md:9-11` and `docs/final/TRACKER.md:26` repeat the P04 correction accurately.
- `docs/final/playtest/LOG.md:355` says P04 baseline "is not Gold's default playable baseline ... the hosted Gold archive does not include `spike_aware.py`". Consistent with the SPK-DEATH-era state where the playable baseline later became `default`.
- After SPK-DEATH-c1, `baseline-4-spk1` means only the TR-3/evaluation opponent (`tasks/SPK-DEATH-c1.md:12`). The P04 opponent name stays correct in the record; a G5 reader needs a one-line note that the playable baseline since renamed Default is not what P04 played.
- Course repo contains COLD_START_NOTES and LOG identical to dev. It has no `tracker/` directory in the clone (not my scope; noted).

## Exact list of what Saad must still provide

### (a) Internal playtests
1. P02: which consent option he read (CONSENT.md (a) or (b); his record says "Option A" but telemetry and "gameplay recording" were collected); whether a recording exists; which logged duel (TLTB-001, TLTB-002, or neither) was P02's, and where the winning round is; session start/end if wanted.
2. P03: consent option read, whether telemetry/recording existed, whether the session used the local server (tunnel), Cloudflare, or Pages; start time; relationship to the developer (record says only "new external player").
3. P04: who read consent and which text; whether the participant played any other session; what hardware/launch (server vs Pages); confirm he accepts the added caveat that the playable baseline was later found to die to a guard push (headline 3), and whether to amend the P04 / evaluation-summary sentence "Both P04 opponents avoid spikes".
4. Cold G4 Playtest: whether Cold G4 Playtest consented to being named; whether to replace the name with an anonymous code ("P05" or similar); exact build used; whether to add this to LOG.md and how it should be counted (not a distinct-player count).
5. P01: confirm the "P01 (confirm)" note (LOG:104); explain the five unpublished 2026-11-27 rooms (CKUM, EDGX, KTYV, SRRV, XRBW) and who played XUKM (human-vs-human, 6 duels) if they count as a session.
6. Hypotheses: confirm which of H1-H3, M1-M3 each of P02-P04 addressed (records state objectives, not H-codes).
7. Authorise the LOG.md version bump (1.5) and its wording, since LOG is frozen by version (LOG:4) and only Saad writes interpretation (section 6).
8. Confirm whether GitHub issues PT-1..PT-9 should be closed or left open for G5 (all open; #67 PT-9 status; no PT-8 issue exists).

### (b) Three classmates' Gold builds
For each of the three: classmate/team and game name; build, tag or URL and its commit; date and length of session; build/config used (browser or local, any agent); focus or questions; what he observed (before interpretation); findings; what he learned; any change to Shadow Masque it caused; how feedback to the classmate was delivered and whether it is permitted to be quoted (anonymity); assignment evidence (CourseWorks message or list).

### (c) Showcase feedback
Date and format of the showcase; who gave feedback (anonymised); verbatim comments or a summary he approves; sources (CourseWorks, Zoom chat, Braintrust replies); what he decided to change or not; whether it caused any change; permission to publish.

### (d) Post-Gold playtesting and verification
1. Whether he played the fixed Default baseline, the Hunter/Skirmisher/Disarmer picker, and the WEB-PARITY Pages page himself, with dates and verbatim comments (none recorded; REVIEW_LOG:482 says no browser run for BL3).
2. Whether the AI3 play-through on 12-16 also covered the Pages build (the record covers a local server on port 8768 at 2c31b21 only).
3. Written approval wording or a decision row for each post-Gold change (TUT-1 #103, BL3 #104, SPK-DEATH #105, AI3 #106, WEB-PARITY #107) if the AAR is to cite more than the task-file quotes (the decisions index ends at #345, 2026-12-14; Saad has asked that no formal approval record be fabricated, so only his own statement should be used).
4. Which release tag and approval will represent the post-Gold build for the Gate decisions issue (course issue #1): outside this workstream's evidence.
5. Whether to describe `gold-end-screen` (2841d2a) or `gold` (eb997e6) as "the approved Gold" for the playtest builds list (LOG:276 and RELEASE_ALIGNMENT use `gold-controls-panel` and `gold-end-screen` for different facts).
