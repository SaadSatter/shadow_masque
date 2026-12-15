# G4 discussion post (draft for Saad)

**Status: DRAFT for Saad's review (task G4-FINAL-DRAFTS, 2026-12-13; reorganized in G4-PUB under decisions #340 and #341). Saad posts it; an agent never posts it.** The post
text below is a proposal in a first-person voice for him to rewrite. It says "Gold candidate" throughout. Nothing in it claims
that the instructor has approved or awarded Gold.

**The eight headings.** Saad gave the exact eight categories of the assignment announcement in decision #340 (section 2); the post uses them in that order with those
titles. The earlier note that the list was not found in the repository, and the checklist item that asked for a comparison with the announcement, are removed.

**Link state (2026-12-14).** Documentation links point at the **official `main`** (`.../blob/main/...`). The playable build links point at the successor Gold candidate,
tag **`gold-end-screen`** (the development release, the official tag; `gold-controls-panel` before it); the original `gold` tag is kept unchanged as history. The recording link was added on 2026-12-14. The official tag has no GitHub release object; the downloadable files are on the
development release, which the post links. Do not post until the placeholder is replaced, and every link is opened in a private window.

## Post text

> **Shadow Masque, G4 (Gold candidate) deliverables**
>
> Build identity: Gold candidate commit `2841d2a9f79fac4a93847b04fe07434448648bba` (development repository, tag `gold-end-screen`;
> official repository tag `gold-end-screen`), web build `37566ffd`, `game.zip` SHA-256
> `c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67`, source archive SHA-256
> `ccf2a99e994dccd9341c85d92db315b666f08058150cbcdcd148a95664e27538`, rival weights SHA-256
> `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab` (TR-3).
>
> **Which link is which.** The Gold candidate is tag `gold-end-screen` in both repositories: the Controls-panel build plus an end-of-duel popup
> (You Won, You Lost or Draw, with Rematch and Main menu), with gameplay, AI, weights and evaluation configuration unchanged. The original `gold` tag is kept unchanged as history. Documentation links point at
> official `main`; build and release links point at the tag. `docs/final/RELEASE_ALIGNMENT.md` ("Gold candidate: gold-end-screen") gives the identity check (ALIGNED).
>
> 1. **Recording.**
>    3 to 5 minutes: https://drive.google.com/file/d/1_gwvtK0WjOVG-nEIIx6-ocDjHIHoKfNI/view?usp=drive_link
> 2. **Official repository and gold tag, with README deliverable index:** official repository https://github.com/columbia-university-ai-games/final-saadsatter ;
>    root README with the "G4 deliverables" index (official `main`): https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/README.md ;
>    official tag `gold-end-screen` (a tag page; the official repository has no GitHub release object): https://github.com/columbia-university-ai-games/final-saadsatter/releases/tag/gold-end-screen ;
>    Gate decisions issue (for the Gold request and any instructor reply): https://github.com/columbia-university-ai-games/final-saadsatter/issues/1
> 3. **Deployed browser link, how to play, and local release instructions:**
>    deployed game (browser build): https://saadsatter.github.io/shadow_masque/ ;
>    downloadable release with `game.zip`, the web build, source archive and `SHA256SUMS` (development repository, tag `gold-end-screen`): https://github.com/SaadSatter/shadow_masque/releases/tag/gold-end-screen ;
>    how to play, launch, replay, deterministic fallback with its one demonstration command: https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/README.md ;
>    release plan, outcome and the build-identity check: https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/RELEASE_ALIGNMENT.md
> 4. **Final GDD and Configuration Document, including the agent extension manifest and coverage map** (dated "Changes since the last gate" for G4 at the top of each):
>    https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/GDD.md and https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/CONFIGURATION.md ;
>    agent extension manifest (`agent-config.json`): https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/agent-config.json ;
>    coverage map: https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/agent-team/coverage-map.md ;
>    agents outside the course tool's eight roles: https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/agent-team/external-agents.md
> 5. **Handoffs, origin notes and the evidence-driven agent revision commit:**
>    handoffs https://github.com/columbia-university-ai-games/final-saadsatter/tree/main/agent-team/handoffs ;
>    origin notes for the Bug Fix and ML agents: https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/agent-team/external-agents/2026-12-12-student-to-bug-fix.md and https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/agent-team/handoffs/2026-12-12-student-to-bi.md ;
>    the three-role chain T43 (Tech Lead, QA, Bug Fix, then QA): https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/orchestration/reports/T43-tech-lead.md,
>    https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/orchestration/reports/T43-qa.md, https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/orchestration/reports/T43-c1-bug-fix.md and
>    https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/orchestration/reports/T43-c1-qa.md ;
>    the evidence-driven agent revision R-C (approved and applied 2026-12-12, #322, #324; development commits
>    https://github.com/SaadSatter/shadow_masque/commit/83f0cadaee7066d2fdc184a8803013b507d0f305 and
>    https://github.com/SaadSatter/shadow_masque/commit/8a38361537f56cec198107a7bf0472b0a4eaa3d6), as it stands in https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/agent-team/roles/qa.md and https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/.claude/agents/qa.md
> 6. **Evaluation harness and results, including CI and live evaluation records:**
>    TR-3 evaluation report https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/orchestration/reports/TR3-EVAL.md (included unchanged).
>    In the frozen TR3-EVAL development evaluation, TR-3 failed C1 (146 wins of 256, threshold 148) and C5 (186 time-up
>    draws of 704, cap 71), 7 of 9 criteria passed, no threshold changed; it ships by my documented exception, decision
>    #300. Separately, Evaluation A, the local regression and integrity run (2x72 games, 21-21 wins each way, 30 time-up
>    draws, legacy-command caveat), is regression and integrity evidence, not strength evidence, and is not part of the
>    C1 and C5 figures. **Live evaluation:** the TR-3 rival is a local PPO policy, and the 8,448 TR3-EVAL games ran its actual inference (0 policy errors, 0 aborted, 0 fallbacks); summary with latency, $0 API cost and limits: https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/evaluation/G4_EVALUATION_SUMMARY.md . No external LLM or paid model evaluation was run. CI evidence: development CI on the Gold candidate commit c19f500 (push), Python 3.11 and 3.12, each 4746 passed, 72 skipped, 49 xfailed:
>    https://github.com/SaadSatter/shadow_masque/actions/runs/49436636849 (gold-end-screen, PR #99) and https://github.com/SaadSatter/shadow_masque/actions/runs/49211981243 (gold-controls-panel) ; official CI on the earlier `gold-controls-panel` sync (PR #10, passed): https://github.com/columbia-university-ai-games/final-saadsatter/actions/runs/49214997649 ; official CI on the push to `main` d6cb1ec (passed): https://github.com/columbia-university-ai-games/final-saadsatter/actions/runs/49217038654
> 7. **Updated Playtest Log, revised encounter, release triage and verification evidence:**
>    Playtest Log (P01, P02 and P03) https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/playtest/LOG.md ;
>    the second external playtest, P02, a post-Alpha release playtest (Saad's complete record: session, consent, observations, questionnaire, interpretation, release triage in section 7 and release recommendation) https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/orchestration/PLAYTEST-P02-2026-12-11.md ;
>    the third external playtest, P03, a release verification playtest of the Controls-panel build (Saad's record) https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/orchestration/PLAYTEST-P03-2026-12-13.md ;
>    finding linked to a change and verified: P02's onboarding and dive-kick timing feedback → the in-game Controls panel (PR #87, https://github.com/SaadSatter/shadow_masque/pull/87) → P03, a new player, used the panel,
>    had no dive-kick difficulty and beat TR-3 in the first match (Playtest Log sections 7, 8 and 12). P02 and P03 are different players, so the difference is not attributed to the panel alone.
>    comparative playtest P04 (the spike-aware scripted baseline `baseline-4-spk1`, then TR-3; Saad's record; qualitative; session 2026-12-14 about 01:00 ET on Gold plus a local baseline-selection change, per Saad) https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/orchestration/PLAYTEST-P04-COMPARATIVE.md :
>    even against a spike-aware scripted baseline the player won with sword throws and traps, but had to pursue and fight TR-3, found it harder to predict, and chose TR-3 to play again
>    "because it was more challenging and interesting" (one participant, qualitative; disguises mostly recovered weapons, an accepted limitation);
>    Release triage (defects with reproduction tests, fix commits and QA verification; usability findings; accepted issues with reasons): https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/G4_RELEASE_TRIAGE.md .
>    Earlier fixes were verified by internal QA reports and checked by P03 at session level only
>    (dive-kick input https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/orchestration/reports/PT-DK-qa5.md, lethal spikes https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/orchestration/reports/PT-6-impl-qa.md,
>    sword-throw timing https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/orchestration/reports/RC4-THROW-fix2-qa.md; all reports: https://github.com/columbia-university-ai-games/final-saadsatter/tree/main/game/docs/final/orchestration/reports).
>    No held-out evaluation and no repeated live runs were made.
> 8. **Tracker, updated Risk Register and accepted defects:**
>    tracker, with the weekly PPP https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/TRACKER.md#weekly-ppp-progress-plans-problems ;
>    Risk Register (risk notes in the project plan) https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/PROJECT_PLAN.md ;
>    accepted defects are in "Known limitations (G4)" in https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/GDD.md
>
> Known limits, stated plainly: TR-3 times out against a rival that hides; TR-3 failed C1 and C5; no H7 run and no paid
> model run were made; browser latency and a two-machine online duel are unmeasured. This is a Gold candidate; I am not
> claiming that Gold has been approved.

## Checklist before posting (Saad)

| # | Check | Done |
| --- | --- | --- |
| 1 | The one `<LINK: ...>` placeholder (the recording) replaced; each opened in a private window (a private Drive link must be shared to the grader) | |
| 2 | The Gold-candidate commit sha (`2841d2a`), tag `gold-end-screen`, `game.zip` hash and weights hash equal the release note (`RELEASE_ALIGNMENT.md` "Gold candidate: gold-end-screen": `ALIGNED`) | |
| 3 | The two items that need a choice are made: whether the Gold request is posted in the issue, and whether R-C is shown (it is approved and applied) | |
| 4 | The post says "TR-3 failed C1 and C5" and nowhere says it passed | |
| 5 | Done 2026-12-14: the official sync is merged (d6cb1ec, PR #10) and tagged `gold-controls-panel`; official CI passed | |
| 6 | Saad's separate to-do list: the recording and the three Braintrust replies (the weekly PPP is in the tracker, approved 2026-12-14; the three-role chain requirement is met by T43) | |
| 7 | Posted by Saad before the deadline, Monday 2026-12-14 23:59 ET (#215), and the issue reply (if any) is his | |
