---
handoff_id: HO-T28-fix3-QA-qa
task_id: T28-fix3-QA
date: 2026-11-30 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: reports/T28-fix3-tech-lead.md@4013125; docs/final/orchestration/tasks/T28-fix3-QA.md@c2af6d9
source_branch: gate/T28-fix3-qa
source_commit: d51337f
reviewed_commit: 4013125 (code c142c75)
verdict: ACCEPT WITH NOTES
---

# T28-fix3-QA: qa report (short Gate 1)

Status: done.

## Work completed
- Probed #160 and #161 with my own tests (`tests/test_t28_fix3_qa.py`, 18 pass, 1 strict xfail).
- Applied the Tech Lead's old to new edits to the 5 failing tests, intent kept, no hidden-information assertion weakened.
- E-2: un-skipped the two parity tests and lowered the minimum count to 150 (numerics hold).
- Full suite on the clean committed tree d51337f.

## Paths
`tests/test_t28_fix3_qa.py` (new); edited existing tests as the brief directs: `tests/test_guards.py`, `tests/test_t01_disguise_tells.py`, `tests/conftest.py`, `tests/test_rl_policy.py`, `tests/test_gate_w3_qa_T07_rl.py`. No production code touched. Scope of the reviewed change (`git diff --name-only 19b3c6f 4013125`): `pop/guards.py`, `pop/versus.py`, `tests/test_t28_fix3.py`, `docs/RULE_SOURCE_MAP.md`, `docs/final/MACROS.md`, the Tech Lead report. In scope.

## Acceptance criteria to evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | #160: flying swords follow the figure rule (4 cols, 1 row); landed swords stay on the window | yes | `test_flying_sword_visibility_follows_figure_sight_for_both_seats` (gaps 4-7, both seats, every frame: listed count equals `sees_figure` count); Tech Lead's `test_a_landed_sword_stays_on_the_window`; entries carry only `row, col, flying` (no owner/height) |
| 2 | Disguised rival vs guard, thrown sword in flight, B's `swords` byte-equal | yes, with note N1 | `test_thrown_sword_toward_disguised_rival_looks_the_same_as_toward_a_guard` gaps 3, 5, 6, 7 equal on all 40 frames, and every listed flying sword is within 4 cols / 1 row of B. Gap 4 differs: see N1 |
| 3 | #161: guard sight 4 (suspicion follows) | yes | `test_guard_sight_is_4_for_either_seat_and_suspicion_uses_it` (A and B, 1/4 in sight, 5/6 not; `in_sight` and `target` agree); `test_guard_does_not_see_behind_at_any_distance`; `SIGHT_CELLS == 4` |
| 4 | Old to new edits for the 5 failing tests | yes | `test_guards.py` three cases now `within_4_cells`, params (4,2,5,-1) True, (4,2,6,-1) False, other row kept, `SIGHT_CELLS == 4`. `test_t01_disguise_tells.py:114` now asserts `shown in GUARD_MOTIONS or d.suspicious_rise("A") > 0 or (d.in_sight(guard, A) and level > before)`; the assertion still fails if the other seat sees a non-guard motion that is not masked by the engine's own R-V25 condition. All 120 tests in the four touched files pass |
| 5 | E-2 parity tests un-skipped | yes | both removed from `tests/conftest.py` SKIPS; collected 186 observations, minimum `>= 150`, 1e-9 limit kept; both pass |
| 6 | No production changes; full suite on clean tree | yes | below |

## Tests run
```
uv run --frozen --all-extras pytest -q -rfs      (clean committed tree d51337f)
1 failed, 2450 passed, 29 skipped, 6 xfailed, 2 warnings in 522.57s (0:08:42)
```
The one failure is a timing flake, not a regression: `tests/test_qa_T22_probes.py::test_server_ai_seat_gets_only_seat_b_and_a_slow_policy_is_a_logged_fallback_never_sent[ai]` (`worst advance() took 0.160s`, bound 0.15, wall clock under load). Re-run alone on the same tree: `44 passed in 6.62s`. Skips: 2 fewer than the Tech Lead's run (the two parity tests); the rest are original-asset, image, PIL and the T22 pinned-trace skips (#159). xfailed 6 = the previous 5 plus my N1 xfail.

## Findings
Reproduced:
- **N1 (minor, pre-existing, not #160/#161).** `tests/test_t28_fix3_qa.py::test_thrown_sword_toward_disguised_rival_looks_the_same_as_toward_a_guard[4]` (strict xfail). B at col 0 throws at a disguised A at col 4 versus a guard post at col 4: frame 2 the disguised case lists the sword flying at col 3 and it lands at col 4, the guard case lists it landed at col 3 at once. Identical on 19b3c6f (run from a `git archive` of that commit), so not caused by this change. Both seats can see the outcome of a hit anyway (R-V16 knock-down vs rival hit), so the added tell is small. For Gate 2 to weigh.
- **N2 (cosmetic).** The flaky timing test above fails once under full-suite load.

Not reproduced concerns: none.

## Notes
- Baseline keeps `SIGHT = 5` (Tech Lead's note); one cell conservative, nothing broke. Gate 2 call.
- `docs/final/VERSUS_SPEC.md` R-V14 still says 5 cells (original spec text); the rule map row is the live record.
- The `t01` edit relies on `d.suspicious_rise`, an engine method; test-side only.

## Not checked
Seat-swap and determinism beyond the full suite and the A/B parametrised probes; Playwright and the web build (no change there); CI files (no change).

## Unresolved findings
N1 (pre-existing).

## Requested next action
Short Gate 2 (Evaluation) on observation content and baseline sight, then Gate 3.

## Student decision required
none
