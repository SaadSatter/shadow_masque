# TR-XR-c1: corrective cycle 1 (bug-fix → qa → evaluation-specialist → Gate 3; #205)

Consume `reports/TR-XR-qa.md@890aeea` (branch `gate/TR-XR-qa`) and `proposals/TR-X-greedy-vs-sampled.md@769e06c` (replay set). Branch `fix/TR-XR-c1` from 890aeea.
- **F2 (major):** the protocol's full replay set is never replayed. Add a `verify` sub-command that replays `replay_set(rows)` in-process, in two fresh processes (PYTHONHASHSEED 1 and 2) and without the policy, writes `replay-full.json`; `report` must refuse to present sampled arms as replay-verified without a passing `replay-full.json` for the same weights SHA.
- **F1 (minor):** result rows must carry the weights SHA-256; resume must refuse rows from a different checkpoint. QA's strict xfail `test_rows_record_checkpoint_identity` must pass (QA removes the marker).
- **N2 (minor):** `run` must refuse a gate produced with `--max-frames` below the protocol value (its per-arm cost would understate the projection).
N1, N3, N4 are out of scope. Do not edit existing tests or QA's file. Synthetic fixtures and a bounded smoke (<10 min) only; no full experiment, no training, no H7. Targeted tests only. Report `reports/TR-XR-c1-bug-fix.md` (v2 header).
