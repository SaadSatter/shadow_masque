---
handoff_id: HO-RC4-INT-tech-lead
task_id: RC4-INT
date: 2026-12-09
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/RC4-INT.md@f539fa4
source_branch: int/RC4-on-scroll
source_commit: 81305ad
reviewed_commit: n/a
verdict: n/a
---

# RC4-INT: tech-lead report

Status: partial (integration done; one test fails, not a direct contradiction of #289/#290-RC4, so stopped per the brief and reported)

## Work completed
Branch `int/RC4-on-scroll` from origin/experiment/scroll `1d2583d`. Four merge commits (`--no-ff`, no rebase, nothing force-pushed, experiment/scroll untouched), then one pin commit. Shas of the four gate tips were checked against the brief (d99855d, 6ac22f3, d64250a, a0806b3). I did not touch ../sm-play-rc4 or any server. No art, training or H7. No weights or `agents/rl`, `tools/rl`, baseline, macros, observation, interface, seats or runner file differs from `1d2583d` (git diff empty), so the TR-2 hash 254690a8... is untouched.

| Merge | Commit | Conflicts |
| --- | --- | --- |
| 1 `gate/RC4-THROW-fix2-qa` d99855d | b715f68 | `docs/RULE_SOURCE_MAP.md` only |
| 2 `gate/RC4-THROW-eval` 6ac22f3 | (clean) | none |
| 3 `gate/RC4-DK-qa` d64250a | 888172a | RULE_SOURCE_MAP, `pop/display_view.py`, `render/versus_view.py`, `tests/test_t44_qa.py`, `tests/test_t44c1_qa.py` |
| 4 `gate/RC4-DK-eval` a0806b3 | (clean) | none |
| pin commit | 81305ad | n/a |

## Conflict resolutions (reasoning)
All were textual overlaps where both sides' changes are independent; none changes rule behaviour beyond the union of the two approved changes.
- `RULE_SOURCE_MAP.md` (merge 1): scroll had renumbered the THROW row to `R-V49` (DOCS-PT9); the throw branch still carried the old `R-V-PT4` row with identical text (checked by diff). Kept `R-V49`, dropped the stale duplicate, kept the new `R-V-RC4-THROW` row.
- `RULE_SOURCE_MAP.md` (merge 3): R-V10 and R-V11 differ from scroll only by the RC4-DK edits plus the old id `R-V-PT7a`, which scroll renumbered to `R-V55`. Took the DK text and replaced `R-V-PT7a` with `R-V55` (checked by character diff; no other differences).
- `pop/display_view.py` `_motion`: scroll/THROW side added the `ahead` parameter (frame clamped to `min(frames, frame+ahead)`); DK side added a `flip` sub-dict. Kept both: `ahead` frame clamp and the `flip` dict. Consequence to note: the `flip` frame values are not advanced by `ahead` (the dive kick's flip ease is already over by the time the epilogue plays; I did not change it).
- `render/versus_view.py` `sprite`: THROW side sets throw strip index = engine frame; DK side replaced the old dive-kick lerp with `kick_strip_index` + `_dive`. These are separate `if` branches on different effects; kept both and dropped the old dive-kick lerp (superseded by DK, as in the DK branch).
- `pop/versus.py`, `play.py`, `web/bridge.py`: auto-merged by git with no conflict (versus.py: DK `_kick`, `_kick_start`, `flip_progress` plus THROW `THROW_RELEASE` 4 and epilogue state; the two touch different functions). Not hand-edited. Both RC4 test files for each pass on the merged tree (see below).
- `tests/test_t44_qa.py`, `tests/test_t44c1_qa.py`: two competing pins (`ddcbd86` THROW, `14e4f2a` DK). Replaced by one combined `VERSUS_REPIN = "888172a"` with a history comment (#281/#283 pattern). 888172a is the merge commit holding the final `pop/versus.py`; `git diff 888172a HEAD -- pop/versus.py pop/observation.py pop/interface.py` is empty. It is a task commit, not HEAD.

## Paths
Merged paths are those of the four gate branches (pop/versus.py, pop/display_view.py, render/versus_view.py, render/draw_list.py, web/bridge.py, play.py, server/match.py, RC4 and affected existing tests, evaluation/rc4_throw, evaluation/results/rc4_dk, docs/final, reports). Hand-edited: RULE_SOURCE_MAP.md, display_view.py, versus_view.py, the two pin tests. Plus this report.

## Tests run
Full suite on the clean committed tree at 81305ad (before this report commit), 4 shards by sorted file index mod 4 over the 313 `tests/test_*.py` files, run in parallel, `uv run --all-extras pytest -q -p no:cacheprovider <files>`:
```
shard0 1278 passed, 4 skipped, 4 xfailed, 2 warnings in 222.12s (0:03:42)
shard1 1 failed, 1074 passed, 20 skipped, 28 xfailed, 1 warning in 215.83s (0:03:35)
shard2 952 passed, 25 skipped, 11 xfailed, 2 warnings in 166.58s (0:02:46)
shard3 1065 passed, 22 skipped, 6 xfailed, 5 warnings in 144.81s (0:02:24)
```
Sum: 1 failed, 4369 passed, 71 skipped, 49 xfailed. (Shard boundaries differ from QA's earlier 4-shard split, so per-shard counts are not comparable; skipped and xfailed totals match the DK QA 71/49.) The `test_t44*`, RC4 and TR-3 trainer/freeze tests all passed, including `test_tr2_locked_pipeline_is_byte_identical_to_the_base`.

## Findings
**1 failure, not a direct contradiction of #289/#290-RC4:**
`tests/test_pt7_p2_guard_hearts.py::test_no_front_end_or_agent_reads_guard_hearts` (existing test from PT-7 p2, already on scroll). It forbids the substring `._hearts` in render, web, agents, server, evaluation and play.py, to keep guard hearts out of every front end. The new RC4-THROW eval harness `evaluation/rc4_throw/throw_grid.py` lines 80 and 90 (`self._hearts = hearts`, `self._duel.rivals[s].kid.hp = self._hearts[s]`) uses `_hearts` as its own private attribute for the starting hp of rivals in the grid scenarios. It does not read `Guard._hearts`. So this is a name collision from Evaluation's harness (gate/RC4-THROW-eval 6ac22f3), not a rule or design conflict, and not something #289/#290-RC4 requires. The test was not weakened or edited, and I did not edit the harness (outside the brief's integration scope; the brief says stop and report when not direct).
Suggested mechanical fix for the orchestrator to route: rename the harness attribute (for example `_start_hp`) in `evaluation/rc4_throw/throw_grid.py`; the test then passes unchanged. `tests/test_eval_rc4_throw_boundary.py` should be re-run after the rename.

No other failures. Unverified: no visual check of the merged dive kick plus throw drawing; display is covered only by the RC4 render tests.

## Known limitations
- Suite is not green (finding above).
- The branch is pushed as `origin/int/RC4-on-scroll`; no PR opened.

## Requested next action
Commit to review: 81305ad on int/RC4-on-scroll (this report committed on top)
What changed: RC4-THROW and RC4-DK chains (plus both eval harnesses) integrated onto experiment/scroll 1d2583d; one combined versus pin.
How to check it: `git diff 1d2583d..int/RC4-on-scroll --stat`; `uv run --all-extras pytest -q tests/test_rc4_dk.py tests/test_rc4_throw_r1.py tests/test_t44_qa.py tests/test_t44c1_qa.py tests/test_pt7_p2_guard_hearts.py`.
What I am unsure about: whether to rename the `_hearts` attribute in the eval harness (needs an owner decision on who edits evaluation/); the `flip` frame under `ahead` ticks (noted above).
Touches the knowledge boundary or AI seat: no (observation, interface, seats, agents/rl unchanged vs 1d2583d; display view only). Gate 2 not newly applicable beyond the two merged gates.
