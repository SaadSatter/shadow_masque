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

| Item | Value |
| --- | --- |
| Gold candidate commit (development repository) | `eb997e601fb676e5cc77caccb87e4e5129586c1c`, tag `gold` |
| Development release | https://github.com/SaadSatter/shadow_masque/releases/tag/gold (`game.zip`, `SHA256SUMS`, source archive) |
| Official repository merge commit | `f5c2cc064372c4e64ae502b97bb06498396e8bf8` (PR #7, https://github.com/columbia-university-ai-games/final-saadsatter/pull/7) |
| Official tag | https://github.com/columbia-university-ai-games/final-saadsatter/releases/tag/gold (tag page; no official GitHub release object) |
| Identity check | ALIGNED at the official tag `gold`: official `game/` there is byte-identical to the Gold candidate commit. Official `main` after the documentation PR differs from `gold` only in allowlisted documentation files (`RELEASE_ALIGNMENT.md`, three-part identity section); runtime, assets, weights, results and the build are unchanged |
| `game.zip` SHA-256 | `c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67` |
| Source archive SHA-256 | `0a50ce3cf6cb4946b8a7d6168784ec31fd721c44be7ebee3a8808670e0756cba` |
| TR-3 rival weights SHA-256 | `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab` |
| Development CI (release PR #83, Python 3.11 and 3.12) | 4745 passed, 72 skipped, 49 xfailed: https://github.com/SaadSatter/shadow_masque/actions/runs/49090498296 |
| Development CI (Gold commit, push on eb997e6) | 4745 passed, 72 skipped, 49 xfailed on Python 3.11 and 3.12: https://github.com/SaadSatter/shadow_masque/actions/runs/49094967543 |
| Official CI (PR #7) | passed: https://github.com/columbia-university-ai-games/final-saadsatter/actions/runs/49096167836 |
| Official CI (push to `main`, f5c2cc0) | passed: https://github.com/columbia-university-ai-games/final-saadsatter/actions/runs/49096658737 |
| Public game | https://saadsatter.github.io/shadow_masque/ |

## Request text (post this; Saad's signed wording, commit filled in)

Gold (#140): "playable end to end with deterministic fallback, replay instructions and an archived runnable release; final GDD and
Configuration update; Gold recording submitted." The official G4 recording deadline is Monday 14 December 2026, 11:59 p.m. (#215).

> I, Saad Satter (student), request Gold approval from the instructor (Gate Approver) for one identified integrated build: commit
> `eb997e601fb676e5cc77caccb87e4e5129586c1c` (tag `gold`), with the weight hashes and the verification record named for that exact
> commit. I am not asking for approval of any other build.

Named for that exact commit (links only; no new claim):

- Official tag `gold` (merge commit `f5c2cc064372c4e64ae502b97bb06498396e8bf8`): https://github.com/columbia-university-ai-games/final-saadsatter/releases/tag/gold
- Weight hash, TR-3 (the default rival): `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`.
- Verification record: development CI on the Gold commit itself, push event on `eb997e6`, Python 3.11 and 3.12, each 4745 passed, 72 skipped, 49 xfailed:
  https://github.com/SaadSatter/shadow_masque/actions/runs/49094967543 ; the two CI runs in the table above, the build-identity check in
  https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/docs/final/RELEASE_ALIGNMENT.md, and the integrated-release report
  https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/docs/final/orchestration/reports/G4-RC-tech-lead.md
  (that report's verification ran on code commit `374d9111915f3552ceabe3966071fffc235840b7`, an earlier commit than the Gold candidate; see
  open point 1).

This request is not an approval and says nothing about the build's readiness. Decision #322, item 13: "The submission deadline is not a
reason to declare an unverified build ready."

## What is not done or not recorded (disclosed with the request)

The packet states that disclosure of what is missing is part of the request. From the packet's section 6.5 (B) and 6.4, and the brief:

- **TR-3 REJECT.** TR-3 failed C1 (146 wins of 256, threshold 148) and C5 (186 time-up draws of 704, cap 71); 7 of 9 criteria passed; no
  threshold changed. It ships by Saad's documented exception (#300). Report:
  https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/docs/final/orchestration/reports/TR3-EVAL.md
- **P03:** not done. No P03 session is on record, and nothing here claims one.
- **External fix verification:** none. P02 gave qualitative release-playtest evidence only; his record says no fix was requested from it, so
  there is no externally verified fix. No verification session was run.
- **Held-out (H7) runs:** none (held, #312 C).
- **Repeated or fuller live runs:** none. No paid model call was made; local deterministic and PPO suites only (#312 B deferred).
- **Braintrust replies:** not recorded here. They are Saad's.
- **G4 recording and G5 retrospective:** Saad's; the recording link is not yet available.
- **P02 particulars:** the launch record gives the build commit (`e7a3145`), weights, seed and server build, but no telemetry file is tied to P02; questionnaire, round counts, consent option and session times are not recorded (`P02-LAUNCH-RECORD.md`, "Not recorded").
- **Playtest log:** `LOG.md` at tag `gold`, in both repositories, has no P02 row. The P02 section (log version 1.1, from Saad's signed record and the launch record) is added by the documentation PRs of task G4-PUB (decision #341), which Saad has not yet merged; once merged it is on development and official `main`, not inside either frozen tag. P02's record is at the links in the discussion post (item 7).
- **External players:** two distinct external players across G2 to G4 (P01, P02); P02 is a friend of the developer. Whether that suffices is Saad's call.

## Hold conditions (packet section 6.6, quoted verbatim)

Quoted from `docs/final/orchestration/drafts/G4-SAAD-REVIEW-PACKET.md` at tag `gold`, the section from `### 6.6` up to the line before `---`. Check: `git show gold:docs/final/orchestration/drafts/G4-SAAD-REVIEW-PACKET.md | sed -n '/^### 6.6/,/^### 7/p'`. The only differences from that output are the `> ` quote prefix and the omitted closing `---` and `## 7` lines.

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
> 7. The origin notes, the T43 Student decisions and the R-C rationale were unsigned when drafted; #325 records the packet as fully signed (2026-12-13).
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
TR3-EVAL REJECT (C1 and C5) is disclosed in this request; it is an accepted exception under #300. The disclosure of the P02 gap in the Playtest Log (hold 9) is the list item "Playtest log" in the section above, and it changes when the official documentation PR is merged.

## Saad's (agents do not write these)

The G4 recording and its link; the T18 handoff Student decision in the official `agent-team/handoffs/2026-11-24-qa-eval-to-tech-T18.md`; the weekly PPP for the weeks of Nov 29 to Dec 13; the three Braintrust replies; posting this request and the discussion post; any decision to move or replace a tag, sync `game/` or push (#339); the G5 retrospective.

## Open points for Saad before posting

1. **Which record names "that exact commit".** The integrated verification in the G4-RC report ran on `374d911`, not on the Gold commit
   `eb997e6`. The Gold commit's own evidence in this draft is the development CI run on `eb997e6` itself (run 49094967543, push event), the
   development CI on PR #83, the official CI (PR #7) and the ALIGNED identity check. Decide whether that is enough for "the verification record named for that exact commit", or add the record you want named. This draft
   does not claim a clean-worktree full-suite run on `eb997e6` beyond those CI runs. The decision stays Saad's.
2. Items 1 and 4 to 6 above are not re-verified by this draft. Tick them yourself or hold.
3. Whether to post the request in issue #1 at all (the discussion-post checklist, item 3, asks the same question).
4. Posted by you, before Monday 2026-12-14 23:59 ET (#215).
