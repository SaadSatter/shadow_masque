# PT-7-pickup — picking up a sword breaks the disguise (Tech Lead)
Decision #277 (+ R-V21, #276). Base: task/PT-7-p1-impl @ dab7c21. Branch task/PT-7-pickup (separate follow-up; do not push to task/PT-7-p1-impl).
- Failing test first: a disguised rival picking up a sword (the `_pickup` draw) loses the disguise exactly as drawing does under R-V21 (same timing, same effects, same observation consequences for both seats).
- Engine change minimal in pop/versus.py `_pickup` (reuse the existing draw-breaks-disguise path; no new mechanic). The disarm roll on a drawn rival stays (#277).
- Update tests/test_pt7_p1_disguised_drawn.py: the strict "no roll" xfail is replaced by a test recording #277 (roll applies); the reachability test is updated to the new reachable states. Document each changed assertion.
- RULE_SOURCE_MAP: amend R-V21 / R-V-PT7d. VERSUS_REPIN re-pin with history.
- Hidden info: disguise break is visible to the other seat only as R-V21 already allows.
- Full suite once on clean tree; counts separated.
Commit reports/PT-7-pickup-tech-lead.md with consumed line; push.
