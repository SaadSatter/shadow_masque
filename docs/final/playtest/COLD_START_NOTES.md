# Cold Start Notes

**Published by:** Saad Satter, 2026-12-14

## Session

| Item | Value |
| --- | --- |
| Playtester | Cold G4 Playtest |
| Kind of session | Cold start: Cold G4 Playtest started playing with no introduction to the game beforehand |
| Build | A build from before the end-of-duel popup, so earlier than `gold-end-screen` (exact build not recorded) |
| Date | 2026-12-14 |
| Recording, questionnaire, telemetry | None recorded for this session |

## Saad's account

> "I had a playtester, Cold G4 Playtest, where he cold started and tried playing the game. 2 recommendations, 1. is the end screen to easily go back. 2. He recommended a separate tutorial because there are many differnt mechanics. Its fine for a slow start, but not a quick cold start. The first one I finished and added into the gold release, but the second will be a bug addition I will try to add before the G5 date."

Saad's clarification of "bug addition": "I mean like as a bug fix or polish before G5".

## Recommendations

| # | Cold G4 Playtest's recommendation | Status |
| --- | --- | --- |
| 1 | An end screen that makes it easy to go back | **Done.** In the Gold candidate `gold-end-screen` (development commit `2841d2a`, PR #99, web build `37566ffd`): when a duel ends, a popup shows You Won, You Lost or Draw, with equal-size **Rematch** and **Main menu** buttons, on the online and hosted pages. Record: [`../RELEASE_ALIGNMENT.md`](../RELEASE_ALIGNMENT.md), "Gold candidate: gold-end-screen". |
| 2 | A separate tutorial, because the game has many different mechanics. The current onboarding works for a slow start but not for a quick cold start. | **Open.** Not in the Gold candidate. Saad plans to add it as a bug fix or polish before G5. |

## Scope

These are Saad's notes of one informal session. They are not a P-numbered playtest record under [`PROTOCOL.md`](PROTOCOL.md) and make no claim beyond the two recommendations above.
