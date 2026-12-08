# PT-7-p1-qa2 — follow-up QA on spk3, disguise case, replay note (QA)
Consume: reports/PT-7-p1-impl-tech-lead.md (r2) on task/PT-7-p1-impl @ dab7c21. Decisions #275, #276.
Verify independently:
- spk2 byte-identical to 3c6ebcd (incl. the intermediate commits that were reverted); spk3 = spk2 + only the hold-back; HOLD_FRAMES justification from engine timing; registration and identity.
- Generalisation beyond V7-2: rerun tools/pt7_spk_survey yourself across all dev starts, both seats; check 150 bound, engagement, repeated knockdowns, time-limit draws; scrutinise the 138/137-sweep stand-in runs with no hits (meaningful engagement?) and the 55 no-strike runs.
- Disguised+drawn reachability (pickup while disguised) — confirm the reproduction; confirm no engine change was made; note R-V21 gap.
- Replay note present; no historical evidence regenerated (git diff of evidence dirs empty).
- Edited spk2 test: the one-token change is legitimate.
- Full suite once on clean tree; counts separated.
Commit reports/PT-7-p1-qa2.md on gate/PT-7-p1-qa2 with consumed line; push.
