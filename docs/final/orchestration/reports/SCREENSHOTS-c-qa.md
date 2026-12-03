---
handoff_id: HO-SCREENSHOTS-c-qa
task_id: T43-c2, T44-c2
date: 2026-12-03 (ET)
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/SCREENSHOTS-c-bug-fix.md@3190d1d; docs/final/orchestration/reports/SCREENSHOTS-c-bug-fix.md@8077c4a
reviewed_commit: fix/T44-c2 3190d1d (base f04df58); fix/T43-c2 8077c4a (base 3286e3e)
source_branch: gate/SCREENSHOTS-c-qa
source_commit: the branch head that adds this file
verdict: T44-c2 ACCEPT; T43-c2 ACCEPT
next_action: orchestrator reruns the full suite at Gate 3 (decision #190)
student_decision_required: no
---

# Gate 1 re-check: tracked screenshots removed

No tests added (none needed); no production code or existing test touched.

| Check | fix/T44-c2 (3190d1d) | fix/T43-c2 (8077c4a) |
| --- | --- | --- |
| Diff vs base is only the PNG deletion, `browser-check.md` and the report | Met. `git diff --name-status f04df58 3190d1d`: D `evidence/T44/browser-baseline-weapon.png`, A `evidence/T44/browser-check.md`, A `reports/SCREENSHOTS-c-bug-fix.md` | Met. `git diff --name-status 3286e3e 8077c4a`: D `evidence/T43/browser-baseline-disguise.png`, A `evidence/T43/browser-check.md`, A `reports/SCREENSHOTS-c-bug-fix.md` |
| No tracked image outside the manifests | Met. `git ls-files` shows 46 images, all under `assets/generated/` (manifest-listed); 0 elsewhere; no `assets/original` images | Met. Same: 46, 0 elsewhere |
| `tests/` unchanged | Met. `git diff --stat` on `tests` is empty | Met. Empty |
| `test_tracked_images_are_the_bundle_or_nothing` passes | Met (within the run below) | Met (within the run below) |
| SHA-256 and size match the original blob | Met. `git show d984ab2:...png`: `ac219e19...be12`, 39494 bytes, equal to the note | Met. `git show 3286e3e:...png`: `1f9d1d1f...2ecb`, 78984 bytes, equal to the note |
| Description matches the QA report | Met against `T44-qa.md` browser section (`?play=baseline-weapon`, Playwright 1.49.1, Chromium 1255, ready, no errors, label, frames 1 to 38, `weapon_baseline.py` from `game.zip`) | Met against `T43-browser-qa.md` (`?play=baseline-disguise`, 07a141e, ready, no errors, label, frames 1 to 26, HUD, seat A, build 3baf11d3) |
| Notes state "image kept outside git (image rule, decision #201)" | Met | Met |
| Targeted tests | `uv run pytest -q tests/test_frontend.py tests/test_t43_evidence.py tests/test_t44_evidence.py tests/test_t44_baseline_weapon.py tests/test_t44_qa.py tests/test_t44_support.py tests/test_t44c1_qa.py tests/test_t44c1_recovery.py`: `129 passed, 3 skipped in 55.78s` | `uv run pytest -q tests/test_frontend.py tests/test_t43_evidence.py tests/test_t43_baseline_disguise.py tests/test_t43_qa.py tests/test_t43_support.py`: `88 passed, 3 skipped in 11.64s` |

Branch heads: local and `origin` agree on both (3190d1d, 8077c4a).

## Findings

None.

## Not checked

The full suite (orchestrator, #190). The PNGs themselves (kept outside git by the orchestrator), so the hashes were verified only against the historical blobs.
