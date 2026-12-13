# PT-5-impl-qa — Gate 1 on the PT-5 gate-cut fix (QA)

Consume: reports/PT-5-impl-bug-fix.md on fix/PT-5-impl @ ae9aa15 (engine 9f13b87). Decisions #249 PT-5(a), #264.6, #266 D4, #267.
Verify:
- Gate cut for run, careful step, flip, standing climb, incl. one-frame bar; spent-in-place case; no damage; determinism.
- Gaps the fix report names: hang climbs and hit pushes/recoil (`Duel._push`) through a barring gate — probe whether a rival can still pass a closed gate by those routes; report as findings, do not fix.
- Hidden info: no new observation field leaks gate timing.
- Every changed assertion (M3 goldens, VERSUS_REPIN) is only the D4-approved kind, old values kept.
- Explain the skip count change 34 → 35.
- Frozen midterm tests untouched. Full suite once, one pytest at a time; real result lines.
Write tests only; commit reports/PT-5-impl-qa.md on gate/PT-5-impl-qa with a consumed line; push.
