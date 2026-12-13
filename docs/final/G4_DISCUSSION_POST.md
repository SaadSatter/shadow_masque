# G4 discussion post (draft for Saad)

**Status: DRAFT for Saad's review (task G4-FINAL-DRAFTS, 2026-12-13; decisions #305, #311, #337). Saad posts it; an agent never posts it.** The post
text below is a proposal in a first-person voice for him to rewrite. It says "Gold candidate" throughout. Nothing in it claims
that the instructor has approved or awarded Gold.

**Where the eight links come from.** The G4 requirement list is in the GDF reader, "Gate 4: Final / Pre-Launch Review",
"Evidence for the review" (read with `gh api repos/columbia-university-ai-games/game-dev-f26/contents/docs/gdf.md`, read-only,
2026-12-12): *the Gold candidate and recording; Final GDD and Configuration Document; evaluation harness and results;
Update Playtest Log and Risk Register; release instructions; evidence that triaged fixes work; every development role
accounted for in the coverage map; accepted defects and the deterministic fallback.* The course's own numbered list of
G4 post categories was **not found in the repository or the reader**: the G2/G3 post had six (decision #142, in
`tasks/AUDIT-G23-final.md`) and I found no count of eight written down. The eight below are my grouping of that reader
list; Saad approved these eight headings (decision #329). If the course announcement lists them differently, change the headings and keep the links; the announcement was not found, so checklist item 5 asks him to compare them.

**Link state (2026-12-13).** The one approved G4 push is done: official PR #7 merged as `f5c2cc064372c4e64ae502b97bb06498396e8bf8`
and the official tag `gold` exists. Every official link below is pinned to the tag `gold` and was checked with
`gh api repos/columbia-university-ai-games/final-saadsatter/contents/<path>?ref=gold` (read-only, 2026-12-13); the checks are listed in
`orchestration/reports/G4-FINAL-DRAFTS-tech-lead.md`. The official identity check printed ALIGNED: official `game/` is byte-identical to the dev
Gold-candidate commit. One `<LINK: ...>` placeholder remains because its target does not exist: the recording. The official tag has no GitHub release object; the downloadable files are on the
development release, which the post links. Do not post until the placeholder is replaced, and every link is opened in a private window.

## Post text

> **Shadow Masque, G4 (Gold candidate) deliverables**
>
> Build identity: Gold candidate commit `eb997e601fb676e5cc77caccb87e4e5129586c1c` (development repository, tag `gold`;
> official repository merge commit `f5c2cc064372c4e64ae502b97bb06498396e8bf8`, tag `gold`), `game.zip` SHA-256
> `c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67`, source archive SHA-256
> `0a50ce3cf6cb4946b8a7d6168784ec31fd721c44be7ebee3a8808670e0756cba`, rival weights SHA-256
> `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab` (TR-3). The official `game/` folder is byte-identical to the
> Gold candidate commit (identity check: ALIGNED).
>
> 1. **Recording (3 to 5 minutes):** `<LINK: G4 recording, unverified; not yet recorded or uploaded>`
> 2. **Gold candidate and official repository:** https://github.com/columbia-university-ai-games/final-saadsatter
>    Official tag: https://github.com/columbia-university-ai-games/final-saadsatter/releases/tag/gold (a tag page; the official repository has no GitHub release object).
>    Downloadable release with `game.zip`, source archive and `SHA256SUMS` (development repository):
>    https://github.com/SaadSatter/shadow_masque/releases/tag/gold
>    The game README names where each deliverable is: https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/README.md (at tag `gold`). The root README, with a "G4 deliverables" table, is https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/README.md once the proposed official documentation PR is merged (checklist item 6); do not link it before that.
>    Deployed game (browser build): https://saadsatter.github.io/shadow_masque/
> 3. **Final GDD and Configuration Document** (dated "Changes since the last gate" for G4 at the top of each):
>    https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/docs/final/GDD.md and
>    https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/docs/final/CONFIGURATION.md
> 4. **Production agents, coverage map, handoff chain and Student decisions:**
>    coverage map https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/agent-team/coverage-map.md;
>    handoffs https://github.com/columbia-university-ai-games/final-saadsatter/tree/gold/agent-team/handoffs (three files);
>    origin notes for the Bug Fix and ML agents: https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/agent-team/external-agents/2026-12-12-student-to-bug-fix.md,
>    https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/agent-team/handoffs/2026-12-12-student-to-bi.md and https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/agent-team/external-agents.md;
>    the three-role chain T43 (Tech Lead, QA, Bug Fix, then QA): https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/docs/final/orchestration/reports/T43-tech-lead.md,
>    https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/docs/final/orchestration/reports/T43-qa.md,
>    https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/docs/final/orchestration/reports/T43-c1-bug-fix.md and
>    https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/docs/final/orchestration/reports/T43-c1-qa.md;
>    the handoff-driven revision R-C (approved and applied 2026-12-12, #322, #324; development commits
>    https://github.com/SaadSatter/shadow_masque/commit/83f0cadaee7066d2fdc184a8803013b507d0f305 and
>    https://github.com/SaadSatter/shadow_masque/commit/8a38361537f56cec198107a7bf0472b0a4eaa3d6), as it stands in the official files
>    https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/agent-team/roles/qa.md and https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/.claude/agents/qa.md
> 5. **Evaluation harness and results (TR-3 evaluation, including the two failed criteria):**
>    https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/docs/final/orchestration/reports/TR3-EVAL.md (included unchanged).
>    In the frozen TR3-EVAL development evaluation, TR-3 failed C1 (146 wins of 256, threshold 148) and C5 (186 time-up
>    draws of 704, cap 71), 7 of 9 criteria passed, no threshold changed; it ships by my documented exception, decision
>    #300. Separately, Evaluation A, the local regression and integrity run (2x72 games, 21-21 wins each way, 30 time-up
>    draws, legacy-command caveat), is regression and integrity evidence, not strength evidence, and is not part of the
>    C1 and C5 figures. CI evidence: development CI on release PR #83, Python 3.11 and 3.12, 4745 passed, 72 skipped, 49 xfailed:
>    https://github.com/SaadSatter/shadow_masque/actions/runs/49090498296 ; development CI on the Gold commit eb997e6 (push, same result):
>    https://github.com/SaadSatter/shadow_masque/actions/runs/49094967543 ; official CI on PR #7 (passed):
>    https://github.com/columbia-university-ai-games/final-saadsatter/actions/runs/49096167836 ; official CI on the push to `main` f5c2cc0 (passed):
>    https://github.com/columbia-university-ai-games/final-saadsatter/actions/runs/49096658737
> 6. **Updated Playtest Log and Risk Register:**
>    https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/docs/final/playtest/LOG.md,
>    https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/docs/final/PROJECT_PLAN.md (risk notes and the Risk Register update),
>    and the tracker https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/docs/final/TRACKER.md ;
>    the second external playtest, P02 (Saad's own record) https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/docs/final/orchestration/PLAYTEST-P02-2026-12-11.md
>    and its launch record https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/docs/final/playtest/P02-LAUNCH-RECORD.md. The official `LOG.md` at tag `gold` holds P01 only; the P02 section (log version 1.1) is prepared in the development repository and is not in the official tag. Internal QA verification only; there is no external verification session.
> 7. **Release instructions, deterministic fallback and replay:** https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/README.md: launch, replay and
>    the fallback taxonomy with the one command that demonstrates it; release plan and build-identity check in
>    https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/docs/final/RELEASE_ALIGNMENT.md
> 8. **Triage, accepted defects and verified fixes:** P02 triage (Saad's record, section 5): https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/docs/final/orchestration/PLAYTEST-P02-2026-12-11.md .
>    No external verification session was run and P03 was not held; the fixes listed here were verified only by internal QA reports.
>    The verification protocol https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/docs/final/playtest/VERIFICATION_PROTOCOL_G4.md is a template that was not used.
>    No held-out evaluation and no repeated live runs were made, TR-3 was REJECTED (C1 and C5, item 5), and there is no external fix verification.
>    Accepted defects are in "Known limitations (G4)" in https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/docs/final/GDD.md;
>    fix evidence (QA reports): dive-kick input (PT-DK) https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/docs/final/orchestration/reports/PT-DK-qa5.md,
>    lethal spikes (PT-6) https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/docs/final/orchestration/reports/PT-6-impl-qa.md,
>    sword-throw timing (RC4-THROW) https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/docs/final/orchestration/reports/RC4-THROW-fix2-qa.md
>    (all reports: https://github.com/columbia-university-ai-games/final-saadsatter/tree/gold/game/docs/final/orchestration/reports)
>
> Gate decisions issue (for the Gold request and any instructor reply): https://github.com/columbia-university-ai-games/final-saadsatter/issues/1
> (exists, "Gate decisions", open).
>
> Known limits, stated plainly: TR-3 times out against a rival that hides; no H7 run and no paid
> model run were made; browser latency and a two-machine online duel are unmeasured. This is a Gold candidate; I am not
> claiming that Gold has been approved.

## Checklist before posting (Saad)

| # | Check | Done |
| --- | --- | --- |
| 1 | The one `<LINK: ...>` placeholder (the recording) replaced; each opened in a private window (a private Drive link must be shared to the grader) | |
| 2 | The Gold-candidate commit sha, tag, `game.zip` hash and weights hash equal the release note (`RELEASE_ALIGNMENT.md` "Build-identity check" printed `ALIGNED`) | |
| 3 | The two items that need a choice are made: whether the Gold request is posted in the issue, and whether R-C is shown (it is approved and applied) | |
| 4 | The post says "TR-3 failed C1 and C5" and nowhere says it passed | |
| 5 | The eight headings compared with the G4 announcement (not found by any agent: check the eight headings against the G4 announcement) | |
| 6 | The official documentation PR (root README "G4 deliverables" table and `agent-team/` corrections, prepared in G4-FINAL-FIX) merged by Saad, or the post's README link left on `game/README.md`; Saad's separate to-do list: the recording, the T18 Student decision, the weekly PPP, the three Braintrust replies | |
| 7 | Posted by Saad before the deadline, Monday 2026-12-14 23:59 ET (#215), and the issue reply (if any) is his | |
