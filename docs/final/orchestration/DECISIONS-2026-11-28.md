# Decisions 2026-11-28

## Tracker and plan refresh (orchestrator session after Saad's restart)

Saad's request (pasted, his whole message), quoted verbatim:

> I have completed the G2/G3 recording and am preparing the discussion post.
>
> I noticed that the official repository's TRACKER.md still has an empty weekly PPP, outdated task statuses and incomplete planning through Gold.
>
> Please prepare a targeted documentation refresh covering:
>
> - Current task statuses and evidence links.
> - Tasks through Alpha, Beta and Gold, with owner role, acceptance criteria, due date, dependencies and PR or test links.
> - A draft weekly PPP based on this week's actual progress, plans and problems, for my approval.
> - An updated Risk Register reflecting the external playtest, completed official migration, green development CI, queued official CI and PPO evaluation limitations.
> - The Final G3 production plan aligned with my approved scope lock and milestone acceptance checks.
> - Removal of outdated README statements describing the coverage map as undecided.
>
> Do not change gameplay. Show me the proposed PPP and any new production decisions for approval. Have QA verify the documentation refresh before updating the official repository.

| # | Question (short) | Saad's answer (verbatim choice) | Orchestrator's reading and effect |
|---|---|---|---|
| 139 | Tracker, PPP, risk register, Final G3 plan, README refresh | the request above | Task T35 (tech-lead → qa → Gate 3 → Saad approves the PPP and any new production decision → PR here → official refresh) |
| 140 | Approve slide 7's Alpha/Beta/Gold checks (quoted in the question: Alpha Wed Dec 2: dev CI green on main; all three modes launch from the menu; a full 5-minute duel vs the AI ends with 0 aborted; the combat-balance question has a test plan. Beta Fri Dec 4: second external player, post-Alpha playtest, logged before interpretation; findings triaged, each approved fix verified by test or trace; fuller live suite within the approved budget. Gold Sat Dec 5: playable end to end with deterministic fallback, replay instructions and an archived runnable release; final GDD and Configuration update; Gold recording submitted) | "Approve as on slide 7" | These are the approved milestone acceptance checks, verbatim |
