---
handoff_id: HO-SPK-DEATH-c1-tech-lead
task_id: SPK-DEATH-c1
date: 2026-12-15 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/SPK-DEATH-c1.md@7709dce
source_branch: fix/SPK-DEATH
source_commit: 7c95daa88b5ae4d63d0d0f77d85ad06ccd8810fc
reviewed_commit: n/a
verdict: n/a
scope: playable baseline renamed to "default" (controller name); lobby/HUD text stays "Baseline (scripted)" per Saad
next_action: QA, then Evaluation Specialist, then orchestrator
student_decision_required: no
---

# SPK-DEATH-c1: tech-lead report

Status: done

## Work completed
- Tests first: changed only the pinned name/class assertions in `tests/test_runtime_spike_default.py` (name now `DEFAULT_NAME`; class check relaxed to `isinstance`) and the name test in my own `tests/test_spk_death_guard.py` (default is "default", differs from `baseline-4-spk1`; `agents.spike_aware.make_spike_aware_baseline().name` still `baseline-4-spk1`). They failed on ImportError before the change.
- `web/spike_backed.py`: `DEFAULT_NAME = "default"`; `make_spike_backed_baseline` uses it. This is the name in traces, telemetry and the server rival label (`AI rival: default (scripted)`).
- Untouched: `agents/`, `pop/`, TR-3 pins, `baseline-4-spk1` and the evaluation `baseline` factory.

## Paths
`web/spike_backed.py`, `tests/test_runtime_spike_default.py`, `tests/test_spk_death_guard.py`, this report.

## Acceptance criteria
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Playable controller name is no longer `baseline-4-spk1` | Yes | `make_controller("baseline").name == "default"` |
| 2 | "Default" label in lobby / HUD / rival label | No | blocked, F-1 |
| 3 | `baseline-4-spk1`, eval factory, agents/, TR-3 pins unchanged | Yes | `git diff --name-only 5ade226..HEAD` shows no agents/, pop/ |
| 4 | Only the approved assertions changed | Yes (but see F-2) | |
| 5 | Full suite green | No | 4 failures, F-2 |

## Tests run
```
uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider   (clean tree, 080f6cf)
4 failed, 4814 passed, 72 skipped, 49 xfailed, 13 warnings in 817.35s (0:13:37)
```
Failures, all old assertions of the playable default's name outside the approved file:
- `tests/test_t43_baseline_disguise.py::test_web_bridge_builds_the_rival_by_name_and_default_is_baseline4` (`make_game().rival.controller.name == "baseline-4-spk1"`)
- `tests/test_t44_baseline_weapon.py::test_web_bridge_builds_the_rival_by_name_and_default_is_baseline4` (same line)
- `tests/test_gate_t13_qa_online.py::test_ai_seat_with_every_answer_late_still_replays_and_logs_fallbacks_server_side` (static label `AI rival: baseline-4-spk1 (scripted)`)
- `tests/test_web_rival.py::test_make_game_default_rival_is_the_baseline` (same kind; its one-line assertion needs the new name)

## Findings
- F-1 [major, needs Saad]: the lobby and HUD text "Baseline (scripted)" comes from `agents/modes.py` (`MODES`, `manifest_modes`, `modes.label`). `agents/` must stay unchanged (the TR-3 code manifest hashes it), and the label is pinned by many existing tests (`test_t22_modes`, `test_t22_pygame`, `test_p02_tr3_build`, `test_qa_T22*`, `test_runtime_spike_default` lines 24 and 44, `test_t13`...). Renaming it to "Default" needs either an `agents/modes.py` change plus a TR-3 manifest re-pin, or a web/server-only override plus approval to edit those tests. I did neither. Note the lobby entry id `baseline` also serves `play.py --mode baseline`.
- F-2 [major, needs Saad]: the four tests above pin the playable default's controller name outside the approved file. The brief approved only `test_runtime_spike_default.py`, so I left them failing. The needed edit is one name per assertion (`"baseline-4-spk1"` to `"default"`, label `AI rival: default (scripted)`).
- Unsure: whether Saad wants the HUD text to read "Default" or "Default (scripted)".

## Requested next action
Commit to review: 080f6cf809de8ca7dace1ffd125cf3cc7c9fea7d on fix/SPK-DEATH (not review-ready: suite red)
What changed: the playable baseline's controller name is `default`; behaviour unchanged.
How to check it: `uv run --extra train --extra online --extra play pytest -q tests/test_runtime_spike_default.py tests/test_spk_death_guard.py` (28 pass).
What I am unsure about: F-1 and F-2.
Touches the knowledge boundary or AI seat: no (name only; no observation or action change). Evaluation numbers for `baseline-4-spk1` are unaffected.

## Follow-up (Saad, 2026-12-15, recorded at 7709dce)
Superseded sections above (F-1, F-2, the 4 failures) are resolved by this follow-up.
- F-2 approved ("Yes, edit them"): one line each, name only, in `tests/test_t43_baseline_disguise.py`, `tests/test_t44_baseline_weapon.py`, `tests/test_gate_t13_qa_online.py` (label `AI rival: default (scripted)`) and `tests/test_web_rival.py` (`"default"` in label).
- F-1 decided: keep "Baseline (scripted)" in lobby and HUD. `agents/modes.py` and the label-pinning tests are unchanged, so only the internal name changes.
- Final full suite, clean tree, all work committed:
```
uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider   (with --extra train --extra online --extra play)
4818 passed, 72 skipped, 49 xfailed, 13 warnings in 857.96s (0:14:17)
```
Work commit: 7c95daa on fix/SPK-DEATH.
