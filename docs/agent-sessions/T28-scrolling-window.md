# T28 session (tech-lead worker)

Base `43784bb` (gameplay `main`), branch `task/T28`. Brief `tasks/T28.md@a46dab4`
(dispatch note 2026-11-29), decisions #108 to #111, #152, #153. Input:
`reports/T27-tech-lead.md@7bca2b0`, option (b).

Scrolling 10 x 3 view window over the six joined rooms, built engine-first:

- Tests first (`tests/test_t28_window.py`, committed failing at `0b5c242`), then
  `pop/window.py` (rooms placed on one 30 x 6 grid by following their links; `View`
  is the window; one predicate), `Duel.sees` in `pop/versus.py`, window-relative
  `pop/observation.py`, `observe`, `_motion_view`, `rig_target`, `Rival.blocks`,
  `_can_vault`, `_nearest_free`, `claims`.
- Display: `Scroller` / `shift_draws` in `render/draw_list.py` (the web bundle's
  fixed module list in `tools/web/build.py` is outside this task's writes, so the
  code lives in a module that is already packed), `play.py` and `web/bridge.py`.
- Baseline: `agents/macros.py` SEARCH explores by what the window has shown
  (`view` origin) instead of by room label. It still wins from a default start
  against a still rival; it loses more guard fights than before (see the report).
- Rule rows R-V37 to R-V40 in `docs/RULE_SOURCE_MAP.md`.

No paid calls, no training run, no weights produced, no existing test edited, no
`tools/**` edit. The full suite was run: the existing tests that assert the room
rule fail and are listed in `reports/T28-tech-lead.md` for QA and the authors.
