# Student playtest findings, 2026-12-05 (Saad, personal playtest vs TR-2, experiment/scroll c604be6)

Section 1 is Saad's words, unchanged. Technical interpretation goes only in section 2 and in worker reports. Decision: #226.

## 1. Saad's observations (verbatim)

**PT-1 — Side-scrolling visibility and movement continuity.** "Although the game is supposed to be a continuous side-scroller, when I am stationary, it feels as though the game treats my current room as an isolated map. When the rival jumps into or out of the visible area, they appear or disappear suddenly rather than visibly jumping into or out of view." "The intended experience is a continuous side-scrolling world, including when the player is stationary." "Preserve the existing limited-information stealth mechanics. Do not solve this by exposing hidden opponent positions or granting the AI additional information."

**PT-2 — Jumping over an opponent during combat.** "When I attempt to jump over the rival, the rival strikes me midway through the jump, and I appear back in front of them. This prevents me from successfully jumping over the opponent." "A correctly timed jump should provide a meaningful opportunity to evade an attack and cross over an opponent." "Do not introduce unconditional jump invulnerability. Legitimate airborne hits should remain possible where attack geometry and timing justify them."

**PT-3 — Opponent health HUD (student-requested, playtest-driven feature).** "Display the opponent's remaining health at the bottom of the screen." Three heart icons consistent with the player's display; clearly distinguished from the player's; updates immediately on damage; visible regardless of location, disguise or visibility; "Do not reveal the opponent's location, disguise status or other hidden information."; fixed to the screen; desktop, browser and online; both seats; AI, scripted baseline and human-versus-human; resets on restart or rematch.

## 2. Technical interpretation (agents; not Saad's)

Pending: tasks PT-1, PT-2, PT-3 (briefs in `tasks/`). Status rows below are updated by the orchestrator.

| Id | Kind | Task | Status |
| --- | --- | --- | --- |
| PT-1 | finding → design (sight rule R-V43) | tasks/PT-1.md, PT-1-fix.md | root cause confirmed by QA (5e7be78); Saad chose O1+O4 render-only (#228); fix in progress |
| PT-2 | finding → design (R-V22) | tasks/PT-2.md, PT-2-fix.md | root cause confirmed by QA (c8dddc7); Saad chose B from frame 7, running flips same, parry kept (#228, #229); fix in progress; ML impact + Gate 2 required |
| PT-3 | feature | tasks/PT-3.md | boundary change approved (#227); building |

H7 freeze blocked until PT-1 and PT-2 are resolved or accepted by Saad (#226).

## 3. Second personal playtest, 2026-12-06 (Saad, verbatim; candidate b3f84ac) — PT-1 not visually accepted

"I reject PT-1's current visual design following my second personal playtest."
"Although the rival now moves more fluidly across the visibility boundary, the shaded region effectively reduces my playable field of vision. When standing near a wall, a substantial portion of the screen becomes unusable for observing opponents."
"This is not the intended side-scrolling experience."
Evidence note: Saad refers to a screenshot; it was not attached to the message received by the orchestrator (2026-12-06). To be added when supplied.

Status: PT-1 (#228/#231 render-only) did not satisfy student visual acceptance. Revision PT-1R (#240) in assessment.
