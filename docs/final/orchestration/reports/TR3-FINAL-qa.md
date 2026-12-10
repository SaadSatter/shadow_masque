---
handoff_id: HO-TR3-FINAL-qa
task_id: TR3-FINAL
date: 2026-12-10 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/TR3-FINAL-ml.md@7996dc5 (freeze/TR3-final)
reviewed_commit: 7996dc529b12cb14f688e1bb7320e760c7e66d50 (code 73ce79a1263cb6daf260fe8683c7b0165e832d4f; 7996dc5 adds only the ML report)
source_commit: gate/TR3-FINAL-qa head (this report only; no new tests)
verdict: ACCEPT
---

# TR3-FINAL-qa

Verdict: **ACCEPT of the exact frozen commit 7996dc5 (code 73ce79a).** No training, no H7, no --live, no stash; sm-play-* and servers untouched. No blocker, major or minor findings.

## #294 checks

| # | Check | Met | Evidence |
| --- | --- | --- | --- |
| 1 | Clean tree | yes | worktree at 7996dc5, `git status --short` empty before and after the suite (HEAD rev-parse 7996dc5...) |
| 2 | Referenced items reproduced | yes | `shasum`: tr2_control_rc4.jsonl 846b67a4...3cb, 7,744 lines; kick reference c32ffb31...363a, 704 lines; PROTOCOL_MANIFEST.json c4a0034e...3a76 equals its .sha256 file; weights ppo-scroll-run-3.json 254690a8...6ebab. All 7,744 control rows: engine 888172a, policy_label tr2-control-rc4, vocab tr2, weights 254690a8, protocol_sha bafaf7c2, policy_errors 0, fallback_total 0 (A/B 0). `git cat-file -t 888172a` commit; `git log 888172a..HEAD -- pop` empty. The manifest-regeneration test is in the suite below. |
| 3 | Full suite, no new skips or exemptions | yes | `uv run --frozen --all-extras pytest -q -rfs -p no:cacheprovider`: **4631 passed, 71 skipped, 49 xfailed, 11 warnings in 616.52s (0:10:16)**. 71 skips = the TR3-WIRE count (the ML's 72 was the one report-dependent test, now passing: 4630 to 4631). No other pytest running (`pgrep` empty at start); load average at start 3.41 5.35 8.87. `git diff --name-only origin/gate/TR3-WIRE-fix-qa HEAD -- tests agents pop tools` = `tests/test_TR3_FINAL.py` only; no existing test edited, the three #293.3 narrowings untouched. |
| 4 | Verdict names exact commit | yes | 7996dc529b12cb14f688e1bb7320e760c7e66d50 |
| 5 | tr3-run-1 absent, train_tr3 refuses | yes | `tools/rl/logs/tr3-run-1` does not exist; `tools/rl/train_tr3.py:44` `if Path(a.out).exists():` prints REFUSED (decision #290) and exits. Read from source; not executed (a run would be a training start). |
| 6 | TR-2 checkpoints and historical results identical to experiment/scroll | yes | `git diff --name-status experiment/scroll HEAD -- agents/rl/weights evaluation/results` shows additions only (no M or D); `agents/rl/weights` holds ppo-run-1.json and ppo-scroll-run-3.json, unmodified. |

## Other checks

- C1 to C9 unchanged: the ML report table matches the thresholds; the suite includes `test_the_nine_thresholds_...` and `thresholds_frozen == derive(RC4 control)`. Diff 73ce79a~1..73ce79a touches only thresholds.py, a comment in tr3_criteria.py, manifest(+sha), and the new test.
- C7 wording-only: diff shows only the docstring and `derive()["c7"]` text changed ("16 then 0" to "equals the episodes of the update while the snapshot pool is empty..."); `mix_check` not in the diff.
- Kicker twelfth cell ungated: the only `tr3_criteria.py` change is a comment; PROTOCOL and protocol_sha (bafaf7c2, equal to the control's rows) unchanged; manifest reports `gated: false`, threshold null (covered by `test_the_kicker_is_a_reported_...`, passing).
- Training command byte-identical to TR3-WIRE: extracted from TR3-FINAL-ml.md section 6 and TR3-WIRE-ml.md@1d38538 section 5 and `diff`ed: identical.
- Scope: `git diff --stat dcfa543 73ce79a` = 5 files (manifest, .sha256, tr3_criteria.py comment, tr3_thresholds.py, tests/test_TR3_FINAL.py).

## Not checked
- `train_tr3` refusal not executed (read from code and the ML's test, which passed in the suite).
- C8 replay and any TR-3 net play: no TR-3 net exists. Kicker TR-3 numbers do not exist.
- The control's per-game results were verified for identity fields only, not re-played (re-running 7,744 games was out of scope).

## Findings
None.
