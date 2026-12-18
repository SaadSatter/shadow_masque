# Shadow Masque: G5 readiness report (2026-12-17)

Orchestrator synthesis of three read-only audits, all written in the scratchpad and not yet committed:
`A-release-audit.md` (requirements auditor), `B-aar-evidence.md` (requirements auditor),
`C-playtest-evidence.md` (telemetry analyst). Nothing in either repository was changed.

Orchestrator corrections to the audits:
- A says the TR-4 training scripts are uncommitted. That is wrong: `tools/train_tr4.py`,
  `train_pressure.py`, `train_tactics.py`, `train_throw.py`, `evading_rival.py` and `tests/test_tr4_*.py`
  are on dev `main` (commit 7584788, via PR #106). The PR #106 body text predates that commit.
- A says the Dec 18 deadline appears only in Saad's brief. It is also decision #215 ("Fri Dec 18,
  7:00 p.m."). `PROJECT_PLAN.md:26` and `REQUIREMENTS_CHECKLIST.md:45` (Mon 14 Dec) are stale.

## 1. Executive summary

**Readiness: the game is ready; the submission package is not.** The playable build, CI and fallback
evidence are complete. Four required deliverables do not exist yet: the AAR, the classmate and showcase
parts of the Final Playtest Log, the `tracker/` export, and a release for the delivered build in the
official repo. The Gate decisions issue (course #1) has no comments at all.

- **Gold:** tag `gold` points to dev `eb997e6` (tag object `579cd8f`, 13 Dec) and to official `f5c2cc0`.
  The tag ids match REVIEW_LOG, so there is no sign the tag moved. There is no instructor approval on
  record, and the tag message says the decision is pending.
- **Later tags:** `gold-controls-panel` (PR #87) and `gold-end-screen` (PR #99, marked "Latest") are
  features approved by Saad. Neither is a corrective release. Neither has a QA or Eval report or a
  REVIEW_LOG row.
- **Delivered build:** dev `main` `851241a` is the build GitHub Pages serves (run 49958823059). It is
  byte-identical to official `main` `291978a` `game/` (2098 files, no drift). No tag or release covers it.
- **Default rival:** TR-3 (`sm_playtest.py DEFAULT="tr3"`, `build.py --rival` tr3). The AI picker offers
  Aggressive (TR-4 Pressure), Average (TR-4 Tactics) and Easy (TR-3). The baseline picker offers
  Default (guard-wary spike), Hunter, Skirmisher and Disarmer.
- **CI:** dev `main` run 49958823017 passed (4942 passed, 72 skipped, 49 xfailed, on Python 3.11 and
  3.12). Official run 49961055622 passed its fast subset (579 passed).

## 2. Requirements coverage matrix

| G5 requirement | Status | Evidence | Remaining action | Owner |
| --- | --- | --- | --- | --- |
| Playable end to end, with deployed agents | met | Pages 851241a, run 49958823059; all modes checked by WEB-PARITY QA | none | — |
| Archived release, runnable from replay instructions | partial | `gold-end-screen` release assets; README 32-47; nothing archived after it; the official repo has tags only | final tag, archive and replay notes for the delivered build | tech-lead (archive and docs), Saad (tag and publish) |
| `gold` tag preserved | met | 579cd8f→eb997e6; official f5c2cc0 | do not touch | — |
| Corrective release under its own tag, with approval in issue #1 | missing | SPK-DEATH is the only bug fix (PR #105) and is untagged; issue #1 is empty | Saad decides on a tag; Saad posts the approval | Saad |
| CI evidence | met | runs above | link them in the release notes | tech-lead |
| Deterministic fallback when the model is unavailable | met | README 58-77; `evidence/G4-RC/forced_failure/`; `test_ai3_difficulty.py:188`; WEB-PARITY Eval (60 ms answer → labelled WAIT) | cite it in the release notes | — |
| AAR, six GDF 5.7 parts | missing | evidence map ready in B | Saad answers the questions; tech-lead drafts; QA checks facts | Saad, then tech-lead, then qa |
| Accounts for the whole agent team and Saad's decisions | partial (evidence) | B sections 4 and 6 | as above | as above |
| Final Playtest Log | partial | `docs/final/playtest/LOG.md` P01-P04 (stops on 14 Dec); `COLD_START_NOTES.md` | Saad provides the classmate builds and showcase feedback; tech-lead consolidates | Saad, then tech-lead, then qa |
| Tracker exported to `tracker/` | missing | no folder; `TRACKER.md` ends on 14 Dec | export REVIEW_LOG, TRACKER, PRs and issues | tech-lead |
| Submission link to the official release, with AAR and log | missing | official repo has no Release objects | after the package is built | Saad |
| Course extras (GDF and checklist): archive checklist in issue #1, retrospective appendix (`git shortlog`, `gh pr list`, tracker), peer-review/draft schedule, 23 Dec walkthrough | unknown | `game-dev-f26/docs/gdf.md` v2.1; the syllabus is not accessible (Courseworks) | Saad confirms which ones apply | Saad |

## 3. Post-Gold change inventory

| Change | Class | Implementation | QA / Eval | Saad's approval recorded | Release implication |
| --- | --- | --- | --- | --- | --- |
| `gold-controls-panel` (PR #87) | feature | PR #87 | none found | tag message and PR text | label it a feature build, not a corrective release |
| `gold-end-screen` (PR #99) | feature | PR #99 | none found | tag message and PR text | same |
| TUT-1 + c1, tutorial (#103, course #23) | feature | tech-lead report | QA and Eval ACCEPT; reports on `gate/*` only | "Tutorial looks good!" (REVIEW_LOG) | include; link the reports |
| BL3, three baselines (#104, course #24) | AI opponent addition | tech-lead, plus a bug-fix c1 | QA and Eval ACCEPT w/ notes; `gate/*` only | quotes in the brief and REVIEW_LOG | include |
| SPK-DEATH, Default fix (#105, course #24) | **corrective bug fix** | bug-fix report | QA only; Saad waived Eval and Gate 2; **no REVIEW_LOG row** | waiver and merge quotes, in this session only | the only candidate for a corrective tag |
| AI3 + TR-4, AI picker (#106, course #25) | AI opponent addition | ML Agent report; Saad's TR-4 training (Codex) | QA and Eval ACCEPT w/ notes; `gate/*` only | "I played all three and its good…" | include; note that TR-4 was evaluated only on the dev and separate-start fixtures (no H6/H7) |
| WEB-PARITY, browser page (#107, course #26) | feature | tech-lead report | QA ACCEPT, Eval ACCEPT w/ notes; on `main` | "it is running normal now" (not recorded yet) | include |

There are no numbered decisions after #345 (14 Dec). #344 says no further development or agent delegation
was authorised. Saad's brief states that he approved all post-Gold work. The record should say so in his
words. We will not create a backdated record.

## 4. AAR evidence map (detail in B, 356 lines)

- **Lifecycle:** midterm base → G1 → orchestration set-up → G2/G3 (official 1e24720) → pre-G4 → G4/Gold
  (13 Dec) → later tags → post-Gold (15-17 Dec).
- **Process:** gates, approval boundaries and the frozen evaluation set worked. Weaknesses: decisions
  stopped being numbered after #345; STATUS went stale; Alpha/Beta checks were never dated
  (`TRACKER.md:91`); the G4 and G5 dates moved.
- **Production:** combat, traps, disguise, scrolling, tutorial and opponent variety. Rule changes after
  training (PT-6/PT-7) took TR-2 from 0.685 to 0.410 and forced TR-3.
- **Team & Communication:** each agent classified as persistent, temporary or tool. Not found: a real
  telemetry-analyst run on player logs (only a dry run; the G5 run is its first real use) and any run of
  the Codex reviewer.
- **Tech & Tools:** historical results kept verbatim. H6 13/16 against a bar of 14, NOT SUPPORTED. H7
  sealed and never run. TR-2 met 6 of 6 criteria. TR-3 REJECT (C1 146 vs 148, C5 186 vs 71), shipped
  under Saad's exception. TR-4 has no held-out evaluation.
- **Playtesting & QA:** see section 5.
- **Candidate top lessons:**
  - A: freeze the evaluation contract first and keep failures visible.
  - B: independent verification works, but the chain itself needs checking.
  - C: lock the rules before training.
  - B also lists four alternates.
- **Saad's retained decisions:** the table in B section 6, with decision numbers and quotes.
- **Inconsistencies to resolve or disclose:**
  - duplicate decisions #340 and #341, and #115 missing;
  - the TR3-EVAL control time-up count (36 vs 38);
  - "Eval A as specified" ran legacy ppo-run-1;
  - many rows record the model as configured but not verified;
  - the course tool says "3 agents" while four are directed;
  - agent session record 30 is missing.

## 5. Final Playtest Log evidence map (detail in C)

| Session | Existing record | Gaps |
| --- | --- | --- |
| P01 | LOG.md | (see C for per-field detail) |
| P02 | LOG.md, telemetry room TLTB | consent: verbal, no written record (Saad, 12-17); the "Option A" wording still does not match the telemetry and recording collected; the recorded win does not match the logs (2 losses); Saad (12-17, G5-PLG): "some playtest were not on this device", read by the log (Saad to confirm) as the explanation for the partial telemetry and the missing logged win (the missing sessions' results are not claimed) |
| P03 | LOG.md | consent: verbal, no written record (Saad, 12-17, G5-SHOW); no telemetry, server or Pages not recorded |
| P04 | LOG.md:355-379; correction note | correctly says `baseline-4-spk1` (2 matches, 2 wins), **then TR-3 (3 matches, 1 win)**; ran on the build before SPK-DEATH, so its "easy" result may partly reflect that bug; `G4_EVALUATION_SUMMARY.md:59` "both avoid spikes" needs a caveat |
| Cold start, 14 Dec | `COLD_START_NOTES.md`; FINAL_PLAYTEST_LOG 4.5 | code "Cold G4 Playtest" (Saad, 12-17), no first name in the log; consent: verbal, no written record; build: Saad's "final G4 submission Gold build" = tag `gold` `eb997e6` per the repo record, to be confirmed by Saad (the note says earlier than `gold-end-screen`, which agrees); not in LOG.md; it led to the end screen and TUT-1 |
| 27 Nov rooms | 2 published (XGJT, XUKM) | 5 more local rooms are unexplained |
| 3 classmates' Gold builds | **recorded 2026-12-17** (FINAL_PLAYTEST_LOG section 6, G5-PEER) | content from Saad; commits and Gold tags verified in 6.1; build played for The Last Source is `e0bfc84`, replies on CourseWorks (not publicly linkable), may quote: yes (Saad); gaps: reply timestamps, durations, configurations (not recorded) |
| Showcase feedback | **recorded 2026-12-17** (FINAL_PLAYTEST_LOG section 7, G5-SHOW, G5-PLG) | three written CourseWorks comments SF-1 to SF-3, verbatim, by code; not a specific event: Saad posted the game, played 2026-12-16 to 2026-12-17; Saad: future work, not addressed before G5; gaps: SF-1 time, builds for SF-1 and SF-3, whether the three are all comments |
| Saad's post-Gold play-throughs | Tutorial, 15 Dec; AI3, 16 Dec; SPK defect report, 15 Dec | the baselines and Default ("the three baselines are good, and the default") and WEB-PARITY ("running normal now") were said in this session but are not recorded |

PT-1 to PT-7 and PT-9 issues are still open although their gates closed. There is no PT-8 issue.

## 6. Release and tracker closure plan

1. **Records (orchestrator, on a branch, then PR):**
   - commit this report, the brief and the three audits;
   - refresh STATUS;
   - add REVIEW_LOG rows for SPK-DEATH and Saad's play-throughs;
   - add a decision file with Saad's G5 answers in his words;
   - copy or link the `gate/*` QA and Eval reports.
2. **Docs (tech-lead, docs-only):**
   - a "Changes since Gold" section and changelog in the release notes;
   - fix the README:99, GAME_MODES, GDD and CONFIGURATION drift;
   - replay and run notes for the current build (Pages, server, local);
   - caveat the P04 spike sentence.
3. **Tracker (tech-lead):** `tracker/` export of REVIEW_LOG, TRACKER, PR and issue lists, and the
   `git shortlog` appendix. GitHub Projects needs the `read:project` token scope; Saad can grant it or
   we skip it.
4. **Playtest Log (tech-lead):** consolidate P01-P04, the cold start, the post-Gold sessions, the
   classmate builds and the showcase from Saad's inputs.
5. **AAR (tech-lead):** draft from B plus Saad's answers. Saad's reflections are his words only.
6. **Gate 1 (qa)** on 2 to 5: fact and link check, including the release archive built and run from
   the instructions.
7. **Release (Saad's go):** tag the delivered build on both repos (name to be decided, `gold` left
   untouched), create the GitHub Release with the archive in the dev and official repos, and port the
   docs to the course repo (Saad merges).
8. **Issue #1 (Saad posts himself):** the Gold and post-Gold approval statement and the archive checklist.
9. **Gate E (requirements-auditor, new session):** submission integrity review against every G5
   requirement.
10. **Gate 3 (orchestrator), then Saad submits the link.**

## 7. Agent assignments

| Workstream | Agent | Depends on | Verification |
| --- | --- | --- | --- |
| A records, STATUS, decisions | orchestrator | Saad's answers to the packet | Gate E |
| D docs, changelog, replay notes, tracker export | tech-lead | approval to change the repo | qa Gate 1 |
| D release archive build | tech-lead | the tag-name decision | qa Gate 1 runs it from the instructions |
| C Final Playtest Log | tech-lead (telemetry-analyst evidence in C) | Saad's classmate, showcase and consent inputs | qa Gate 1 |
| B AAR | tech-lead (requirements-auditor evidence in B) | Saad's reflections | qa Gate 1; Saad signs off |
| E integrity review | requirements-auditor (fresh) | everything above | → Gate 3 |

No Evaluation Specialist work is planned: no AI code changes and no new evaluation. No ML Agent or Bug Fix
work.

## 8. Prioritized execution plan (deadline Fri 18 Dec, 7:00 p.m.)

| When | Task | Parallel? |
| --- | --- | --- |
| Now | Saad answers the decision packet | — |
| 17 Dec, after approval | records (orchestrator) ‖ docs, changelog, tracker, archive (tech-lead) | yes |
| 17 Dec | Saad writes the classmate, showcase and AAR reflections | runs alongside the work above |
| 18 Dec, morning | Playtest Log and AAR drafts (tech-lead) → QA Gate 1 | after Saad's inputs |
| 18 Dec, midday | tag and release (Saad), course PR (Saad merges), issue #1 post (Saad) | — |
| 18 Dec, afternoon | Gate E (auditor) → Gate 3 → Saad submits, with a buffer before 7:00 p.m. | — |

The critical path is Saad's inputs for the AAR and the Playtest Log.

## 9. Student decision packet

See the orchestrator's message (questions D1 to D12).

## 10. G5-SHOW update (2026-12-17): Final Playtest Log criterion 5

Section 7 (showcase), verbal consent, the P02 to P05 questions and the P05 trap clarification are now in
`docs/final/playtest/FINAL_PLAYTEST_LOG.md` (draft v0.2, task G5-SHOW; updated to v0.3 by task G5-PLG). Docs only, no suite run.

| Rubric element | Status | Where |
| --- | --- | --- |
| Hypotheses | met for P01; P02 to P05 carry Saad's stated questions (not mapped to H or M) | log 2.1 |
| Consent | verbal, no written record for P02, P03, P05, Cold G4 Playtest; P04 anonymized observations only (reader and text not recorded); P01 option (b) | per-session rows |
| Anonymous observations | met | sections 4, 6, 7 |
| Build and configuration | partial: P03 server or page, P04 launch config, Cold G4 Playtest build is Saad's label with tag `gold` as the repo identification (to confirm), P05 Pages build, SF-1 and SF-3 builds not recorded | per-session rows, 7.4 |
| Changes linked to findings | met where changes exist; showcase items are future work with no change | section 7, 10 |
| Verification | partial (internal CI and QA for panel and end screen; none for P02 balance items) | chains |
| Future recommendations | met | section 10 |
| Three classmates | met (content, URLs and commits verified) | section 6 |
| Showcase feedback | **recorded 2026-12-17** (FINAL_PLAYTEST_LOG section 7, G5-SHOW, G5-PLG) | three written CourseWorks comments SF-1 to SF-3, verbatim, by code; not a specific event: Saad posted the game, played 2026-12-16 to 2026-12-17; Saad: future work, not addressed before G5; gaps: SF-1 time, builds for SF-1 and SF-3, whether the three are all comments |

**Remaining criterion-5 gaps (all Saad's to supply or accept as "not recorded"):**
1. P02: Saad's "some playtest were not on this device" explains the 8 min 50 s of telemetry against about 30 min and the missing logged win, but the consent option read and the actual results of the sessions not on this device remain unrecorded (not claimed).
2. Consent is verbal only for P02, P03, P05 and Cold G4 Playtest; no text or option recorded; P04 reader and text not recorded.
3. Saad to confirm that tag `gold` is the "final G4 submission Gold build" for Cold G4 Playtest (the code and no-name wording are settled); P01 code confirmation; five unexplained 11-27 rooms.
4. P03 server or page, start time; P04 launch configuration; P05 GitHub Pages build.
5. Hypothesis mapping to H1 to H3 and M1 to M3 not given for P02 to P05.
6. Classmate reply timestamps, assignment source, session lengths and configurations.
7. Showcase (no event; window settled): SF-1 time, builds for SF-1 and SF-3; whether three comments are the full set.
8. No P05 findings or Student decision; P02 to P04 interpretation is as Saad recorded it.
9. Saad's approval of the log wording (v0.3 remains a draft until he approves).

**G5-PLG (2026-12-17):** P02 explanation, the Cold G4 Playtest code and build, and the showcase window are recorded in the log (v0.3). Docs only, no suite run.
