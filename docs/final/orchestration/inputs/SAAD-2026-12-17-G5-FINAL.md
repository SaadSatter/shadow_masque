# Saad's final clarifications and approvals for G5 (2026-12-17, verbatim)

Recorded by the orchestrator exactly as Saad sent it. Saad's words win over any later summary.

> Yes, regenerate the tracker, finalize the Final Playtest Log using my answers below, and proceed with the independent G5 rubric review.
>
> These are my final factual clarifications, interpretations, and documentation decisions. They supersede earlier uncertainty where explicitly addressed.

## 1. P01 — Initial external playtest

- I confirm that P01 was the participant in room XGJT.
- The five unidentified November 27 telemetry rooms were informal human playtests.
- Do not attribute those rooms to specific participants, establish a distinct participant count, or include their telemetry in formal findings without supporting provenance and consent records.

## 2. P02 — December 11 playtest

- I verbally obtained consent for anonymous observations, telemetry collection, and gameplay recording.
- No gameplay recording was actually saved.
- The reported victory against TR-3 occurred on another device, which explains why it does not appear in the available telemetry.
- I confirm only TLTB-001 as belonging to P02. Do not attribute TLTB-002 to P02.
- The available telemetry is therefore incomplete and does not represent the entire playtest.
- P02's feedback directly motivated the addition of the Controls panel.

Resolve the historical discrepancy concerning the reported victory using my clarification. Distinguish my firsthand observation from the independently verified telemetry. Do not imply that the winning match has been independently verified.

Also resolve the contradiction concerning whether P02 motivated any changes: the Controls panel was a direct response to P02's onboarding and combat-learnability feedback.

The exact historical consent option label does not need to be reconstructed. Record the actual scope of verbal consent as clarified above.

## 3. P03 — Controls panel verification

- P03 played through the online server using Cloudflare.
- Neither gameplay recording nor telemetry was collected.
- Verbal consent was obtained for anonymous observations only.
- P03 was an external participant.
- The exact session start time is not recorded.

Preserve the existing observations and findings, including the limitation that P02 and P03 were different participants and that improvements cannot be attributed solely to the Controls panel.

## 4. P04 — Comparative playtest

- P04 was a new participant.
- I verbally obtained consent for anonymous observations only.
- The modified gold-controls-panel build was played on a local server.
- Additional hardware details are unnecessary. Do not invent missing launch settings or seeds.

Use the same spike-aware baseline caveat as the finalized AAR.

The important distinction is that the baseline incorporated spike-avoidance behavior but could still be pushed onto spikes during combat with a guard. Do not characterize this as a general failure of spike avoidance or as a confirmed defect affecting the P04 matches.

Whether this behavior influenced P04's results cannot be established from the available evidence.

The participant's preference for TR-3 remains valid qualitative feedback. The comparison should not be presented as controlled evidence of learned-agent superiority.

Keep historical evaluation records unchanged. Include the appropriate qualification in the Final Playtest Log, consistent with the finalized AAR.

## 5. Cold G4 Playtest

- The participant played gold-controls-panel, development commit c19f500.
- This was a new, distinct participant.
- Verbal consent was obtained for anonymous observations and telemetry.
- This playtest motivated both the end-of-game screen and the separate tutorial mode.

Additional firsthand observation:

The participant repeatedly pressed Space expecting to jump and kept forgetting that W was the jump key. This demonstrated that providing a Controls panel alone was insufficient for an intuitive cold-start experience.

My interpretation is that the game needed a dedicated tutorial that allowed players to practice its mechanics rather than simply read about them.

Update the observation, finding, decision, implementation, and verification chain to reflect this.

Preserve the existing feedback about the difficulty of returning to the main menu and the recommendation for a separate tutorial.

Do not claim that telemetry was collected merely because the participant consented to it.

## 6. P05 — Final external playtest

### Build and consent

- The GitHub Pages sessions used the latest deployed G5 build associated with development commit 851241a.
- I verbally obtained consent for anonymous observations, telemetry, and gameplay recording.
- Preserve the distinction between the unlogged GitHub Pages sessions and the recorded online-server matches.

### Approved findings and interpretation

The tutorial and improved end-of-game navigation provided a smoother introduction to Shadow Masque. The participant quickly became familiar with the controls through the tutorial and used the ending screen to return to the main menu and explore different gameplay options.

The participant also attempted to place traps, which previous external playtesters had not attempted. This was encouraging because it demonstrated exploration beyond the basic sword-fighting mechanics.

However, the participant struggled to defeat guards and therefore did not experience the disguise mechanic. This demonstrated that understanding the controls does not necessarily translate into mastering combat and the game's more advanced strategic mechanics.

The recorded results were:

- Human vs Human: two wins and one loss.
- Skirmisher baseline: one win and two losses.
- Easy AI (TR-3): zero wins and four losses.

Do not interpret the four Easy AI losses as evidence that the Easy AI itself was too challenging. The participant primarily used that mode to attempt to defeat guards. The difficulty they experienced was associated with guard combat rather than necessarily fighting the learned rival.

The match results remain valid recorded outcomes, but they do not establish a reliable difficulty ranking.

All ten recorded matches reached an ending, and their recorded state hashes were reproduced through replay.

Overall, the playtest provides qualitative support for the tutorial, improved navigation, and expanded opponent selection. It does not establish that the tutorial alone caused improved learning or that the opponents form a consistent difficulty progression.

### Student decision

Retain the tutorial, end-of-game navigation, and expanded opponent selection for G5.

I am satisfied with the current gameplay and do not require additional gameplay changes before submission.

### Future recommendations

I approve the following:

- Introduce additional guidance for defeating guards and obtaining disguises.
- Explore more approachable starting opponents for inexperienced players.
- Investigate whether players progressively explore more advanced mechanics after completing the tutorial.
- Conduct further onboarding and opponent-selection playtests with multiple participants and consistent telemetry collection.

These are future development recommendations, not evidence that TR-3 itself was too difficult during P05.

No additional implementation resulted from P05. The recommendations are deferred to future development.

## 7. Three classmates' Gold builds

I confirm that I personally played all three assigned classmates' Gold builds.

| Game | Configuration | Approximate playtime |
| --- | --- | --- |
| The Ninth Life | Gold | 20 minutes |
| The Last Source | Gold | 25 minutes |
| Gnome Heist | Gold | 10 minutes |

The classmates were assigned through the CourseWorks assignment/discussion.

Preserve the previously verified Gold commit identities and my recorded observations, recommendations, and approval decisions.

My three Braintrust replies are available here if additional information is needed:

https://chatgpt.com/share/6b246402-d470-83ea-99d7-5f0513eca92c

Use this as supplementary evidence if accessible. Do not invent additional observations, timestamps, or configuration details if it cannot be accessed.

## 8. Showcase feedback

- The three supplied comments constitute all the showcase feedback I received.
- SF-1 played a version without the tutorial.
- SF-2 and SF-3 played versions that included the tutorial.
- Exact commit identities and additional posting timestamps are not supplied.
- All three showcase recommendations are deferred to future work.

Preserve the existing anonymous comments, observations, recommendations, and my disposition.

Do not infer exact build commits solely from whether the tutorial was available.

## 9. My post-Gold verification

I confirm the following firsthand verification:

- I personally played Default after the spike-death fix.
- I personally played Hunter, Skirmisher, and Disarmer on the hosted page.
- I personally played Easy, Average, and Aggressive on the hosted page.
- I personally verified the deployed GitHub Pages version after WEB-PARITY.

These are additional confirmations of my human verification and supplement the existing local-server and automated QA evidence.

Do not invent dates, commit identities, match results, or additional observations for these sessions.

The RC3 playtest identifying PT-4 through PT-7 occurred on December 9.

Record December 9 as my confirmed playtest date. If earlier issue creation dates or decision records remain chronologically inconsistent, preserve the distinction rather than rewriting historical records or implying that the discrepancy has been independently resolved.

## 10. Hypotheses

The questions I provided for P02 through P05 are the hypotheses or test questions for their respective playtests. They are not newly formulated retrospective research questions.

They were communicated to you on December 17, but they represent what I intended to investigate during each session.

Update the wording accordingly.

Distinguish between:

- The original frozen November 27 hypotheses.
- The session-specific hypotheses and test questions.
- The date on which I supplied their wording for documentation.

Do not claim that the session-specific hypotheses were committed before their respective sessions unless there is evidence of that.

Map them to the original H1–H3 or M1–M3 hypotheses where substantively justified, but do not force a mapping.

## 11. Consent and historical records

- Keep the existing verbal consent entries, updated with the clarified scope where supplied.
- No additional written consent forms are required from me for this documentation revision.
- Do not represent verbal consent as a signed or contemporaneous written consent record.
- Preserve LOG.md v1.4 unchanged as a historical record.
- FINAL_PLAYTEST_LOG.md is the authoritative G5 playtest deliverable.
- Do not rewrite historical observations, telemetry, or QA evidence.

Omit unnecessary unresolved historical details from the main narrative.

Where a missing detail is explicitly required by the rubric or materially affects interpretation, identify it as not recorded and bring it to my attention.

Do not retain a lengthy list of optional questions merely because historical information was not collected.

## 12. Finalize the Playtest Log

I approve the Final Playtest Log subject to these corrections and the independent rubric review.

Please:

- Incorporate all the corrections above.
- Remove resolved pending-Saad markers.
- Consolidate remaining material limitations into a concise section.
- Remove obsolete draft language once the corrections and independent review are complete and no substantive issue remains.
- Verify all evidence links.
- Ensure consistency with the finalized AAR, particularly the P04 caveat and the distinction between telemetry extraction and my interpretation.
- Ensure observations appear before interpretations.
- Preserve the observation-to-finding-to-decision-to-implementation-to-verification chains.
- Distinguish human verification from automated testing.
- Do not invent evidence or strengthen claims beyond what the records and my clarifications support.

## 13. Regenerate the tracker

I authorize regeneration of the production tracker.

- Retrieve GitHub information read-only.
- Preserve the existing name redaction.
- Include today's PRs, review-log rows, decisions, and relevant closure activity.
- Verify that the regenerated tracker accurately reflects the current repository state.
- Do not modify GitHub issue or PR titles.

## 14. Independent final rubric review

After completing the corrections and regenerating the tracker, have a fresh, independent Requirements Auditor assess the entire G5 submission against the exact rubric:

| Criterion | Maximum points |
| --- | ---: |
| Working game | 10 |
| Integrated agents | 10 |
| AAR: specific events and causes | 10 |
| Agent team and retained decisions | 10 |
| Final Playtest Log | 10 |
| Total | 50 |

Use the official rating levels of 10, 7.5, 5, 2.5, and 0.

For each criterion, provide:

- Proposed score.
- Evidence supporting that score.
- Exact repository links.
- Any potential deductions.
- Whether the remaining gaps are substantive, minor, or merely optional historical details.

The auditor must distinguish completed deliverables from planned publication and approval steps. Do not award credit for an artifact or approval that does not yet exist.

After the independent review, perform your own final orchestration check.

## 15. Release readiness and approval checkpoint

Before proceeding with publication, confirm:

- The original Gold tags and artifacts remain unchanged.
- The intended G5 game-code commit is 851241a, unless an outstanding release-scope decision changes that.
- Any outstanding gameplay PR, including SWEEP-FACE, is explicitly included or deferred.
- The final release directly contains or links to the finalized AAR and Final Playtest Log.
- If the game-code tag predates the closure documentation, use immutable links to the final documentation commits in the official course repository or include the documents as release assets.
- Archive verification, replay instructions, CI evidence, and deterministic fallback evidence are complete.
- The corrective-release approval requirements are addressed through the official Gate decisions issue.
- The proposed submission URL points to the release in the official course repository.

Return a consolidated final report containing:

1. Final Playtest Log corrections and commit.
2. Regenerated tracker status.
3. Independent rubric assessment out of 50.
4. Your final assessment.
5. Any remaining substantive blockers or required questions.
6. Exact proposed release commits and publication plan.
7. The remaining approvals I need to provide.

Do not introduce new gameplay changes, modify the finalized AAR unnecessarily, merge closure PRs, create tags, publish releases, or post the Gate decisions comment without my approval.

The submission deadline is Friday, December 18, at 7:00 p.m. Prioritize completing the required deliverables rather than reconstructing unnecessary historical details.

## Orchestrator note (not Saad's words)

The ChatGPT share link in section 7 was fetched on 2026-12-17 and returned only an empty shell ("Check out this chat"), with no reply text. Per section 7 it is not used as evidence, and nothing is inferred from it.
