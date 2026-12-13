# PT-7-p2-impl — guard combat (Tech Lead)
Decisions #251, #254, #259, #264.1/.3/.5/.6, #266 D4, #267, #268, #270–#278, #280 (TR-3 trains after this lands).
Plan: reports/PT-7-p2-prep-tech-lead.md on task/PT-7-p2-prep @ 3de5b83 (spec), amended by #278: recovery = the 12 invulnerable frames; a knockdown from behind also turns the guard; a stuck guard adopts its current cell as its post; walk-back applies to hit pushes only (chase wander unchanged); no hurt cue (no new observation field); evaluation gets no access to hearts.
Base: origin/experiment/scroll @ 8babd41. Branch task/PT-7-p2-impl. Never squash/rebase.
- Guards 2 hearts in a private field never in Guard.snapshot, traces or observations (test it). Standing hit: 1 heart, turn to attacker, push one cell away if free, 12 invulnerable frames; last heart downs. Knockdown protection, non-disarmable, rig/loose-floor falls, spike immunity, springing spikes unchanged. Guard pushes onto spikes kill rivals (test only).
- Failing tests first. Change only the 3 direct contradictions; D4-kind (VERSUS_REPIN re-pin with history, M3 goldens, outcome hashes, old values kept); historical-bot failures → history skips (#270). Report counts separately. RULE_SOURCE_MAP rows (placeholders). Full suite once with `uv run --all-extras` on a clean tree.
- Note the pickup change (PR #76) is not on this base; expect a VERSUS_REPIN merge at integration.
No retraining, H7 or --live. Commit reports/PT-7-p2-impl-tech-lead.md with consumed line; push.
