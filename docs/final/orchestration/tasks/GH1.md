# GH1: guards have one heart

Branch: task/GH1 (from origin/main). Gates: QA, Evaluation Specialist, orchestrator.
Decision: #346 (DECISIONS-2026-12-17.md). Saad, verbatim: "Guards only get 1 heart."

## Change
- `GUARD_HEARTS = 1` (pop/guards.py) or equivalent: any standing hit on a guard
  (rival lunge, thrown sword) downs it permanently (R-V16), uniform takeable.
- Fix the stale docstring of `Duel._sword_meets` if it no longer matches.
- `docs/RULE_SOURCE_MAP.md`: amend R-V59 and R-V16, label `design`, locator Saad #346.
- Failing test first: one lunge downs a standing guard; one thrown sword downs it;
  invulnerable/knocked-down protection rules unchanged.

## Existing tests
Saad's decision reverses #264.3. Update only the assertions that encode "two hearts"
(e.g. tests/test_guards.py:135,161, tests/test_pt7_p2_guard_hearts.py,
tests/test_pt4_impl_qa.py:73, and pinned eval keys in test_t43/test_t44/test_M3
that changed because of #264.3). List every edited test and the line in your report.
No other test edits. If something else fails, stop and report.

## Out of scope
Guard stance copy, cooldown, reaction time, sweep rules, observation schema, rival
retraining. No training. No merge.

## Gate 2 focus
Guard hearts stay hidden from every observation/snapshot; the scripted baselines and
the TR-3 rival still run with 0 fallbacks; note any behaviour shift (the PPO rival was
trained against 2-heart guards). Replays of new traces match.

## Report
reports/GH1.md on task/GH1, with the real `uv run pytest -q` result line.
