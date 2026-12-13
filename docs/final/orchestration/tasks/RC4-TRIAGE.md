# RC4-TRIAGE: root cause of RC4 playtest issues #1/#1a and #2 (tech-lead; Saad 2026-12-08)

INVESTIGATION ONLY. No production or test edits on any branch; scratch experiments outside git.
Branch `task/RC4-TRIAGE` from experiment/scroll `25f7f068d7137f6ef22757a4fc60ebed5f9d15c3`
(the RC4 playtest build). Do not touch `../sm-play-rc4` or servers on 8000, 8765, 8452, 8471–8473.
Consume `docs/final/orchestration/PLAYTEST-RC4-2026-12-08.md` @ main (issue rows are Saad's words).

## Issue 1 / 1a (Human vs Human, online)
Killing sword throw: the picture stops at the wind-up. Saad's requirement: health drops when the
sword visibly hits the rival. Determine with evidence (engine trace ticks, file:line):
(a) on which tick the hit and the heart loss are applied relative to release and flight;
(b) when the duel ends and what the client draws after the final state (online.js / draw.js / server);
(c) classify: display-only, engine timing (rule), or both. Same for local play.py if it differs.

## Issue 2 (Human vs Human, online)
"Dive kick is not a dive kick: flipping motion, stops midway, roundhouse kick." Compare against the
approved dive-kick behaviour and look (PT-DK records, decision #261, RULE_SOURCE_MAP rows,
PT-DK-fix*/qa* reports). Determine: which engine states/frames play in sequence; whether the
flip is interrupted by a separate kick state (rule) or the frames drawn are wrong (art/render).

## For each issue give
Root cause with locators; classification (display / rule / both); minimal fix options; files
and tests affected; RULE_SOURCE_MAP rows needed; whether it changes what a seat observes or
the action set (TR-2, spk4, TR-3 impact; must it land before TR-3?); effort; decisions that
genuinely need Saad. Report `reports/RC4-TRIAGE-tech-lead.md` committed on your branch (the handoff).
