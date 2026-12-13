---
handoff_id: HO-DOCS-PT9-tech-lead
task_id: DOCS-PT9
date: 2026-12-08 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/DOCS-PT9.md@8f6c766 (main)
source_branch: task/DOCS-PT9
source_commit: d389435 (base origin/experiment/scroll 25f7f06)
reviewed_commit: n/a
verdict: n/a
scope: text sync of docs and in-game help to PT-4 to PT-7 mechanics; tech-debt entry
next_action: QA (Gate 1)
student_decision_required: no
---

# DOCS-PT9: tech-lead report

Status: done, with one finding that needs a decision (stale pending note, below).

## Work completed
- Rule map: the 13 placeholder ids became R-V49 to R-V61 (PT-4 = R-V49, PT-5 = R-V50, PT-6a-d = R-V51 to R-V54, PT-7a-g = R-V55 to R-V61). Each row keeps its old id as `(was R-V-PTx; DOCS-PT9)` because code comments and tests still cite the old ids and I may not edit engine code or existing tests. R-V16 amended for 2 guard hearts.
- `VERSUS_SPEC.md`: decision row, R-V07/R-V08/R-V12/R-V16/R-V21 amended; new R-V16a (guards immune to and springing spikes, disguise clue), R-V16b (walk-back, knockdown turn); new closing table "Duel rules added by PT-5, PT-6 and PT-7" with locators.
- `GDD.md`: new "Update 2026-12-08 (DOCS-PT9)" block, plus the disguise/guards decision row, guard row and OQ-5 row marked amended (original 2026-11-17 text kept as history).
- `MACROS.md`: a dated note that the baseline text predates the engine changes (lunge on a downed body is spent, careful step onto spikes kills, guard 2 hearts, spk bots).
- `web/keys.js` help panel: Hearts (cross-room throw), Knockdowns (protected body, no counter-disarm, 25% disarm), Spikes (careful step not safe, guards immune), new Gates section, Guards (2 hidden hearts, push, 12 frames, walk-back), Disguise (pickup breaks it); careful-step note says it does not make spikes safe.
- `docs/final/orchestration/TECH_DEBT.md` (new) TD-1: `tests/test_pt7_p2_qa2.py:105` diffs against `HEAD`; pin when it bites.
- New `tests/test_docs_pt9_sync.py` (3 tests: help text, rule-map ids, spec/GDD/tech-debt). No engine code, no existing test, no README, no Saad-voiced file touched.

## Paths
`docs/RULE_SOURCE_MAP.md`, `docs/final/GDD.md`, `docs/final/MACROS.md`, `docs/final/VERSUS_SPEC.md`, `docs/final/orchestration/TECH_DEBT.md`, `web/keys.js`, `tests/test_docs_pt9_sync.py`, this report.

## Acceptance criteria → evidence
| # | Criterion (from the brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | VERSUS_SPEC, GDD, rule map ids, help strings match PT-4 to PT-7 | yes | diffs above; `test_docs_pt9_sync.py` |
| 2 | Cite code locators, invent no rules | yes | every statement taken from the rule rows and PT-7-p2 report; locators in the spec table |
| 3 | monitors.py guard-hit metric only if purely additive | not done, deliberately | a one-heart hit is visible only through `Guard._hearts`, which is private and by #281 must not reach evaluation or traces; a counter would need engine or snapshot access. Left alone (see Findings) |
| 4 | Tech-debt entry | yes | `TECH_DEBT.md` TD-1 |
| 5 | Forbidden paths untouched | yes | scope check below |

## Tests run
```
uv run --all-extras pytest -q -p no:cacheprovider -rf   (at d389435, before this report)
4260 passed, 71 skipped, 49 xfailed, 10 warnings in 785.04s (0:13:05)
```
Scope: `git diff --name-only 25f7f06..HEAD` = the seven paths listed above (plus this report). Targeted run before it: 113 passed (help panel, QA probes, server match, viewport, new test).

## Findings
[major, needs a decision] `web/keys.js`: the Spikes, Guards and Disguise sections still render the note "Current behaviour, to be updated once PT-6 and PT-7 are approved." The text above it is now final, so the note is stale. `tests/test_pt9_help_panel.py::test_rules_sections_are_marked_pending_pt6_pt7` pins both the `pending` flags and that note (`>= 3` occurrences), and the brief forbids editing test assertions. I kept the flags and the note so the suite stays green. Fix: Saad or the orchestrator approves editing that one test; then set the three `pending` flags to false and delete `PENDING`.
[minor] `evaluation/monitors.py` guard-hit metric not extended (criterion 3). Monitors read `downed` / `knocked_down` only, so one-heart hits stay invisible to them.
[minor] The old `R-V-PT*` ids remain in code comments and test comments; the rule map has both. Renaming them is an engine/test edit.
[minor] OQ-5 in the GDD is a Saad decision row; I appended an amendment note without rewriting his words. Say if it should be reverted.

## Known limitations
No browser run of the help panel (only node rendering of `helpHtml()`). `docs/final/TRACKER.md`, `GAME_MODES.md` and other history documents were not rewritten; historical text there stays as dated.

## Unresolved findings
The stale pending note (above).

## Requested next action
Commit to review: d389435 on task/DOCS-PT9 (report committed after it)
What changed: documentation and help text only; the rule map now has final ids R-V49 to R-V61; the panel describes the final mechanics.
How to check it: `uv run --all-extras pytest -q tests/test_docs_pt9_sync.py tests/test_pt9_help_panel.py tests/test_pt9_qa_probes.py`; read the "Duel rules added by PT-5, PT-6 and PT-7" table in VERSUS_SPEC against the R-V49 to R-V61 rows.
What I am unsure about: the stale pending note; whether "stunned and unhurtable for 12 frames" over-describes a guard's recovery (taken from R-V59: "does nothing for 12 frames"); whether the new Gates help section is wanted.
Touches the knowledge boundary or AI seat: no (text only; hearts stay hidden, nothing a seat sees changed). Gate 2 does not apply.

## Student decision required
none.

## r2 follow-ups (DOCS-PT9-r2, consumed docs/final/orchestration/tasks/DOCS-PT9-r2.md@6955594 (main); Saad approval: decision #285, #264.6)
Base task/DOCS-PT9 @ 00312f8.
1. `web/keys.js`: `spikes`, `guards`, `disguise` now `pending: false`; `PENDING` constant and its rendering deleted (rule text unchanged).
2. Changed test assertion (`tests/test_pt9_help_panel.py`), the only test touched:
   - Before, `test_rules_sections_are_marked_pending_pt6_pt7`: `s["pending"] == (s["id"] in {"spikes","guards","disguise"})` and `html.count("to be updated once PT-6 and PT-7 are approved") >= 3`.
   - After, renamed `test_rules_sections_are_not_pending_after_pt6_pt7`: `s["pending"] is False` for every section; the PENDING phrase and `help-pending` are absent from the HTML; the approved rule text is present (guards: "2 hearts" and "downs it for the rest of the duel"; spikes: "A careful step is not safe" and "whether the spikes are out or not"; disguise: "Each downed guard gives one uniform"); "Current behaviour", "to be updated" and "pending" are absent.
   - Why: PT-6 and PT-7 are approved and merged (#274, #279, #284); the old assertion pinned a notice that contradicts approved rules.
3. `docs/final/GDD.md`: the OQ-5 row is back to Saad's original wording; the amendment is a separate line below the table, headed "Tech Lead note, 2026-12-08, per decisions #278/#282 (not part of the OQ-5 decision above)".
4. `monitors.py` (`evaluation/monitors.py`) untouched. `TECH_DEBT.md` TD-2: one-heart guard hits are not observable without private state; the knockdown counter does not measure all successful guard hits. No doc describes the counter as measuring all hits (grep of docs/final, found none).
5. R-V49 to R-V61 with historical ids: accepted (#285), no change.

Tests: full suite `uv run --all-extras pytest -q -p no:cacheprovider -rf` on the uncommitted r2 tree: `3 failed, 4257 passed, 71 skipped, 49 xfailed, 10 warnings in 837.20s (0:13:57)`. The 3 failures (tests/test_qa_T08_probes.py, two named; error: "a real held-out run needs a clean tree", decision #64) are caused by the dirty tree. After committing, `tests/test_qa_T08_probes.py tests/test_pt9_help_panel.py tests/test_docs_pt9_sync.py`: `28 passed, 1 xfailed`. The full suite was not re-run on the clean tree.
Scope: `git diff --name-only 00312f8..HEAD` = web/keys.js, tests/test_pt9_help_panel.py, docs/final/GDD.md, docs/final/orchestration/TECH_DEBT.md, this report.

## r3 (DOCS-PT9-r3, QA notes N1 and N2, decision #285)
- `docs/final/GDD.md`: the "Disguise and guards (2026-11-17, OQ-2, OQ-5)" decision row is restored byte-identical to 25f7f06 (Saad's wording).
- The PT-7 p2 amendment is now a separate italic line "Tech Lead note, 2026-12-08, per decisions #278/#282 ..." directly under that decision table, which also holds the OQ-5 row. The earlier OQ-5 note at the end of the file moved there (one note covers both; it says Saad's row stands unchanged). No other change.
- Proof: a script compared every table row at 25f7f06 (122) with the new file. 121 are byte-identical, including every decision row (decision tables, OQ rows). The one that differs is the Section 5 feature-table row "**Guards**" (not a dated Saad decision row), amended in r1 and left alone here because the brief says no other change. Orchestrator may ask for it to be handled the same way.
- Tests: `uv run pytest -q tests/test_docs_pt9_sync.py tests/test_pt9_help_panel.py` gives `14 passed in 0.79s`. Full suite not run (targeted only, per instruction).
