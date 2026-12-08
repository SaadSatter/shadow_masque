# PT-7-p1-qa — Gate 1 on PT-7 part 1 (QA)
Consume: reports/PT-7-p1-impl-tech-lead.md on task/PT-7-p1-impl @ 3c6ebcd (work ddd289c). Decisions #248, #250, #251, #254, #259, #264, #266, #268, #270–#274.
Verify independently:
- Downed rival or guard: no damage, push or re-knockdown; lunge spent; thrown sword harmless; same-frame second knockdown refused (TL choice, R-V12) — flag if it contradicts any decision.
- Disarm: exactly one randrange(4) draw per applied kick/sweep knockdown on a drawn rival; order cancel → roll → drop_sword → knockdown; ~25% over many seeds; no draw for undrawn rivals or spent hits; guaranteed dive-kick disarm gone; deterministic.
- Counter-disarm blocked while down; queued stance change otherwise untouched (#273).
- Window: counter 10 → 9 contact frames.
- spk2: differs from spk1 only in not striking a protected body; locked files, weapon_baseline.py, spike_aware.py, agents/rl/**, TR-2 weights byte-identical to be6afaf; make_scripted resolves spk2; identity in artifacts. Registration edits to agents/modes.py and evaluation/controllers.py are authorised (bot registration only) — confirm they do nothing else; review tests/conftest.py changes.
- Changed assertions: only the 2 direct contradictions plus D4-kind; 4 new history skips keep bars, run at-commit.
- Hidden info: no new observation key or legal-action change; no RNG or roll outcome leaks to a seat ahead of the event.
- Full suite once on clean tree; counts separated.
Commit reports/PT-7-p1-qa.md on gate/PT-7-p1-qa with consumed line; push.
