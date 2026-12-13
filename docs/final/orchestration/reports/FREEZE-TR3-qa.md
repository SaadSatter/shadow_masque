---
handoff_id: HO-FREEZE-TR3-qa
task_id: FREEZE-TR3-qa
date: 2026-12-08 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/tasks/FREEZE-TR3-qa.md@main; reports/TR3-LAUNCH-qa.md@3318747; reports/TR3-CRITERIA.md@c85c081; code under test freeze/TR3@4912570
reviewed_commit: 4912570
source_branch: gate/FREEZE-TR3-qa
verdict: n/a (diagnosis). The freeze commit is NOT clean as it stands: one deterministic test failure, test-interaction, not engine nondeterminism
scope: no production or existing-test edits; no training, H7, heldout or --live
---

# FREEZE-TR3-qa

## Answer

Not flaky and not engine nondeterminism. It is a **deterministic cross-module interaction** that depends only on which evaluation modules are imported in the pytest process. Root cause: two evaluation modules each replace `evaluation.tr2_eval.VersusRunner` at import time; the last import wins and the loser's capture dict stays empty.

- `evaluation/pt6_eval.py:60`: `T.VersusRunner = _CapturingRunner` (fills `pt6_eval._LAST["snap"]`)
- `evaluation/tr3_criteria.py:183` (new in c85c081): `T.VersusRunner = _CaptureRunner` (fills `tr3_criteria._CUR["snap"]`)

`pytest` collects (imports) every test module before running any test. In the full suite `tests/test_eval_pt6_eval.py` is imported before `tests/test_tr3_criteria.py` and `tests/test_tr3_thresholds.py`, so tr3_criteria's runner wins. The pt6 test then plays a game through tr3's runner, `P._LAST` is never filled, and `P.cause(P._LAST["snap"], ...)` raises.

Assertion message (full-suite run, this session, 4912570):
`tests/test_eval_pt6_eval.py:26: KeyError: 'snap'` (in `_game`, called from `test_a_game_is_deterministic_and_records_a_death_cause`). It fails at the first `_game` call, so the determinism comparison itself is never reached.

## Reproduction (all on clean checkouts, `uv run --frozen --all-extras`, `-p no:cacheprovider`)

| Command | Result |
| --- | --- |
| full suite on 4912570 | `1 failed, 4353 passed, 71 skipped, 49 xfailed, 11 warnings in 869.38s`; the one failure is the pt6 test, KeyError 'snap'. Same counts as the orchestrator's run |
| `pytest tests/test_eval_pt6_eval.py` | 4 passed (tr3_criteria never imported; this is why "alone" passed) |
| the 19 evaluation-ish files sorted before it + it (no tr3 files) | 243 passed (no pollution from any earlier test) |
| `pytest tests/test_eval_pt6_eval.py tests/test_tr3_criteria.py` | FAIL pt6 test, KeyError 'snap' |
| `pytest tests/test_eval_pt6_eval.py tests/test_tr3_thresholds.py` | FAIL pt6 test (thresholds imports tr3_criteria too) |
| **reverse** `pytest tests/test_tr3_criteria.py tests/test_eval_pt6_eval.py` | FAIL `tests/test_tr3_criteria.py::test_one_game_has_detector_and_snapshot` at line 83: `assert (0 == 0 and 'snap' in {})` (`C._CUR` empty): the victim flips with import order |
| same pair on c85c081 | same failure as 4912570 (c85c081 introduces it) |
| `pytest tests/test_eval_pt6_eval.py` on 70c991a | 4 passed; tr3_criteria does not exist there, so the parent full suite had 0 failed (TR3-LAUNCH-qa) |

Not random: it fails every time with the files in this order, and passes every time without tr3_criteria. No RNG, env, cwd, cache or file state is involved. The determinism assertion (`a[0]["state_hash"] == b[0]["state_hash"]`) was never reached, and nothing here shows engine or evaluation nondeterminism. The engine hashes are unaffected (the capture runner only records the final snapshot after `super().run`).

## Findings

**F1 (major for the freeze gate; no effect on game results).** `evaluation/tr3_criteria.py:183` vs `evaluation/pt6_eval.py:60`: import-time monkeypatch of the shared `tr2_eval.VersusRunner`, last import wins. Also a latent risk for the real TR-3 run: any process that imports `pt6_eval` after `tr3_criteria` (or `pt7_p1_eval`, which reads `P._LAST`) silently loses the C9 detector, so the C9 numbers would fail with `KeyError`/empty detector rather than silently wrong, but check the TR-3 evaluation entry point imports only what it needs. The protocol manifest hashes the evaluation code and the two test files, so any fix changes the frozen checksum 12478b09...6790 and the freeze must be redone (orchestrator/Evaluation Specialist call).

New test (mine, committed): `tests/test_FREEZE_TR3_qa.py::test_one_game_fills_both_capture_dicts`, `xfail(strict=True, reason="FREEZE-TR3-F1")`. It plays one capped game in one process and requires both `pt6_eval._LAST["snap"]` and `tr3_criteria._CUR["snap"]` to be filled. Result: `1 xfailed`. It will XPASS (strict fail) once fixed, so the Bug Fix Agent removes the marker. Note: it adds one xfail to the suite counts.

## Proposed fix (route: Bug Fix Agent, then QA re-gate; Evaluation Specialist re-freezes the manifest)

Smallest fix that touches no existing test: make the capture hook stackable instead of replacing. In `evaluation/tr3_criteria.py` (and symmetrically `pt6_eval.py` if preferred), wrap whatever `T.VersusRunner` is at import time rather than `VersusRunner` from `pop.versus_runner`, and make it idempotent:

```python
_prev = T.VersusRunner                 # may be pt6_eval's _CapturingRunner
class _CaptureRunner(_prev): ...       # as now, plus `super().run` already calls pt6's capture
T.VersusRunner = _CaptureRunner
```

Then both modules fill their dicts whichever imports first only if both wrap the previous one. pt6_eval at line 60 must wrap too (`class _CapturingRunner(T.VersusRunner)`), otherwise a later pt6 import (as in the reverse order) still drops tr3's. Guard against double wrapping on reload. Cleaner alternative: no monkeypatch; add an optional `runner_cls` or `on_final` hook parameter to `T.play_game`, which is a larger change to a frozen-protocol file. Either route changes frozen code hashes; pick whichever the Evaluation Specialist prefers. Do not "fix" it by reordering or renaming test files: that only moves the victim.

Test-only alternative if the freeze must not change: an autouse fixture in a conftest that saves and restores `T.VersusRunner` per test module. That edits test infrastructure, which needs your approval, and it does not remove the import-order hazard for real runs.

## Not done / limits
One full suite run (the failure reproduced; I did not run a second full suite). No baseline hash scripts rerun. Verdict on the freeze itself is yours.
