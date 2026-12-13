---
task_id: T43-c2, T44-c2
handoff_id: HO-GATE3-screenshots-orchestrator
from: orchestrator (Gate 3)
to: bug-fix
reviewed_commits: task/T43 3286e3e; gate/T44-c1-qa 89b43cb (T44 line head f04df58)
verdict: REJECT at Gate 3 (repo invariant)
student_decision_required: no (Saad chose the route, decision #201)
---
# Gate 3 defect: tracked screenshots break the image rule

**Failing test:** `tests/test_frontend.py::test_tracked_images_are_the_bundle_or_nothing`. Full suite at 89b43cb: `1 failed, 2901 passed, 33 skipped, 6 xfailed, 21 warnings in 782.62s`.

**Cause:** QA committed browser screenshots:
- `docs/final/orchestration/evidence/T43/browser-baseline-disguise.png` (3286e3e), SHA-256 `1f9d1d1f0ab8427020a237762637d9ebd3f684ffbfdde3b07812e0882db92ecb`
- `docs/final/orchestration/evidence/T44/browser-baseline-weapon.png` (d984ab2), SHA-256 `ac219e199bfb613ce9e78b5a98ca947c84db70aa283a3809fb8c825973e2be12`

The rule allows only manifest-listed images. Local copies kept outside the repo by the orchestrator.

**Expected:** neither PNG tracked; the test passes unchanged; each evidence directory gets a text note (`browser-check.md`) with the file name, SHA-256, size, what the screenshot showed (from the QA report) and "image kept outside git (image rule, decision #201)". QA reports are not edited.
