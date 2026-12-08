# PT-6-impl-r2 — apply #270 to PT-6 (Tech Lead, same branch task/PT-6-impl)
Consume: reports/PT-6-impl-tech-lead.md @ bac7ea0. Decisions #268, #270.
1. The 26 failing historical-bot competence tests: keep each test and its bar byte-unchanged in substance; add a skip/marker stating "valid only under the pre-PT-6 spike rules (historical bot, #270, precedent #228)", pinned to the engine commit where they last held. No threshold or assertion edits. Document each id.
2. Ensure every versus-game path that builds the LLM player uses `rules="versus"` (play/server/evaluation runners); frozen midterm default untouched. Test it.
3. Registration gap: `evaluation/controllers.py::make_scripted` must resolve the three `*-spk1` names to the spike-aware bots and must not silently fall back to historical ones; unknown names must error. Authorised write to evaluation/controllers.py for this only; do not change the pinned SPECIALISTS set (#268 keeps historical bots unchanged).
4. Full suite once on a clean committed tree; real line (expect 0 failed). Update VERSUS_REPIN only if pop/versus.py changes.
Append to reports/PT-6-impl-tech-lead.md (r2 section) with consumed line; push.

## Amendment (#271)
- For each of the 26: document why it is incompatible with the revised spike rules, and make it reproducible against its historical engine commit (e.g. a documented command/tool that runs it at that commit; it must still pass there).
- Equivalent competence coverage for the spike-aware bots: one counterpart test per historical competence check, same statistic and procedure. Bars come from the final re-measurement (#270), so commit them now as clearly labelled expected-failure/pending-bar tests, never as passes.
- Report passed, skipped, excluded and xfailed counts separately; exclusions are never passes.
- Bot resolution: explicit name+version; unknown names fail immediately; tests prove a requested `*-spk1` name instantiates that class; resolved bot identity (name, version, module) is written into evaluation artifacts.
