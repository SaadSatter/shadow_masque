# Tech debt

Known weaknesses that are not defects today. Each entry names the trigger that makes it bite and what to do then. Not in any repair scope unless the orchestrator opens one. Added by DOCS-PT9 (decision #284).

| id | where | what | trigger | action |
| --- | --- | --- | --- | --- |
| TD-1 | `tests/test_pt7_p2_qa2.py:105`, `test_spk2_and_spk3_sources_are_byte_identical_to_the_prior_review` | Diffs `agents/protected_aware.py`, `agents/hold_aware.py` and `agents/spike_aware.py` between the fixed commit `PRIOR` (09ba565) and **`HEAD`**. It passes only while those three files are unchanged from `PRIOR` to whatever is checked out. The INT-P2-fix report pinned the sibling SPK4 diff to fixed endpoints for the same reason (HEAD-relative diffs break once other work merges in); this one was not pinned | Any legitimate edit to one of the three files on a later commit (for example a new spike-aware bot revision that touches `spike_aware.py`), or a shallow clone without `PRIOR` | Pin the right-hand endpoint to a fixed commit (the SPK4 task head, as the sibling test does) when it first fails. Do not edit the test before then (existing test; needs Saad's approval) |
