# G4 Gold approval request (DRAFT, for Saad's approval)

**Status: DRAFT, for Saad's approval (task G4-FINAL-DRAFTS, 2026-12-13; decision #337). Saad posts it in the Gate decisions issue
(https://github.com/columbia-university-ai-games/final-saadsatter/issues/1); an agent never posts it.** This is a request for
the instructor to consider. It is not an approval, and nothing here says that Gold has been awarded. The build is a Gold candidate.

**Source.** Built from the signed review packet, `docs/final/orchestration/drafts/G4-SAAD-REVIEW-PACKET.md`, section 6.5 (Gold approval
request) and section 6.6 (hold conditions), read at the Gold commit; the file is byte-identical in the official repository at tag `gold`
(checked 2026-12-13 with `gh api ...contents/game/docs/final/orchestration/drafts/G4-SAAD-REVIEW-PACKET.md?ref=gold`).
The packet is recorded as fully signed on 2026-12-13 (#325). Saad's signed wording in "Request text" is unchanged except for the single
placeholder `[G4-RC SHA — filled after integrated verification]`, which is now the commit below. Everything outside the quoted request is
drafting for his review.

## Identity filled in

**Updated 2026-12-14 (later, Saad's decision):** the request names the current Gold candidate `gold-end-screen`: `gold-controls-panel` plus the end-of-duel popup (PR #99); gameplay, AI, weights and `game.zip` unchanged. The earlier tags `gold` and `gold-controls-panel` and their release files are unchanged and are not the build requested.

| Item | Value |
| --- | --- |
| Gold candidate commit (development repository) | `2841d2a9f79fac4a93847b04fe07434448648bba`, tag `gold-end-screen` (PR #99 merge) |
| Development release | https://github.com/SaadSatter/shadow_masque/releases/tag/gold-end-screen (`game.zip`, web build, `manifest.json`, `SHA256SUMS`, source archive) |
| Official repository | tag `gold-end-screen`: https://github.com/columbia-university-ai-games/final-saadsatter/releases/tag/gold-end-screen (tag page; no official GitHub release object), on the `game/` sync merge commit |
| Identity check | ALIGNED, 2026-12-14: a clean build of `2841d2a` gives web build `37566ffd`, byte-identical to the release and to the hosted page (`RELEASE_ALIGNMENT.md`, "Gold candidate: gold-end-screen") |
| Web build | `37566ffd` |
| `game.zip` SHA-256 | `c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67` |
| Source archive SHA-256 | `ccf2a99e994dccd9341c85d92db315b666f08058150cbcdcd148a95664e27538` |
| TR-3 rival weights SHA-256 | `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab` |
| Development CI (Gold candidate, PR #99 head a02058f) | Python 3.11 and 3.12, each 4746 passed, 72 skipped, 49 xfailed: https://github.com/SaadSatter/shadow_masque/actions/runs/49436636849 |
| Development CI (PR #87) | pytest 3.11 and 3.12 and smoke passed: https://github.com/SaadSatter/shadow_masque/actions/runs/49210354583 |
| Official CI | PR #10: https://github.com/columbia-university-ai-games/final-saadsatter/actions/runs/49214997649 (passed); push to `main` d6cb1ec: https://github.com/columbia-university-ai-games/final-saadsatter/actions/runs/49217038654 (passed) |
| Public game | https://saadsatter.github.io/shadow_masque/ (build `37566ffd`) |

## Request text (post this; Saad's signed wording, commit filled in)

Gold (#140): "playable end to end with deterministic fallback, replay instructions and an archived runnable release; final GDD and
Configuration update; Gold recording submitted." The official G4 recording deadline is Monday 14 December 2026, 11:59 p.m. (#215).

> I, Saad Satter (student), request Gold approval from the instructor (Gate Approver) for one identified integrated build: commit
> `2841d2a9f79fac4a93847b04fe07434448648bba` (tag `gold-end-screen`), with the weight hashes and the verification record named for that exact
> commit. I am not asking for approval of any other build.

Named for that exact commit (links only; no new claim):

- Official tag `gold-end-screen`: https://github.com/columbia-university-ai-games/final-saadsatter/releases/tag/gold-end-screen
- Weight hash, TR-3 (the default rival): `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`.
- Verification record: development CI on the Gold candidate change (PR #99 head a02058f), Python 3.11 and 3.12, each 4746 passed, 72 skipped, 49 xfailed:
  https://github.com/SaadSatter/shadow_masque/actions/runs/49436636849 ; the build-identity check in
  https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/RELEASE_ALIGNMENT.md ("Gold candidate: gold-end-screen"); external verification of the Controls panel: P03,
  https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/final/orchestration/PLAYTEST-P03-2026-12-13.md

This request is not an approval and says nothing about the build's readiness. Decision #322, item 13: "The submission deadline is not a
reason to declare an unverified build ready."

## What is not done or not recorded (disclosed with the request)

The packet states that disclosure of what is missing is part of the request. From the packet's section 6.5 (B) and 6.4, and the brief:

- **TR-3 REJECT.** TR-3 failed C1 (146 wins of 256, threshold 148) and C5 (186 time-up draws of 704, cap 71); 7 of 9 criteria passed; no
  threshold changed. It ships by Saad's documented exception (#300). Report:
  https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/docs/final/orchestration/reports/TR3-EVAL.md
- **P03 and external verification:** P03 (2026-12-13), a new external player, played the Controls-panel build. The panel was added after P02's onboarding and dive-kick feedback; Saad's record reports the player used it, had no dive-kick difficulty and beat TR-3 in the first match. P02 and P03 are different players, so the difference is not attributed to the panel alone. Areas other than the panel, dive kick and match completion were checked at session level only; action-by-action reproduction was not recorded (Saad's P03 record, section 5).
- **Held-out (H7) runs:** none (held, #312 C).
- **Repeated or fuller live runs:** none. No paid model call was made; local deterministic and PPO suites only (#312 B deferred).
- **Braintrust replies:** not recorded here. They are Saad's.
- **G4 recording and G5 retrospective:** Saad's; the recording link is not yet available.
- **P02 record:** Saad's complete record (`docs/final/orchestration/PLAYTEST-P02-2026-12-11.md`, completed 2026-12-13) gives the session, consent (Option A), procedure, observations, verbal questionnaire responses, interpretation, triage and release recommendation, with the build commit (`e7a3145`), weights and seed.
- **Playtest log:** version 1.3 on official `main` holds P01, P02 and P03 (sections 3, 7, 8, 11 and 12).
- **External players:** three distinct external players across G2 to G4 (P01, P02, P03); P02 is a friend of the developer.

## Hold conditions (packet section 6.6, quoted verbatim)

Quoted from section 6.6 of `docs/final/orchestration/drafts/G4-SAAD-REVIEW-PACKET.md`. Item 7 was reworded on 2026-12-14 at Saad's direction (#345); the other items are unchanged from the packet at tag `gold`. The only other differences are the `> ` quote prefix and the omitted closing `---` and `## 7` lines.

> ### 6.6 Hold conditions (proposed; you decide which are holds)
>
> Hold Gold, and do not tag or submit, if any of these is true on the commit you would name.
>
> **Technical release blockers**
>
> 1. The graded build is not one named commit that is on the approved route with the full suite run clean on it in a clean worktree, real result line copied (not a clean `main` checkout: local git-ignored playtest traces made the main checkout fail 50 tests on 2026-12-12, STATUS).
> 2. The default rival is stated two ways anywhere in the docs, or TR3-DEFAULT has not passed QA and Gate 2 (it has: #319).
> 3. Any document, the README or the recording says TR-3 "passed" its criteria, or hides the C1 and C5 failures.
> 4. The Gate 2 verdict on the graded build is REJECT, or any hidden-information, seat-isolation or determinism test fails.
> 5. The forced TR-3 failure does not produce exactly one labelled fallback with recovery, or interfaces disagree on `failed_decisions`.
> 6. A claim of paid live evidence, H7 evidence or an unseen-start result appears with no run on record.
>
> **Assignment-evidence gaps**
>
> 7. The origin notes, the T43 Student decisions and the R-C rationale must be signed; #325 records the packet as fully signed (2026-12-13).
> 8. Official `python -m team validate` or `render` reports an error (errors start 2026-12-17; warnings are mandatory G4 items under #215).
> 9. No LOG record exists for the P02 session (build, consent, observations) before its interpretation.
>
> **Time.** After 2026-12-14 23:59 ET there is nothing to hold; before it, a hold means a documented date for resubmission. The deadline is not a reason to waive any item above (#322 item 13).
>
> (Removed from r1: the dive-kick art hold, resolved by #313; "R-C is applied with a backdated commit" is moot, R-C is applied and dated 2026-12-12.)

## Hold conditions 3 and 4: decision #340 (Saad, 2026-12-13)

Decision #340 (`docs/final/orchestration/DECISION-340-G4-PUBLICATION-2026-12-13.md`, section 3, Saad's own words) clarifies holds 3 and 4 above:

> I approve the clarification that the previously disclosed TR3-EVAL REJECT under decision #300 is an accepted exception, not a new Hold condition. Any new or undisclosed release-blocking failure remains a Hold condition.
>
> Preserve the original signed wording and record this clarification as a new dated decision.

The section 6.6 text quoted above is verbatim from the packet at `gold` and is not edited here; the clarification is recorded in this section and in decision #340, dated 2026-12-13. The
TR3-EVAL REJECT (C1 and C5) is disclosed in this request; it is an accepted exception under #300. Hold 9 (a LOG record for P02) is met: the Playtest Log section 11 records P02's build, consent and observations before interpretation. Hold 1 (one named commit with a clean full-suite result) is met for `c19f500` by CI run 49211981243 on that commit.

## Saad's (agents do not write these)

The G4 recording and its link; the three Braintrust replies; posting this request and the discussion post; any decision to move or replace a tag, sync `game/` or push (#339); the G5 retrospective.

## Open points for Saad before posting

1. Whether to post the request in issue #1 (the discussion-post checklist, item 3, asks the same question).
2. Posted by you, before Monday 2026-12-14 23:59 ET (#215).
