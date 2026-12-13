---
handoff_id: HO-T14-HIDDEN-qa
task_id: T14-HIDDEN
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/T14-HIDDEN-bug-fix.md@6aa86f0 (fix/T14-hidden)
reviewed_commit: 6aa86f0b4b48a092f5124095bd6bce4311bab950
base: task/PT-7-pickup @ 16b85ff
branch: gate/T14-HIDDEN-qa
verdict: ACCEPT
---
# T14-HIDDEN: QA (Gate 1)

Verdict: ACCEPT. No findings. No tests added (the repaired test is the check).

## Reproduced (I ran these)
- Scope: `git diff --name-only 16b85ff 6aa86f0` = the bug-fix report and `tests/test_gate_t14_qa_bridge.py` only. No `web/`, `pop/`, `pyproject.toml` or lock change; no dependency added.
- Root cause, by running the OLD test (16b85ff) in detached worktrees with the module-level PyYAML guard neutralised (`yaml = None`, so the file runs under uv):
  - at 7bbab99^ (4eb0da4): `test_human_on_seat_b_uses_seat_b_keys_only` PASSES (old assertion `==`).
  - at 7bbab99: the same old test FAILS (an extra failure vs 7bbab99^; the other 3 failures in both runs are the workflow tests failing only because I set `yaml = None`, an artefact).
  - The NEW test file at 7bbab99^ FAILS that test (1 failed, 14 passed, 3 skipped); at 7bbab99 it passes (15 passed, 3 skipped). So the flipped assertion tracks exactly T19's change.
  - Code: `web/bridge.py:62-73` (`ALL_KEY_NAMES`, `to_seat_keys`) and `_held` (~line 314: `maps = list(KEY_MAP.values()) if self.mode == "human_vs_ai"`) read both sets for the player's own seat, citing #55.
- Hiding mechanism: old line 185 `yaml = pytest.importorskip("yaml")` at module level; under uv the whole file ran as "1 skipped". Confirmed.
- New file under uv: 15 passed, 3 skipped (only the 3 workflow tests, via `importorskip` inside `load_wf`).
- Full suite once, uv `--all-extras`, clean tree at 6aa86f0 + my worktree: `4148 passed, 67 skipped, 41 xfailed, 10 warnings in 420.33s`. Matches the Bug Fix report. 0 failed.

## Skips (65 vs 67), explained by arithmetic
Before the fix the t14 file contributed 1 skip (module-level `importorskip` skips the file as one item; I saw "1 skipped"). After: 3 skips (3 workflow tests). 65 - 1 + 3 = 67, so the +2 is fully accounted for. I did not diff the full skip lists (the -rs output was tail-truncated), so "the other 64 unchanged" is inferred, not verified. The Bug Fix report's "less 1 elsewhere" wording was wrong; no skip elsewhere is needed to explain the numbers.

## Acceptance criteria
| Criterion | Status | Evidence |
| --- | --- | --- |
| Root cause is T19 7bbab99 (#55/#89) | met | runs at 7bbab99^ vs 7bbab99 above; bridge.py code |
| Flipped assertion contradicts an approved rule, documented, not weakened | met | `==` to `!=` with CHANGED comment citing #55/#89/T19; it still asserts a concrete behaviour (WASD changes seat B) |
| `local_two_players` isolation still asserted | met | existing test just above is unchanged and passes (15 passed); `_held` still gives `[KEY_MAP[seat]]` in that mode |
| `importorskip` guards only workflow tests | met | moved into `load_wf`; only 3 skips |
| No web/ or pop/ change; no dependency | met | diff file list; pyproject has no yaml |
| 65 vs 67 skips explained | met (arithmetic) | see above |
| Full suite once on clean tree, counts separated | met | 4148 passed / 67 skipped / 41 xfailed / 0 failed |

## Not checked
- #264.6 text itself and #55/#89 decision wording were not read in DECISIONS (I relied on the brief and the code comments).
- Full skip-list diff; browser/Pyodide behaviour; the 3 workflow tests (need PyYAML, not a dependency; the Bug Fix report says they pass with anaconda PyYAML, not rerun by me).
- Note: the held-out ledger tests need a clean tree (#64); my run was on a clean tree.
