# G4 weekly progress reports (PPP): DRAFT for Saad's approval

**DRAFT. Not approved. Not Saad's text.** Prepared 2026-12-13 under decision #341 (Saad, #340 section 3: "Draft the outstanding G4 weekly progress reports from actual dated records for my approval. Do not invent progress, problems, plans or personal reflections."). Nothing here goes into `TRACKER.md` or any submission until he approves, edits or strikes it. He wrote the first PPP himself (decision #141: "Saad's PPP for the week of 2026-11-23, written and approved by him"; the agent draft was not used), so these drafts are a starting point for him and not a replacement for his voice.

## Which weeks lack a PPP

- The only PPP in the tracker is `docs/final/TRACKER.md` "Weekly PPP (Progress, Plans, Problems)", "Week: November 23–28, 2026" (Monday to Saturday), Saad's own text (#141, 2026-11-28). The official copy at `gold` (`game/docs/final/TRACKER.md` line 127) carries the same single week. I searched `docs/final/` and `docs/final/orchestration/` for another PPP and found none.
- The course requirement is only "Tracker includes Tasks, Weekly PPP (progress/plans/problems) and Risk Register" (`inputs/FINAL_REQUIREMENTS.md` line 29). No document I read sets a day-of-week cadence. I followed the existing entry's heading format, `Week: <start>–<end>, 2026`, and continued weekly from 2026-11-29.
- **Weeks with no PPP, so drafted here:** (1) November 29 to December 5; (2) December 6 to December 12; (3) December 13 to the G4 recording deadline, Monday December 14 11:59 p.m. (#215). Week 3 is partial: records exist only through 2026-12-13, and I mark December 14 "no record".
- Saad decides whether these three become three entries, one combined G4 entry, or fewer. Not decided here.

## How to read the citations

- `D#n` is decision row n. Rows 52 to 63 are in `DECISIONS-2026-11-24.md`; rows 100 and above are in `DECISIONS-2026-11-28.md`; `DECISION-340-G4-PUBLICATION-2026-12-13.md` holds #340's verbatim text. All under `docs/final/orchestration/`.
- `RL date task` is a `REVIEW_LOG.md` row; `STATUS` is `STATUS.md`; `SAAD-TEXTS` are `SAAD-TEXTS-2026-12-12.md` and `-13.md`. Branch names and commit ids are as the records give them.
- Wording stays with the records. Where a record says "ACCEPT WITH NOTES" or "REJECT", I say that. I draw no conclusions the records do not draw. "No record" means I searched the files above and found nothing; Saad may know more.
- "Saad's playtest" and "Saad's decision" appear only where a decision row quotes him. Every Progress item below is work that a record says was done, not what Saad felt about it.

---

## Week: November 29 – December 5, 2026 (DRAFT)

**Progress**

- Started the side-scrolling world after Saad's 2026-11-29 request, "Can we work on making the game a side scroller on continuous maps? We will worry about the retraining later" (D#152). T28 (continuous six-room world, 10-wide window) closed at Gate 3 on 2026-11-30 on `experiment/scroll`, with Gate 1 ACCEPT WITH NOTES and Gate 2 ACCEPT WITH NOTES (RL 2026-11-30 T28, d35c2ca; cleanup round T28-fix4 31522d7, D#163).
- Added the human trap key (T38), a smoother follow camera after Saad's 2026-11-30 playtest note that "the side scrolling is not very smooth" (T39, D#173, RL 2026-11-30), and housekeeping T40 (RL 2026-12-01, suite 2526 passed, 33 skipped, 6 xfailed).
- Built and froze the encoder for the new observation (T41 to T41-fix5, D#179, D#185, D#186) and sealed the held-out set H7 (T42, seal aa2c0dd, RL 2026-12-02).
- Approved and merged the ARCH-2 agent re-organisation, adding the ML Agent and Bug Fix Agent as production agents (D#187, RL 2026-12-02 A1, main 886a019), then repaired its allowlist defect (A2, D#193, main c52ad01, RL 2026-12-03).
- Ran the first chain through the new route, Tech Lead to QA (REJECT, one major defect) to Bug Fix to QA, for the disguise specialist T43 (RL 2026-12-02 T43 Gate 1, RL 2026-12-03 T43-c1 and T43 Gate 3: da00e71, 91aaa92, a518c71, ec1267c; closed ACCEPT WITH NOTES) and for T44 (RL 2026-12-03). Saad accepted the closures (D#202).
- Authorised and ran one TR-1 PPO training run from the frozen commit 03ead03 (D#206). The run ended on its time cap with 324 updates and 0 policy errors (RL 2026-12-04 TR-1). Gate 2 said improvement was demonstrated only on training starts and "supports almost nothing" against run 1 (same row).
- Ran the stalemate diagnosis and the sampled-inference follow-up (TR-XP, TR-XF, D#207 to D#211). Sampled inference was closed as an unsuccessful standalone intervention (D#211, RL 2026-12-04 TR-XF results).
- Trained and evaluated TR-2 after Saad's approval (D#212). The recorded result is PASS on all six frozen pooled criteria, "ACCEPT WITH NOTES", with the Gate 2 note that the start-clustered D2 bound is lower (RL 2026-12-05 TR-2 result, ml/TR-2-R 4b7b441; D#213). TR-2 became a playable side-scrolling candidate (INT-I, RL 2026-12-05, c604be6, suite 3476 passed, 34 skipped, 7 xfailed).
- Handled G4 production-team requirements: the official deadlines were recorded (G4 recording Monday December 14, 11:59 p.m.; G5 Friday December 18, 7:00 p.m., D#215); Saad chose to register the ML Agent under `bi` and keep the Bug Fix Agent as its own agent with a companion (D#218, RL 2026-12-05 G4-PKG-r1); the course-tool extension TOOL-X was developed and passed (D#221 to D#224, RL 2026-12-05).
- CI repairs: the CI timeout fix and portable golden digests passed (CI-T and CI-T-c1, PR #48 head 3.11 and 3.12 green, RL 2026-12-05).
- Saad's own playtest findings PT-1, PT-2 and feature PT-3 were recorded verbatim in `PLAYTEST-FINDINGS-2026-12-05.md` section 1 (D#226); PT-3 was merged as PR #57 under #234 (RL 2026-12-05 PT-3).

**Plans** (as recorded in this week)

- Meet the G4 team-tool and documentation requirements: origin-note target by 12-05 where feasible (D#195); organise remaining work into the three parallel workstreams of D#216; first register the agents (D#218); run the chain and the handoff-driven revision (D#218, D#222).
- Keep the single-use H7 evaluation after the playtests (D#225 title: "H7 after playtests"); no merge of `experiment/scroll` into `main` and no official repository update yet (D#225: "Do not merge experiment/scroll into main or update the official course repository yet.").
- Resolve PT-1 and PT-2 through the QA and Bug Fix workflow Saad set (D#226: "Assign the Tech Lead to investigate both findings ... Have QA independently reproduce ...").
- The G4-AUDIT's ranked gaps, received 2026-12-05 (RL 2026-12-05 G4-AUDIT, `audit/G4-readiness` 779cc27 and dab3def): third formal agent and origin note; second external playtest "by 12-11" (G4-AUDIT r1 row); shipped build undecided; chain and Student decisions partial; documents refresh.

**Problems**

- T43's first QA pass was a REJECT with one major defect: the hosted archive did not ship the new module (RL 2026-12-02 T43 Gate 1, 91aaa92).
- T44's Gate 3 was a REJECT on a repository invariant, a tracked screenshot (RL 2026-12-03 T44 Gate 3 REJECT). Repaired in T43-c2 and T44-c2 under D#201 (same date). The lesson is recorded in the log: "QA evidence must not include image files". The T38 evidence PNG had the same effect and "missed at T38 Gate 3" (RL 2026-11-30 T28-prep).
- H7 exposure incident: an Evaluation Specialist's commands named H7 files. The record says no H7 data was returned, no H7 game was run, verdict "CONFINED" (`INCIDENT-H7-2026-12-03.md`, D#202, D#203).
- PPO weights from the old line were invalid for the new observation ("PPO invalid on this line", D#156; "weights INVALID_FOR_ENCODER", RL 2026-12-04 TR-1).
- TR-XF criterion (a) was not met (S1 2 of 4, S05 0 of 4; RL 2026-12-04 TR-XF results). A TR-1 self-play time-up rate went from 37.5% to 74% (RL 2026-12-04 TR-1, Gate 2).
- CI red on Linux: six M3 golden-digest tests failed on bit-exact hashes captured on macOS; "pre-existing since ml/M3 run 47048705083 (2026-12-03), hidden by the old timeout" (RL 2026-12-05 CI-T). Repaired the same day (CI-T-c1).
- Late on 2026-12-05 PT-1 and PT-2 each failed Gate 3 once (RL 2026-12-05 PT-1 FAIL, PT-2 FAIL); PT-2 passed on cycle 1 of its repair the same day. PT-1 was integrated on 2026-12-06 (next week).
- TR-2 training storage: the record lists "failure to monitor storage during training" as a production-process lesson (D#214).
- External playtest: the G4-AUDIT of this week lists "no external playtest after P01" as a ranked gap (RL 2026-12-05 G4-AUDIT). No playtest by an external player is recorded for this week.

---

## Week: December 6 – December 12, 2026 (DRAFT)

**Progress**

- Integrated PT-1 (RL 2026-12-06 PT-1 integrated, PR #61, suite 3739 passed, 35 skipped, 11 xfailed). After Saad's second personal playtest he rejected PT-1's visual design and asked for a full-viewport revision ("I reject PT-1's current visual design following my second personal playtest", D#240, 2026-12-06). PT-1R was built and passed its gates (RL 2026-12-06 PT-1R, RC3 = cb15ff2). On 2026-12-09 Saad recorded it as accepted: "The side-scrolling and full-screen visibility are acceptable for now. Record PT-1R as student gameplay-accepted and authorize its merge into experiment/scroll, subject to all required gates having passed." (D#247).
- Decided and built the playtest-driven rule changes PT-4 to PT-9 (D#247 to D#264; the combat-balance proposal PT-7 is Saad's own, D#248; PT-DK dive-kick input and hint, D#252 to D#257; PT-8 merge in D#262, RL 2026-12-06 PT-DK PT-8 Gate 3 PASS at 420b70d). Rule changes landed on `experiment/scroll` after gates; each decision row is the record.
- Recorded and integrated the RC4 mechanics (RC4-DK dive-kick, RC4-THROW, RC4-INT, RL 2026-12-09, int/RC4-on-scroll 56f6712, all gates "ACCEPT"/"ACCEPT WITH NOTES", clean suites 4284/71/49/0 and 4370/71/49/0 as the rows give them). Saad's RC5 human playtest passed: "I have completed RC5 human playtesting and am satisfied with the gameplay. Mark the human playtest gate as passed and record my approval." (D#295, 2026-12-10).
- TR-3: planned (D#280, D#286, 2026-12-08), wired and frozen (TR3-ACT, TR3-WIRE, TR3-FINAL; RL 2026-12-09 and 2026-12-10, frozen commit 7996dc5, QA 4631/71/49/0 clean), and launched on Saad's approval (D#290 2026-12-09, D#296 2026-12-10). TR-3-FT was proposed and then launched after approval (D#297 to D#299, 2026-12-10).
- Policy selection: "Select Option 2: TR-3 as the intended shipping policy through an explicitly documented exception, subject to external playtest acceptance." (D#300, 2026-12-10). The row records that TR-3 and TR-3-FT are recorded as failed evaluations (7 of 9 passed) and that all nine original thresholds are preserved.
- P02 playtest: the TR-3 build was approved for P02 (D#301, 2026-12-10); Saad recorded "Play test works and I approve, we can finalize this as our AI trained rival" after a remote-browser smoke test (D#302, 2026-12-11); his P02 record is `PLAYTEST-P02-2026-12-11.md` (D#307, 2026-12-12), and he wrote "I recommend retaining the current TR-3 behavior based on this playtest." (same row).
- Release-candidate and documentation work: G4-KIT (RL 2026-12-12), G4-DRAFTS (RL 2026-12-12; the review packet), G4-DOCS (final GDD and Configuration, RL 2026-12-12 PASS WITH NOTES, 4637 passed, 72 skipped, 49 xfailed), Cloudflare default launcher and repair (RL 2026-12-12), RC4-DK-ART (RL 2026-12-12; Saad accepted the look per the log row; D#313 records the merge), TR3-DEFAULT (RL 2026-12-12, D#306: "TR-3 default (Recommended)") and FB-COUNT-c1 (RL 2026-12-12, D#317).
- Integrated release candidate `release/G4-RC` started on 2026-12-12 (RL 2026-12-12 G4-RC, PARTIAL; completed next week) and the packet revision r2 passed QA with notes (RL 2026-12-12 G4-DRAFTS-r2).
- Saad supplied four first-person texts for the packet (T1 to T4, `SAAD-TEXTS-2026-12-12.md`, D#322) and made the packet-review decisions D#322.

**Plans** (as recorded in this week)

- G4 Gold preparation and release-readiness priorities (D#305, D#311); the evaluation plan, with A approved, B deferred and C held (D#312); and scope freeze "We are freezing gameplay scope. Only release-blocking fixes, documentation corrections, and verification work should continue." (D#321, 2026-12-12).
- Hold the Gold request, merge, deployment, official push and tag until his approval (D#321: "Do not merge into main, deploy, push to the official repository, create the Gold tag, run paid evaluations, or execute H7 without my explicit approval.").

**Problems**

- PT-1's visual design was rejected after Saad's second playtest (D#240).
- PT-DK failed two QA to Bug Fix cycles: "two failed QA–Bug Fix cycles → line stopped pending Saad" (RL 2026-12-06 PT-DK, QA cycle 2 REJECT). It later passed (RL 2026-12-06 PT-DK (PT-8) Gate 3 PASS; D#256, D#257).
- A dive-kick usability issue was investigated (D#252, D#253); the dive-kick art did not exist for RC5 ("old dive-kick art", RL 2026-12-09 RC4-INT), and it was produced and accepted on 2026-12-12 (RL 2026-12-12 RC4-DK-ART; first QA pass REJECT on a stale MANIFEST.tsv, repaired).
- TR-3 **did not meet** all pre-registered thresholds. In Saad's words in the decision row: it "fails C1 by two wins and substantially fails C5; time-ups are a significant known weakness, esp. vs lurk; TR-3-FT no meaningful improvement" (D#300). TR-3 is shipped by documented exception, not as a pass (D#300: "never describe TR-3 as passed").
- Evaluation A as specified ran the legacy `ppo-run-1`, not TR-3 (RL 2026-12-12 G4-RC, PARTIAL); a supplementary TR-3 run exists outside the specified plan (same row).
- One failing test in the release run: a CF-c1 QA probe banned `shell=True` while an existing test used it (RL 2026-12-12 G4-RC, 1 failed, 4713 passed); Saad approved the one-line edit in D#323 item 1.
- A fallback double count was found by QA (F1) and repaired (RL 2026-12-12 TR3-DEFAULT Gate 1, FB-COUNT-c1, D#317, D#320).
- A dive-kick test failed once in the Tech Lead's run and could not be reproduced: "tech-lead's failure not reproduced, unexplained (F2, minor, not routed)" (RL 2026-12-12 G4-DOCS).
- Second external playtest: P02 was held (2026-12-11, D#302, D#307). P03, planned for 2026-12-12 (D#300: "P02 12-11 and P03 12-12"), has no record; the review packet row P11 says "P03 pending; no record of a session", and decision #338 records "P03 not held" (next week).

---

## Week: December 13 – December 14, 2026 (partial week; records through December 13) (DRAFT)

**Progress**

- Saad signed T1, T2 and T3 and the P02 observations (D#324, 2026-12-13) and T4 with his replacement sentence (D#325); the packet is recorded "fully signed". He accepted the integrated results and 40f5560 as the final release candidate unless a release blocker appeared (D#326, D#327); the final release commit is 02b58ac (RL 2026-12-13 G4-RC Gate 3 final); the suite on 40f5560 was `4745 passed, 72 skipped, 49 xfailed` (RL 2026-12-13 G4-RC Gate 1 QA).
- CI fix and PR #83: one test needed `--lan` (D#329); PR #83 CI was red once (1 failed/4744 passed on 3.11 and 3.12), then green at b162b76 (run 49090498296: 4745 passed, 72 skipped, 49 xfailed on both versions; RL 2026-12-13). Saad approved the merge and deployment (D#332); merged to main as 58b2561.
- Hosting: Saad approved Option A, serving at `https://saadsatter.github.io/shadow_masque/` (D#333); QA found the identity check ALIGNED and a hosted AI launch OK (RL 2026-12-13 G4-HOST-qa aa0c235). PR #84 merged with CI green, producing the Gold source commit eb997e6 (D#334; RL 2026-12-13). Tag `gold` and the release "Shadow Masque — G4 Gold Candidate" were published (D#335; `https://github.com/SaadSatter/shadow_masque/releases/tag/gold`).
- Official repository: Saad approved the publication (D#337). The official tag `gold` points to f5c2cc0 (RL 2026-12-13 G4-OFFICIAL-ID-qa c2c3490, ALIGNED; "Official publication complete (#337)").
- Release freeze (D#338): both Gold tags frozen; discussion post and Gold-request drafts finished on `docs/G4-FINAL-DRAFTS` and not posted.
- Final documentation audit (D#339), documentation fixes (`docs/G4-FINAL-FIX` 957b07d) and QA ACCEPT (gate/G4-FINAL-FIX-qa 595c9ab, RL 2026-12-13); all local, nothing pushed; Saad accepted the audit and QA (D#340, D#341).

**Plans** (as recorded this week)

- Controlled publication plan (D#341): documentation PRs to development and official main; allowlist; independent QA; "Stop for my approval before merging either PR." Both Gold tags and the playable build stay unchanged (D#340).
- Remaining Student decisions: T18 proposal and these PPP drafts for Saad's review, the hold-condition clarification (D#340 item 3), release checks (CI enforcement disclosure, `game.zip` clean-extraction smoke, compliance matrix re-review). These are tasks of #341, not completed work.
- G4 recording due Monday 2026-12-14 at 11:59 p.m., and G5 on Friday 2026-12-18 at 7:00 p.m. (D#215).
- 2026-12-14: no record yet.

**Problems**

- PR #83 CI red once: a test (`test_the_server_entry_point_loads_tr3_by_default`) needed `--lan` because the runner has no cloudflared (RL 2026-12-13 PR #83; D#329). Repaired by the approved one-line edit.
- The hosted leg of the first identity check failed: `shadowmasque.com` was unregistered, and `github.io` redirected to it (RL 2026-12-13 D=58b2561; "Release sequence stopped; no rollback (build correct)"). Corrected by D#333.
- Ungated code in `main` 31acb03 was found and excluded from the Gold release; kept on branch `archive/G4-excluded-31acb03` (D#329).
- Gate 1 notes accepted by Saad: one failing run of `tests/test_eval_suite.py::test_a_real_heldout_run_is_claimed_once_per_frozen_policy` that passed on QA's rerun, cause unverified (D#331 note 1; it is an automated unit test of a ledger and "NOT a held-out policy evaluation"); `tests/test_t22_server.py:148` does not exercise the weights-failure path without cloudflared (D#331 note 2).
- No external verification session and no P03 session took place: "no external verification session, P03 not held, fixes verified by internal QA only" (D#338). The disclosure replaces a placeholder rather than claiming it.
- The official repository is private; an anonymous fetch of its links returns 404 (RL 2026-12-13 G4-FINAL-DRAFTS); graders need access.
- Requirements-audit findings still open at the time of the audit: the chain of three roles and two handoffs with each decision is rated PARTIAL (G4-FINAL-AUDIT item 11, `audit/G4-FINAL-AUDIT` d5b568e). See `T18-STUDENT-DECISION-DRAFT.md` section 3 for why this is a T43-chain question and not a T18 one.

---

## What I could not fill, so a line is left for Saad

Each section above is built only from records. Items below have no record in the files I searched. Saad can supply them in his own words or leave them out.

- Any planned or completed external playtest between P01 (2026-11-27) and P02 (2026-12-11): no record for the week of 2026-11-29 to 2026-12-05; P03 not held (D#338).
 Saad's note: ______________________________
- Hours worked, who did what by day, and any personal reflection: no record, and I have not written any.
 Saad's note: ______________________________
- Plans for 2026-12-14 beyond the recording deadline and the pending publication approval: no record.
 Saad's note: ______________________________
- Whether the three weekly entries should be separate PPP entries or one combined G4 entry, and whether they go into `TRACKER.md` on development and official main: Saad decides.
 Saad's decision: ______________________________

**Not allowed and not done:** no personal reflection, no claim of effort or intent, no item without a cited record, no edit to `TRACKER.md` or any signed text. This file is a draft in `drafts/` and is the only file changed for the PPP.
