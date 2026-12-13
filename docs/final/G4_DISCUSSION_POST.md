# G4 discussion post (draft for Saad)

**Status: DRAFT (task G4-KIT, 2026-12-12; decisions #305, #311). Saad posts it; an agent never posts it.** The post
text below is a proposal in a first-person voice for him to rewrite. Nothing in it claims Gold is approved.

**Where the eight links come from.** The G4 requirement list is in the GDF reader, "Gate 4: Final / Pre-Launch Review",
"Evidence for the review" (read with `gh api repos/columbia-university-ai-games/game-dev-f26/contents/docs/gdf.md`, read-only,
2026-12-12): *the Gold candidate and recording; Final GDD and Configuration Document; evaluation harness and results;
Update Playtest Log and Risk Register; release instructions; evidence that triaged fixes work; every development role
accounted for in the coverage map; accepted defects and the deterministic fallback.* The course's own numbered list of
G4 post categories was **not found in the repository or the reader**: the G2/G3 post had six (decision #142, in
`tasks/AUDIT-G23-final.md`) and I found no count of eight written down. The eight below are my grouping of that reader
list; if the course announcement lists them differently, change the headings and keep the links.

**Link state.** `exists today` means the path exists on official `main` 939a445 (the G2/G3 snapshot; checked with `gh api`,
read-only), **not** that its G4 content is there: the G4 content arrives with the one approved official push
(`RELEASE_ALIGNMENT.md` step 11). `<LINK: ..., unverified>` is a link that does not exist yet or that I could not
check. Do not post until every placeholder is replaced by a link opened in a private window.

## Post text

> **Shadow Masque, G4 (Gold candidate) deliverables**
>
> Build identity: commit `<SHA>`, tag `<LINK: gold tag, unverified>`, `game.zip` SHA-256 `<HASH>`, rival weights
> SHA-256 `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab` (TR-3).
>
> 1. **Recording (3 to 5 minutes):** `<LINK: G4 recording, unverified>`
> 2. **Gold candidate and official repository:** https://github.com/columbia-university-ai-games/final-saadsatter (exists today;
>    the `game/` folder equals the Gold commit only after the G4 push). Tag and release with `game.zip`, source archive and
>    `SHA256SUMS`: `<LINK: GitHub release for the gold tag, unverified>`. The README names where each deliverable is.
>    Deployed game (browser build): https://saadsatter.github.io/shadow_masque/
> 3. **Final GDD and Configuration Document** (dated "Changes since the last gate" for G4 at the top of each):
>    https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/GDD.md and
>    https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/CONFIGURATION.md
>    (both exist today; G4 content after the push)
> 4. **Production agents, coverage map, handoff chain and Student decisions:**
>    coverage map https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/agent-team/coverage-map.md (exists today);
>    handoffs https://github.com/columbia-university-ai-games/final-saadsatter/tree/main/agent-team/handoffs (exists today: two G2/G3 files);
>    origin notes for the Bug Fix and ML agents `<LINK: official agent-team origin notes, unverified>`;
>    the three-role chain T43 (Tech Lead, QA, Bug Fix, then QA) `<LINK: T43 reports in the official repository, unverified>`;
>    the handoff-driven revision R-C `<LINK: R-C commit, unverified; approved and applied in this release candidate as commit 83f0cad, #322, #324>`
> 5. **Evaluation harness and results (TR-3 evaluation, including the two failed criteria):**
>    `<LINK: TR3-EVAL report in the official repository, unverified; the report is included unchanged in this release candidate, not yet in the official repository>`.
>    In the frozen TR3-EVAL development evaluation, TR-3 failed C1 (146 wins of 256, threshold 148) and C5 (186 time-up
>    draws of 704, cap 71), 7 of 9 criteria passed, no threshold changed; it ships by my documented exception, decision
>    #300. Separately, Evaluation A, the local regression and integrity run (2x72 games, 21-21 wins each way, 30 time-up
>    draws, legacy-command caveat), is regression and integrity evidence, not strength evidence, and is not part of the
>    C1 and C5 figures. CI evidence: `<LINK: CI run on the gold commit, unverified>`
> 6. **Updated Playtest Log and Risk Register:**
>    https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/playtest/LOG.md (exists today),
>    https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/PROJECT_PLAN.md (exists today),
>    and the tracker https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/TRACKER.md (exists today)
> 7. **Release instructions, deterministic fallback and replay:** `game/README.md`
>    (https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/README.md, exists today): launch, replay and
>    the fallback taxonomy with the one command that demonstrates it; release plan and build-identity check in
>    `game/docs/final/RELEASE_ALIGNMENT.md` `<LINK: after the push, unverified>`
> 8. **Triage, accepted defects and verified fixes:** `game/docs/final/playtest/VERIFICATION_PROTOCOL_G4.md` and the session
>    record `<LINK: verification session record, unverified; no session has been run>`; accepted defects list
>    (`game/docs/final/GDD.md`, limitations) `<LINK: after the push, unverified>`; fix evidence: QA reports for the dive-kick input
>    (PT-DK), lethal spikes (PT-6), sword-throw timing (RC4-THROW) `<LINK: reports folder at the gold commit, unverified>`
>
> Gate decisions issue (for the Gold request and any instructor reply): https://github.com/columbia-university-ai-games/final-saadsatter/issues/1
> (exists, "Gate decisions", open).
>
> Known limits, stated plainly: TR-3 times out against a rival that hides; no H7 run and no paid
> model run were made; browser latency and a two-machine online duel are unmeasured.

## Checklist before posting (Saad)

| # | Check | Done |
| --- | --- | --- |
| 1 | Every `<LINK: ...>` replaced; each opened in a private window (a private Drive link must be shared to the grader) | |
| 2 | The Gold commit sha, tag, `game.zip` hash and weights hash equal the release note (`RELEASE_ALIGNMENT.md` "Build-identity check" printed `ALIGNED`) | |
| 3 | The two items that need a choice are made: whether the Gold request is posted in the issue, and whether R-C is shown (it is approved and applied) | |
| 4 | The post says "TR-3 failed C1 and C5" and nowhere says it passed | |
| 5 | Posted by Saad before the deadline, Monday 2026-12-14 23:59 ET (#215), and the issue reply (if any) is his | |
