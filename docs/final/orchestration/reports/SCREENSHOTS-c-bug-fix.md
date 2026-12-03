---
handoff_id: HO-SCREENSHOTS-c-bug-fix
task_id: T43-c2, T44-c2
date: 2026-12-03 (ET)
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/GATE3-screenshots-defects.md@76b18b8
source_branch: fix/T44-c2 (T43 copy on fix/T43-c2)
source_commit: the branch head that adds this file
reviewed_commit: T43 3286e3e; T44 f04df58
verdict: fixed
next_action: QA re-check of both branches; orchestrator reruns the full suite at Gate 3
student_decision_required: no
---

# T43-c2 and T44-c2: tracked screenshots removed

## Defect and root cause

`tests/test_frontend.py::test_tracked_images_are_the_bundle_or_nothing` fails because QA committed a PNG on each line (T43 at 3286e3e, T44 at d984ab2). The image rule allows only manifest-listed images. Reproduced on both branches before the change.

## Repair (data only; no test, QA report or production code edited)

| Branch | From | Fix commit | Deleted | Added |
| --- | --- | --- | --- | --- |
| `fix/T43-c2` | 3286e3e | cddd4db (report commit follows on top) | `evidence/T43/browser-baseline-disguise.png` | `evidence/T43/browser-check.md` |
| `fix/T44-c2` | f04df58 | 43fbab1 (report commit follows on top) | `evidence/T44/browser-baseline-weapon.png` | `evidence/T44/browser-check.md` |

Each note gives file name, SHA-256 (from the handoff), size (from git, 78984 and 39494 bytes), what the screenshot showed (from `T43-browser-qa.md` and `T44-qa.md`) and "image kept outside git (image rule, decision #201)".

## Tests (targeted; no full suite)

- Before, both branches: `FAILED tests/test_frontend.py::test_tracked_images_are_the_bundle_or_nothing` (`1 failed in 0.11s` on T44; 0.16s on T43).
- After, fix/T43-c2: `uv run pytest -q tests/test_frontend.py tests/test_t43_evidence.py tests/test_t43_baseline_disguise.py tests/test_t43_qa.py tests/test_t43_support.py` gives `88 passed, 3 skipped in 12.42s`.
- After, fix/T44-c2: `uv run pytest -q tests/test_frontend.py tests/test_t43_evidence.py tests/test_t44_evidence.py tests/test_t44_baseline_weapon.py tests/test_t44_qa.py tests/test_t44_support.py tests/test_t44c1_qa.py tests/test_t44c1_recovery.py` gives `129 passed, 3 skipped in 52.21s`.

Not run: the full suite (orchestrator, Gate 3).
