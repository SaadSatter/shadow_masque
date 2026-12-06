---
handoff_id: HO-E1-AMD-r2-c1-bug-fix
task_id: E1-AMD-r2
date: 2026-12-05 ET
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/E1-AMD-r2-qa.md@4affe52
source_branch: fix/E1-AMD-r2-c1
status: done
---
# E1-AMD-r2 c1: QA-1 repaired

- Reproduced: strict xfail `test_frozen_exemption_refuses_abbreviated_padded_or_crlf[{c}\r\n]` (xfail state at 4affe52).
- Root cause: tests/test_e1_i_docs.py `frozen_commit_exempt` ran `git show` with `text=True`, folding CRLF to LF, then `rstrip("\n")`.
- Repair: that one call reads bytes and requires `rb"[0-9a-f]{40}\n?"` (exactly 40 lowercase hex, at most one trailing LF); the rest of the function is unchanged. In tests/test_e1_amd_r2_qa.py only the xfail marker was removed from the CRLF param.
- QA-2 residual untouched (awaiting Saad).
- Targeted: `pytest -q tests/test_e1_amd_r2_qa.py tests/test_e1_amd_ledger.py tests/test_e1_i_docs.py tests/test_e1_i_t2.py tests/test_t41_fix2_run_h7.py` -> `99 passed in 10.58s`. Full suite not run (targeted only, per prompt).
- QA to confirm the marker removal is acceptable.
