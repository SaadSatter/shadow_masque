---
handoff_id: HO-LURK-SPK1-qa
task_id: LURK-SPK1
date: 2026-12-08
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/LURK-SPK1-ml-agent.md@e609f2d (branch ml/LURK-SPK1; code af62a9a)
source_branch: gate/LURK-SPK1-qa
source_commit: 3e59804
reviewed_commit: e609f2d9a57f6af8fc9669108e228cb47970d506
verdict: ACCEPT WITH NOTES
scope: Gate 1 on baseline-lurk-spk1 (identity, byte-identity, non-wiring, game-level spike evidence)
next_action: Evaluation Specialist (training-opponent change), then Gate 3
student_decision_required: no
---

# LURK-SPK1: QA report

Status: done

## Work completed
Reviewed e609f2d (diff from base 8babd41: `agents/lurk_spike_aware.py`, `evaluation/controllers.py`,
`tests/test_lurk_spk1_bot.py`, the ml-agent report; nothing else). Read the code, ran the implementer's 18
tests inside the full suite, and measured what the implementer did not: historical `baseline-lurk` against
`baseline-lurk-spk1` over every development start (tuning, tuning_ledge, validation_b: 39 starts), both
seats, against `baseline-4-spk1` and the stand-in: 156 runs per bot, seed 0. Dev starts only, no held-out,
no training, no paid call.

## Paths
- `tests/test_lurk_spk1_qa.py` (new, 15 tests)
- `tests/lurk_spk1_qa_survey.py` (survey helper; `uv run python -m tests.lurk_spk1_qa_survey`)
- `tests/lurk_spk1_qa_probe3.py`, `tests/lurk_spk1_qa_probe4.py` (read-only probes used for F1 and divergence)

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | lurk-spk1 = historical `LurkBaseline` + `SpikeAwareExecutor` only | yes | `agents/lurk_spike_aware.py` is 35 lines: `MacroController(LurkBaseline(...))` with `ctrl.executor = SpikeAwareExecutor(...)`. Implementer test checks policy type and view class. Game level: 149 of 156 input traces identical to historical (below) |
| 2 | Historical lurk and locked files byte-identical | yes | `git diff --name-only 8babd41 e609f2d` lists only 4 files, none locked. `controllers.py` diff is one tuple, one branch, error text, and a whitespace change in a comment |
| 3 | Registration and identity | yes | `LURK_AWARE`; `describe()` gives version spk1, bot_module agents.lurk_spike_aware; `baseline-lurk` and `-spk2` do not resolve via `make_scripted`; not in SPIKE_AWARE or SPECIALISTS |
| 4 | Not wired into training or H7/dev sets | yes | `check_h7_opponent` and `check_dev_opponent` refuse it; grep finds the name only in the new file, controllers, and tests; `agents/rl`, `tools/rl` and locked files do not import it |
| 5 | Game-level: fewer spike deaths than historical, ideally zero careful-step deaths | partly | Own spike deaths over 156 runs: historical 6, spk1 2. Zero spk1 deaths follow a `STEP_*` input. Opponent spike deaths 0 for both. 2 residual deaths remain (F1) |
| 6 | Lurking otherwise unchanged | yes | 149 of 156 traces identical; the 7 that differ first diverge where the historical bot chose LEFT/RIGHT and spk1 chose WAIT, in runs where spk1 rejected step/climb-onto-spike candidates (probe4); 4 of the 7 are historical spike deaths |
| 7 | A test that fails on the historical lurk | yes | `test_spk1_survives_where_the_historical_lurk_steps_onto_spikes` (4 starts: I3-b A, I3-a B, I3Lb B, V7-8 A) passes for spk1; the companion test shows the historical lurk dies of spikes in all four, so the same assertion is red on it |
| 8 | Full suite once, counts separated | yes | below |

Historical spike deaths vs spk1 (own seat, vs baseline-4-spk1): I3-a B and I3Lb B hist died:spikes after
`STEP_LEFT`, spk1 died:stabbed instead; I3-b A hist `STEP_LEFT`, spk1 survived and won; V7-8 A hist died after
`LUNGE`, spk1 survived and won; D1Lb B and V7-2 B die identically in both (F1).

## Tests run
```
uv run --all-extras pytest -q -p no:cacheprovider tests/test_lurk_spk1_qa.py
-> 15 passed in 60s (before final edit run: 14 passed, 1 failed on my own over-strict assertion, since fixed)
uv run --all-extras pytest -q -rfs -p no:cacheprovider   (clean tree at 3e59804, once)
-> 4173 passed, 65 skipped, 42 xfailed, 10 warnings in 757.11s (0:12:37)
```
Counts: 4173 passed = 4158 (implementer's figure) + 15 new QA tests. 0 failed. 65 skipped (including
`PIL.Image` missing and the PT-6 historical-bar skips) and 42 xfailed are unchanged from the implementer. I
did not re-run the 15 after the last small edit in isolation separately from the full suite; they are inside
the 4173.

## Findings
Reproduced:
- [minor] F1: `agents/macros.py` (planning view, unchanged) via `agents/lurk_spike_aware.py`: lurk-spk1 still
  dies on spikes in 2 of 156 runs, identical to the historical lurk. Repro: `run_one("tuning_ledge","D1Lb",
  "B","b4s1","spk1")` and `("validation_b","V7-2","B")` in `tests/lurk_spk1_qa_survey.py`. In both the kid is
  standing still and ends on a spike cell directly behind it (D1Lb: facing left at col 2, spike col 3, dies
  frame 81 after a `RIGHT` decision at 78; V7-2: facing right at col 7, spike col 6, dies frame 189 after
  `WAIT`). Not a careful step or climb forward, so outside the stated correction; the cause (turn or retreat
  onto the cell behind) is not attributed. Expected "ideally zero", actual 2 of 156 (1.3%). The Evaluation
  Specialist should decide whether this is acceptable for a training opponent. `baseline-4-spk1` does not
  die in the same two starts.
Unverified: I did not confirm the exact engine mechanism behind F1.

No blocker or major finding. Honest process note: the implementer's own tests never failed on the
historical lurk; the new tests do.

## Known limitations
Single seed (0); scripted bots with a stand-in or baseline-4-spk1 opponent are deterministic, so no seed
spread is measured. Dev starts only.

## Unresolved findings
F1 (minor).

## Requested next action
Evaluation Specialist: read branch `gate/LURK-SPK1-qa` and judge F1 and training suitability. Orchestrator
for Gate 3.

## Student decision required
none
