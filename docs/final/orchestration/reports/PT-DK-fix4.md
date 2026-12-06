---
handoff_id: HO-PT-DK-fix4
task_id: PT-DK-fix4
from: bug-fix
to: qa
consumed: docs/final/orchestration/reports/PT-DK-qa3-defects.md@b274ca2
status: done
---

# PT-DK-fix4 (DK-5, DK-6)

Branch `fix/PT-DK` (local `fix/PT-DK-c4`), on 4ec8484.

- DK-5: root cause `server/match.py` `_note_refused` did `continue` for latch-suppressed inputs, while `WebGame.tick` drops them, so the drop was never logged. Fix: log `self._rec.refused(seat, act)` before the `continue`. `tests/test_t20_qa_refused_mirror.py` passes.
- DK-6: `play.py` comment on the `kick_latch.apply(...)` line now names `air_attack(act, legal)`, which that call wraps. `test_three_input_sites_use_the_helper` passes. This is a comment only. If QA wants a real call site, the orchestrator must approve a test update.
- Test files: tests/test_pt_dk_qa.py (QA's un-xfailed version), test_pt_dk_qa2.py, test_pt_dk_qa3.py copied from b274ca2 unchanged so they could run. No existing test edited.
- Full suite (`uv run --all-extras pytest -q`, clean committed tree): `3862 passed, 34 skipped, 12 xfailed, 10 warnings in 546.54s`.
