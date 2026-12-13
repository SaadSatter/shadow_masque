# G4 discussion post (draft for Saad)

**Status: DRAFT for Saad's review (task G4-FINAL-DRAFTS, 2026-12-13; reorganized in G4-PUB under decisions #340 and #341). Saad posts it; an agent never posts it.** The post
text below is a proposal in a first-person voice for him to rewrite. It says "Gold candidate" throughout. Nothing in it claims
that the instructor has approved or awarded Gold.

**The eight headings.** Saad gave the exact eight categories of the assignment announcement in decision #340 (section 2); the post uses them in that order with those
titles. The earlier note that the list was not found in the repository, and the checklist item that asked for a comparison with the announcement, are removed.

**Link state (2026-12-13).** Corrected documentation links point at the **official `main`** (`.../blob/main/...`). They resolve only after Saad merges the official
documentation PR (decision #341); until then the same paths at tag `gold` hold the older text. The playable build links point at the **frozen `gold` tag** (the development release,
the official tag). One `<LINK: ...>` placeholder remains because its target does not exist: the recording. The official tag has no GitHub release object; the downloadable files are on the
development release, which the post links. Do not post until the placeholder is replaced, and every link is opened in a private window.

## Post text

> **Shadow Masque, G4 (Gold candidate) deliverables**
>
> Build identity: Gold candidate commit `eb997e601fb676e5cc77caccb87e4e5129586c1c` (development repository, tag `gold`;
> official repository merge commit `f5c2cc064372c4e64ae502b97bb06498396e8bf8`, tag `gold`), `game.zip` SHA-256
> `c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67`, source archive SHA-256
> `0a50ce3cf6cb4946b8a7d6168784ec31fd721c44be7ebee3a8808670e0756cba`, rival weights SHA-256
> `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab` (TR-3).
>
> **Which link is which.** The playable Gold build is frozen at the tag `gold` in both repositories. Official `main` holds the same runtime code, assets, weights, evaluation results and
> release archives, plus later documentation-only corrections (the GDD, Configuration Document, Playtest Log, tracker, Risk Register, README and agent files). So the documentation links below
> point at official `main`, and the build and release links point at the tag. The tag never moved; `docs/final/RELEASE_ALIGNMENT.md` ("Identity of the frozen Gold build, of later
> documentation-only commits, and of the documentation differences") gives the three checks.
>
> 1. **Recording.**
>    3 to 5 minutes: `<LINK: G4 recording, unverified; not yet recorded or uploaded>`
> 2. **Official repository and gold tag, with README deliverable index:** official repository https://github.com/columbia-university-ai-games/final-saadsatter ;
>    root README with the "G4 deliverables" index (official `main`): https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/README.md ;
>    official tag `gold` (a tag page; the official repository has no GitHub release object): https://github.com/columbia-university-ai-games/final-saadsatter/releases/tag/gold ;
>    Gate decisions issue (for the Gold request and any instructor reply): https://github.com/columbia-university-ai-games/final-saadsatter/issues/1
> 3. **Deployed browser link, how to play, and local release instructions:**
>    deployed game (browser build): https://saadsatter.github.io/shadow_masque/ ;
>    downloadable release with `game.zip`, source archive and `SHA256SUMS` (development repository, frozen tag `gold`): https://github.com/SaadSatter/shadow_masque/releases/tag/gold ;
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
>    C1 and C5 figures. **Live evaluation: no live-model or paid evaluation was run, and no live-evaluation record exists.** CI evidence: development CI on release PR #83, Python 3.11 and 3.12, 4745 passed, 72 skipped, 49 xfailed:
>    https://github.com/SaadSatter/shadow_masque/actions/runs/49090498296 ; development CI on the Gold commit eb997e6 (push, same result):
>    https://github.com/SaadSatter/shadow_masque/actions/runs/49094967543 ; official CI on PR #7 (passed):
>    https://github.com/columbia-university-ai-games/final-saadsatter/actions/runs/49096167836 ; official CI on the push to `main` f5c2cc0 (passed):
>    https://github.com/columbia-university-ai-games/final-saadsatter/actions/runs/49096658737
> 7. **Updated Playtest Log, revised encounter, release triage and verification evidence:**
>    Playtest Log (with the P02 section) https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/playtest/LOG.md ;
>    the second external playtest, P02 (Saad's own record, including the release triage in its section 5) https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/orchestration/PLAYTEST-P02-2026-12-11.md
>    and its launch record https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/playtest/P02-LAUNCH-RECORD.md ;
>    no revised-encounter finding was linked to a change by an external player: P02 requested no change. There was no external fix verification and P03 was not held; the fixes were verified only by internal QA reports
>    (dive-kick input https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/orchestration/reports/PT-DK-qa5.md, lethal spikes https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/orchestration/reports/PT-6-impl-qa.md,
>    sword-throw timing https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/orchestration/reports/RC4-THROW-fix2-qa.md; all reports: https://github.com/columbia-university-ai-games/final-saadsatter/tree/main/game/docs/final/orchestration/reports).
>    The verification protocol https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/playtest/VERIFICATION_PROTOCOL_G4.md is a template that was not used.
>    No held-out evaluation and no repeated live runs were made.
> 8. **Tracker, updated Risk Register and accepted defects:**
>    tracker https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/TRACKER.md ;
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
| 2 | The Gold-candidate commit sha, tag, `game.zip` hash and weights hash equal the release note (`RELEASE_ALIGNMENT.md` "Build-identity check" printed `ALIGNED`) | |
| 3 | The two items that need a choice are made: whether the Gold request is posted in the issue, and whether R-C is shown (it is approved and applied) | |
| 4 | The post says "TR-3 failed C1 and C5" and nowhere says it passed | |
| 5 | The official documentation PR (G4-PUB) is merged by Saad **before posting**, because every documentation link above points at official `main`; if it is not merged, use the same paths at tag `gold`, which hold older text | |
| 6 | Saad's separate to-do list: the recording, the T18 Student decision, the weekly PPP, the three Braintrust replies | |
| 7 | Posted by Saad before the deadline, Monday 2026-12-14 23:59 ET (#215), and the issue reply (if any) is his | |
