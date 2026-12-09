---
handoff_id: HO-DOCS-PT9-qa
task_id: DOCS-PT9
date: 2026-12-08 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/DOCS-PT9-tech-lead.md@11cdfb3 (task/DOCS-PT9)
source_branch: gate/DOCS-PT9-qa
source_commit: 11cdfb3 (no tests added; this report only)
reviewed_commit: 11cdfb3
verdict: ACCEPT WITH NOTES
scope: Gate 1 on the DOCS-PT9 docs and help-text sync
next_action: orchestrator Gate 3
student_decision_required: no
---

# DOCS-PT9: QA report

Status: done. Verdict: ACCEPT WITH NOTES.

## Work completed
Read the tech-lead handoff, diffed `25f7f06..11cdfb3`, checked each stated rule against the engine code, reviewed the one changed test, and ran the full suite once on a clean tree. I added no tests: the existing `tests/test_docs_pt9_sync.py` plus the changed help-panel test cover the text, and none of my checks needed a new one.

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Docs and help text match the engine on 25f7f06 | yes | Locators exist: `Duel.release_sword`, `_fly_swords` (1116), `Rival._gate_cut` (148), `Duel._spike_check` (845), `_guard_near_cells` (832), `_contacts`, `_sword_meets`, `Rival._pickup` (453), `_hit_guard` (1151), `Guard.take_hit`. Behaviour read against code: 2 private hearts (`GUARD_HEARTS=2`, `_hearts` underscore, out of `snapshot`); hit turns the guard to face the attacker (`facing = -push`), 12 stagger frames, `INVULNERABLE_FRAMES = 12`, push one cell if free, blocked push still costs the heart; last heart `knock_out`; walk-back via `_displaced`; spike check is grounded and not airborne, sprung or not, rivals only (guards never tested), so careful step on spikes dies; guards spring spikes within one block; one `randrange(4) == 0` roll, order cancel, roll, drop, knockdown; knockdown also turns a guard; pickup sets `disguised = False`; `draw:both_died`. No mismatch found. |
| 2 | No invented rules | yes | Every table row in VERSUS_SPEC "Duel rules added by PT-5, PT-6 and PT-7" maps to a rule-map row (R-V49 to R-V61) and code above. Rule-map ids R-V49..R-V61 each carry `(was R-V-PTx; DOCS-PT9)`; all 13 present (lines 143 to 154, 193 to 197). |
| 3 | Rule map, MACROS note, TECH_DEBT TD-1/TD-2 | yes | MACROS note is dated, says the bot code is unchanged and names the engine changes. TD-1 and TD-2 present with trigger and action. |
| 4 | `web/keys.js` help text | yes | Diff read; Hearts, Knockdowns, Spikes, Gates, Guards, Disguise text matches the code above. No `pending` flags left, `PENDING` constant and its rendering removed. |
| 5 | OQ-5 row byte-identical to Saad's wording, note separate and attributed | yes | `git diff 25f7f06..HEAD` shows no change to the OQ-5 table row (GDD line 250). The amendment is a separate italic line at the end of the file (line 260), headed "Tech Lead note, 2026-12-08, per decisions #278/#282 (not part of the OQ-5 decision above)". See note N1. |
| 6 | Changed test `test_pt9_help_panel.py` not weaker | yes | Old: `pending == (id in {spikes,guards,disguise})` and the PENDING phrase count `>= 3`. New (renamed `..._not_pending_after_pt6_pt7`): every `pending is False`; PENDING phrase and `help-pending` absent; plus positive assertions on the approved text ("2 hearts", "downs it for the rest of the duel", "A careful step is not safe", "whether the spikes are out or not", "Each downed guard gives one uniform") and absence of "Current behaviour", "to be updated", "pending". It verifies current approved text and the absence of outdated notices; strictly more assertions on the three sections. It is the only test file changed. |
| 7 | No doc claims the knockdown counter measures all guard hits | yes | grep of `docs/final` (excluding reports) for "knockdown counter" and "guard hit" finds only TD-2, which says the opposite. |
| 8 | Scope: no engine, agents, tools/rl or other test changes | yes | `git diff --name-only 25f7f06..11cdfb3`: RULE_SOURCE_MAP.md, GDD.md, MACROS.md, VERSUS_SPEC.md, TECH_DEBT.md, the tech-lead report, `tests/test_docs_pt9_sync.py` (new), `tests/test_pt9_help_panel.py`, `web/keys.js`. Nothing under `pop/`, `agents/`, `tools/rl/`, `render/`, `server/`, `play.py`, `evaluate.py`. |
| 9 | Full suite on a clean tree, 0 failed | yes | below; `git status --short` was empty before the run |

## Tests run
```
git status --short                      (empty, HEAD 11cdfb3)
uv run --all-extras pytest -q -p no:cacheprovider -rf
4260 passed, 71 skipped, 49 xfailed, 10 warnings in 607.07s (0:10:07)
```
Counts: passed 4260, failed 0, skipped 71, xfailed 49. The 3 T08 clean-tree failures the implementer saw on a dirty tree did not occur.

## Findings
Reproduced defects: none.

Notes (not blocking):
- N1 [minor] `docs/final/GDD.md:105`: the "Disguise and guards (2026-11-17, OQ-2, OQ-5)" decision row was amended in place ("A trap, or (PT-7 p2 ...; was one clean hit) a second standing hit, downs a guard"). It carries the old wording in parentheses and cites the new decisions, so the history is kept, but it is a 2026-11-17 Saad decision row whose original text no longer stands byte for byte. The brief's byte-identical check covers only the OQ-5 row, which passes. The orchestrator may want Saad to see this one.
- N2 [minor] The OQ-5 amendment note (GDD line 260) sits after the OQ-13 row at the end of the file, not under the OQ-5 row. It names OQ-5 explicitly, so it is attributed, but a reader of the table will not meet it beside the row.
- N3 [minor, unverified] The help text calls a hit guard "stunned and unhurtable for 12 frames"; the code matches (`_stagger` and `invulnerable` both 12), so the Tech Lead's uncertainty is resolved in favour of the text.
- N4 [carried] TD-2 and the open `monitors.py` guard-hit metric: not done, deliberately, and recorded.

## Not checked
No browser or Playwright run of the help panel (docs and text only; the help text is covered by node rendering in the existing tests, which passed in the full suite). I did not re-verify decision numbers (#248 to #285) against `DECISIONS-*.md`. CI workflows are unchanged by this diff.

## Requested next action
Orchestrator Gate 3. Ask Saad only if N1 matters to him.

## Student decision required
none.
