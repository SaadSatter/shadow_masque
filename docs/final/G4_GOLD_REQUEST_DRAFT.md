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
| Identity check | ALIGNED: official `game/` is byte-identical to the Gold candidate commit |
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
- **Playtest log:** `LOG.md` at tag `gold`, in both repositories, has no P02 row. The P02 section (log version 1.1, from Saad's signed record and the launch record) is prepared on the local development branch `docs/G4-FINAL-FIX` and is not in either tag or in the official repository. P02's record is at the links in the discussion post (item 6).
- **External players:** two distinct external players across G2 to G4 (P01, P02); P02 is a friend of the developer. Whether that suffices is Saad's call.

## Hold conditions (packet section 6.6, as written; Saad decides which are holds)

Hold Gold, and do not submit, if any of these is true on the commit named above.

Technical release blockers:

1. The graded build is not one named commit on the approved route with the full suite run clean on it in a clean worktree, real result line copied.
2. The default rival is stated two ways anywhere in the docs.
3. Any document, the README or the recording says TR-3 "passed" its criteria, or hides the C1 and C5 failures.
4. The Gate 2 verdict on the graded build is REJECT, or any hidden-information, seat-isolation or determinism test fails.
5. The forced TR-3 failure does not produce exactly one labelled fallback with recovery, or interfaces disagree on `failed_decisions`.
6. A claim of paid live evidence, H7 evidence or an unseen-start result appears with no run on record.

Assignment-evidence gaps:

7. The origin notes, the T43 Student decisions and the R-C rationale were unsigned when drafted; #325 records the packet as fully signed (2026-12-13).
8. Official `python -m team validate` or `render` reports an error (errors start 2026-12-17; warnings are mandatory G4 items under #215).
9. No LOG record exists for the P02 session (build, consent, observations) before its interpretation.

Time: after 2026-12-14 23:59 ET there is nothing to hold; before it, a hold means a documented date for resubmission. The deadline is not a
reason to waive any item above (#322 item 13).

## Proposed hold-condition clarifications (for Saad's decision; his signed text above is unchanged)

Source: G4-FINAL-AUDIT report, "Signed review packet and Gold request (check 6)". These are wording proposals only. None is applied to 6.6.

| Hold | Fact at `gold` | Proposed clarification |
| --- | --- | --- |
| 1 | A named commit exists (`eb997e6`). Full suite on that exact commit: development CI push run 49094967543 (4745 passed, 72 skipped, 49 xfailed on 3.11 and 3.12). No local clean-worktree run exists on `eb997e6` itself. Chain of evidence: 374d911 (identity record) to 40f5560 (#327 local run, 4745 passed) to 02b58ac (RC) to b162b76 (PR #83 head) to eb997e6 (Gold) | "...with the full suite run clean on it, in CI on that commit or in a clean worktree, real result line copied." State the chain in the request. |
| 2 | Current descriptions agree (TR-3 default, TR-2 selectable alternative policy, `WAIT` the fallback). Older dated entries say TR-2 | "...stated two ways in any current description (dated entries marked superseded are history)." The supersession markers are applied in G4-FINAL-FIX. |
| 3 | Not triggered: no document calls TR-3 passed; C1 and C5 are stated | None. |
| 4 | The TR3-EVAL Gate 2 verdict on the policy's frozen criteria is REJECT (disclosed, shipped by exception #300). Gate 2 on the integrated build (TR3-DEFAULT, G4-RC) passed with notes | "The Gate 2 verdict on the integrated build is REJECT, or any hidden-information, seat-isolation or determinism test fails. The disclosed TR3-EVAL REJECT of the TR-3 policy (C1 and C5), shipped under exception #300, is not a hold. A new or undisclosed release-blocking failure is a hold." |
| 5 | Seven-test command, `8 passed` per the release note; FB-COUNT-c1 closed (#320, #321). Not re-run by the auditor | None. Saad ticks it. |
| 6 | Not triggered | None. |
| 7 | #324 and #325 record the packet as signed 2026-12-13 | "Met: signed 2026-12-13 (#324, #325)." |
| 8 | Official CI "Validate your agent team" and "Render your agent team" steps succeeded on runs 49096167836 and 49096658737 | None. |
| 9 | True at tag `gold`: the LOG has no P02 row. **Status after G4-FINAL-FIX:** P02 is in `LOG.md` v1.1 on the local branch `docs/G4-FINAL-FIX`; hold 9 is met only if that version is published (a later approved sync) or the request discloses the gap, as the "What is not done" list above now does | Do not edit 6.9. |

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
