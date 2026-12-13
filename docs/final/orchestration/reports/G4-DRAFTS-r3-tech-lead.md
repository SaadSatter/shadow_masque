---
handoff_id: HO-G4-DRAFTS-r3-tech-lead
task_id: G4-DRAFTS-r3
date: 2026-12-13
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/G4-DRAFTS-r3.md@502c68a
source_branch: release/G4-drafts-r3
source_commit: 9cdc6ea
reviewed_commit: n/a
verdict: n/a
scope: apply Saad's sign-off corrections (#324), documentation only
next_action: QA checks the six items; Saad signs or edits the proposed T4 sentence
student_decision_required: yes
---

# G4-DRAFTS-r3: tech-lead report

Status: done. Base `gate/G4-DRAFTS-r2-qa` cd725e1. No full suite run (#324); targeted tests only.

## Work completed
1. Packet top: "Signed by Saad Satter, 2026-12-13 (decision #324): T1, T2, T3, P02 observations and interpretation." T4 stated as NOT signed; sign-off table annotated.
2. T4 proposal in packet 6.3a, old and new sentence side by side, marked "PROPOSED — awaits Saad's signature", with figures per item from f511ea5. `SAAD-TEXTS-2026-12-12.md` untouched (not on this branch).
3. F1: `drafts/official/external-agents.md` now names `handoffs/2026-12-12-student-to-bi.md` and `external-agents/2026-12-12-student-to-bug-fix.md`. Validate and render re-run in the read-only scratch clone (official 939a445, push disabled): `agents=3 origin_notes=1`, exit 0, no warnings; render exit 0. Patch and output regenerated.
4. F2: #306 quotation kept; added "TR-2 remains a selectable alternative policy; WAIT is the deterministic failed-decision fallback (#322, #324)." directly after it (packet 6.2 C).
5. Every "Linked records" block (packet 2.1, 2.2; both official origin notes) now begins "Agent-prepared supporting evidence (accepted #324); not a student statement."
6. `docs/final/playtest/P02-LAUNCH-RECORD.md`: "Verified from launch records" (build commit e7a3145a1ced..., weights sha 7723bcee...7ab, seed 0, 3,600 frames, file names, SHA-256 of the four telemetry files and the server log, reproduction commands) and "Not recorded". The two telemetry duels are not attributed to P02. No identity, no images, tunnel log not hashed or quoted. The full launch command is the #301 one and is labelled as recorded plan, not proof.

## Proposed T4 (PROPOSED — awaits Saad's signature), in full
Only the first sentence of paragraph 3 changes. Old: "Despite these limitations, I chose TR-3 because its improvements in combat and environmental interactions better supported the gameplay experience I wanted to deliver."

> I selected TR-3 as the default AI rival through an explicitly documented exception to the frozen evaluation criteria.
>
> TR-3 passed seven of nine criteria but failed C1, achieving 146 wins against the required 148, and C5, producing 186 time-up draws against the permitted 71. I retained the original thresholds and recorded the evaluation verdict as REJECT.
>
> Despite these limitations, I chose TR-3 because, against TR-2 on the same frozen development evaluation, it improved win rate, sword combat, spike avoidance and guard interactions, which better supported the gameplay experience I wanted to deliver. The external P02 playtest also provided qualitative evidence that the rival was challenging but beatable, and that its defensive behavior encouraged strategic adaptation.
>
> Excessive avoidance remains a known balance limitation. TR-2 remains available as an alternative rival, while the deterministic WAIT fallback handles failed decisions.
>
> My decision prioritizes the overall player experience rather than claiming that TR-3 satisfied every quantitative acceptance criterion. The available evaluation evidence is limited to development scenarios, and I make no claims about held-out performance.

Evidence (gate/TR3-EVAL f511ea5, greedy, TR-3 against TR-2 control, development starts):
- Win rate: 457 against 343 wins of 704; C1 146 against 116 of 256 (still below 148); C2 311 against 227 of 448; losses 61 against 323.
- Sword combat: C4 54 against 27 (weapon-spk4) and 42 against 25 (weapon-spk2), of 64.
- Spike avoidance: C3 0 against 128 deaths of 704 (sampled 178 against 1,530 of 7,040).
- Guard interactions: C9 learner-attributed guard-sweep loop games 4 against 12 (greedy) and 26 against 124 (sampled). Supports the item only narrowly (fewer loops, not a measured gain against guards); flagged in the packet, and Saad may drop "and guard interactions".
- Dropped: "combat" and "environmental interactions" as general phrases.

## Paths
Packet `drafts/G4-SAAD-REVIEW-PACKET.md`; `drafts/official/{external-agents.md,2026-12-1X-student-to-bi.md,2026-12-1X-student-to-bug-fix.md,official-r2-from-939a445.patch,VALIDATE-RENDER-OUTPUT.txt}`; `docs/final/playtest/P02-LAUNCH-RECORD.md`; this report.

## Tests run
```
uv run --frozen pytest -q tests/test_g4_drafts_r2_qa.py tests/test_staged_image_check.py
27 passed in 9.23s
```
Full suite deliberately not run (#324).

## Findings
None known. Judgement calls: the guard-interactions evidence is thin (above); the launch record's reproduction command is the #301-recorded one, not a typed-command record.

## Known limitations
Nothing pushed to the official repository, merged or tagged. The packet's other drafted sections remain unsigned.

## Requested next action
Commit to review: 9cdc6ea on release/G4-drafts-r3. QA checks the six items; Saad signs, edits or strikes the proposed T4 sentence.
What changed: documentation only. How to check it: read packet top, 6.2 C, 6.3a; `git diff cd725e1..HEAD --stat`; the two test files above.
What I am unsure about: guard-interactions wording.
Touches the knowledge boundary or AI seat: no (Gate 2 does not apply).

## Student decision required
Signature or edits on the proposed T4 sentence. Not answered here.
