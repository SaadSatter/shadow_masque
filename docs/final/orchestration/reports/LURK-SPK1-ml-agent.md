---
handoff_id: HO-LURK-SPK1-ml-agent
task_id: LURK-SPK1
date: 2026-12-08
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/LURK-SPK1.md@85c06addca88e3fc08e89fa973726bce71262b5c
source_branch: ml/LURK-SPK1
source_commit: af62a9a
reviewed_commit: n/a
verdict: n/a
scope: baseline-lurk-spk1, the TR-2 lurk opponent with only the spike-aware planner correction; not wired into training
next_action: QA independent validation, then Evaluation Specialist
student_decision_required: no
---

# LURK-SPK1: ml-agent report

Status: done

## Work completed
Built `baseline-lurk-spk1` in a new file, `agents/lurk_spike_aware.py` (Option C pattern, #268). It is the
historical `LurkBaseline` policy (baseline-4 with the no-information SEARCH answered by WAIT) driven by
`agents.spike_aware.SpikeAwareExecutor`, whose planning view predicts a careful step or climb onto a spike
as dead (R-V-PT6a). Nothing else differs. Registered through `evaluation/controllers.make_scripted` under a
new `LURK_AWARE` tuple; `describe()` records name, `version: spk1`, `bot_module: agents.lurk_spike_aware`.
Not added to SPIKE_AWARE, SPECIALISTS, `agents/modes.py`, `tools/rl/env.py` or `train.py` (no training wiring).
No training of any kind was run.

## Paths
- `agents/lurk_spike_aware.py` (new)
- `evaluation/controllers.py` (LURK_AWARE tuple, one `make_scripted` branch, error message)
- `tests/test_lurk_spk1_bot.py` (new, 18 tests)

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | New file, explicit name and version, identity in artifacts | yes | `test_registered_resolved_and_recorded` |
| 2 | Historical lurk and all locked files byte-identical | yes | `test_historical_files_are_byte_identical_to_the_base` (11 files vs 8babd41) |
| 3 | Only the spike-aware correction | yes | `test_the_policy_is_the_historical_lurk_and_only_the_executor_differs`; view-class test; no-information trace equals historical lurk |
| 4 | Registered via make_scripted; agents/rl untouched; not wired into training | yes | import-absence test over agents/rl, tools/rl and locked files |

## Tests run
Targeted: `uv run --frozen --all-extras pytest -q tests/test_lurk_spk1_bot.py` -> `18 passed`.
Full suite: `uv run --frozen --all-extras pytest -q -rfs` on committed tree af62a9a -> `4158 passed, 65 skipped, 42 xfailed, 10 warnings in 760.35s (0:12:40)`

## Findings
No findings. Honest process note: I wrote the tests and the code in the same pass and ran the tests after
the code existed, so I did not observe the red state; the first run of the tests (with the code present)
failed only on three mistakes in the test file itself (since fixed). The behavioural test that the
spike-aware view differs is a unit check of the view class on the bot's real planning context, not a
game-level measurement that the bot avoids spikes more often.

## Known limitations
- No game-level evidence yet that lurk-spk1 dies less on spikes; validation is QA's and Evaluation's.
- Not offered in `agents/modes.py` (no menu/web exposure by design).
- Wiring into `tools/rl/env.py`/`train.py` for TR-3 is deliberately not done (separate brief).

## Unresolved findings
none

## Requested next action
QA: read branch `ml/LURK-SPK1` at `af62a9a`, then Evaluation Specialist (training-opponent change).

## Student decision required
none
