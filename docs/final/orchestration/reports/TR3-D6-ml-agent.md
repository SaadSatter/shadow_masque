---
handoff_id: HO-TR3-D6-ml-agent
task_id: TR3-D6
date: 2026-12-08 ET
from: ml-agent
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR3-D6.md@8f6c766 (main); DECISIONS-2026-11-28.md row 284@8f6c766 (and rows 280, 281, 282, 283); reports/TR3-RUNSPEC.md@c08d8d9 (ml/TR3-RUNSPEC); gate/LURK-SPK1-eval@566b18d (merged); experiment/scroll@25f7f06 (base)
source_branch: ml/TR3-D6
source_commit: 3cb750d (code and tests; the merge is e367e7f; this report is the commit after it)
reviewed_commit: n/a
verdict: n/a
scope: TR-3 run proposal for Saad's final approval (D6, #284 mix, trainer change as a draft, D8 timeline); nothing run
next_action: orchestrator takes sections 1 to 4 to Saad; independent QA and Evaluation Specialist checks of section 3.5 before any launch
student_decision_required: yes (section 7)
---

# TR3-D6: ml-agent report

Status: done. Proposal plus a draft trainer change with tests. I ran no training and no zero-update trainer call. I ran unit tests only (the only trainer calls are the existing-fixture style `train.train` runs with `ppo.update` stubbed out, `max_iters=1`, 30 frames, no optimiser step, as the TR-2-I, M2 and M5 tests already do). No H6/H7, `evaluation/heldout/**` not opened, no `--live`, `agents/rl/weights/**` not touched.

## 1. D6: the exact run

Not authorised. Everything below is what Saad would approve or change. The run is from a dedicated clean worktree of the **freeze commit** (to be named after QA and Evaluation sign off the wiring; call it `FREEZE_SHA`, a descendant of this branch, containing experiment/scroll@25f7f06, LURK-SPK1 and the trainer change; nothing else may change between the approval and the launch).

### 1.1 Command (copy-paste)

```
uv run --frozen --extra play --extra train python -m tools.rl.train_tr3 \
  --out tools/rl/logs/scroll-run-4 --seed 0 --seconds 5100 --workers 2 \
  --opponent-mix baseline-4-spk1=20,baseline-disguise-spk1=15,baseline-weapon-spk4=20,baseline-lurk-spk1=20,snapshot=25 \
  --redistribute-no-snapshot --broad-eval-every 25 --broad-eval-seeds 1
```

Differences from the TR-2 command (`RUN-scroll-run-3-record.md`): module `tools.rl.train_tr3` instead of `tools.rl.train` (same parser plus one flag; why in 3.2), the output directory, the five mix entries and the flag. Everything else is a flag or default of the TR-2 run.

Order of the kinds is the TR-2 order (scripted baseline, disguise, weapon, lurk, snapshot).

### 1.2 Config file contents

The trainer writes `tools/rl/logs/scroll-run-4/config.json` itself from `asdict(cfg)`. Expected content (TR-2 values from `scroll-run-3/config.json` as quoted in TR3-RUNSPEC 3.2; the only changed or added keys are marked):

| Key | Value | vs TR-2 |
| --- | --- | --- |
| seed | 0 | same |
| total_seconds | 5100.0 | same |
| episodes_per_iter | 16 | same |
| workers | 2 | same |
| hidden | [64, 64] | same |
| gamma / lam / lr / clip / epochs / minibatch / vf / ent | 0.995 / 0.95 / 0.0005 / 0.2 / 4 / 256 / 0.5 / 0.01 | same |
| snapshot_every / snapshot_pool / snapshot_prob | 5 / 6 / 0.5 (prob ignored under a mix) | same |
| eval_episodes / final_eval_seeds | 8 / 2 | same |
| shaping | true (+0.1 heart dealt, -0.1 heart lost, +0.05 disguise, terminal +/-1, draw 0) | same |
| fail_on_policy_error / diagnostics | true / true | same |
| broad_eval_every / broad_eval_seeds | 25 / 1 | same |
| max_iters / max_frames | null / null | same |
| opponent_mix | [["baseline-4-spk1", 20.0], ["baseline-disguise-spk1", 15.0], ["baseline-weapon-spk4", 20.0], ["baseline-lurk-spk1", 20.0], ["snapshot", 25.0]] | **changed (#284)** |
| redistribute_no_snapshot | true | **new key** (TR3Config) |
| opponent_rule | REDISTRIBUTE_RULE text (`tools/rl/train.py`) | **changed text** |
| out_dir | tools/rl/logs/scroll-run-4 | name |

The sealed `TrainConfig`, its `asdict` and `build_parser` have no new field and no new flag (existing tests pin them; they pass unedited).

### 1.3 Seed, budget, wall time

| Item | Value |
| --- | --- |
| Seed | 0 (`ppo.init_params(sizes, 0)`, main RNG `default_rng(0)`, mix stream `0 ^ 0x4D325F4D4958`). One seed, as TR-2; no multi-seed claim |
| Budget | `--seconds 5100` wall-clock cap, no iteration cap, 16 episodes per update, 2 workers. Course limit 5400 s |
| Wall time | TR-2 took 5,115 s end to end (5,107.9 s in the loop; RUN-scroll-run-3-record). Expect about 86 to 90 minutes including the final check. **Estimate, not a measurement.** TR-3 update count is unknown: TR-2 made 3,018 updates in the cap (about 1.7 s per update); TR-3 games against sword bots and a stalemating lurker may be longer, so I estimate 1,200 to 3,000 updates (TR3-PROPOSAL 4.2) |
| Machine | 10 cores, 24 GB RAM, Apple silicon, 551 GB free disk (measured now). TR-2 wrote 637 MB (snapshots, `games.jsonl`); expect similar. Nothing else may run during the run (#190, #197), including the full test suite and evaluation tools |
| Artifact | `tools/rl/logs/scroll-run-4/weights.json` (`sm-ppo-mlp-1`, 251-64-64-9), uncommitted. Version name `ppo-scroll-run-4`. Nothing is written under `agents/rl/weights/` by the run. A shipping copy exists only through a later Saad-approved integration brief that names the writer and path (F5). `ppo-scroll-run-3.json` (TR-2) is never touched |
| Preflight (before the clock) | One `max_iters=0` call is not needed: the same wiring is covered by the unit tests. I propose instead: (a) `git status` clean and `git rev-parse HEAD == FREEZE_SHA`; (b) `uv run --frozen --extra train pytest -q tests/test_TR3_D6_wiring.py tests/test_TR2I_lurk.py tests/test_M5_opponents.py tests/test_M2_opponent_sampling.py`; (c) `python -m tools.rl.train_tr3 --help` lists `--redistribute-no-snapshot`. If Saad prefers a trainer call as preflight, the approval brief must name it (a `max_iters=0` call is allowed under F6) |

### 1.4 Snapshot schedule and first-valid-snapshot rule

Existing code, unchanged (`train.py`, the `u % 5` block after each update):
- After update `u`, if `u % 5 == 0`, the current actor is appended to the pool (`ppo.actor_dict(params)`, a fresh copy) and the pool is cut to the last 6. Snapshot opponents are therefore 0 to 29 updates old, uniform over the pool, played greedily.
- **First valid snapshot = the learner as it stands after update 5.** Until it exists (the pool is empty while planning updates 1 to 5: 80 episodes), the redistribution of section 2 applies. From update 6 on the full weights apply.
- "Valid" here means "exists". The code has no extra check (for example, finite weights); the final check and `policy_errors` guard the run, and a non-finite actor would fail the policy-error check. If Saad wants an explicit finite-weights gate on the pool append, that is one more trainer change; I did not make it.
- Snapshots are hashed and logged (`snapshots.jsonl`, SHA-256) as in TR-2. The pool starts empty: no TR-2 weights enter it (TR3-PROPOSAL "not proposed").

### 1.5 Checkpoint selection method

There is none to choose between, as in TR-2: the trainer exports only the last weights (`checkpoint_chosen_by_score: false`) and keeps no intermediate checkpoint on disk apart from the snapshot pool contents (which are logged by hash and stored, but are not exported as candidates). "Selection by 12-10" is therefore a decision between two candidates, TR-3 final and TR-2, on development starts only:
- Both are run through the Evaluation Specialist's tool on the frozen commit, development starts only (the 40 dev starts, both seats, TR3-RUNSPEC 5.1), TR-2 control first, criteria fixed from the control before any TR-3 row.
- Never V7 duel starts, never H6/H7, never anything under `evaluation/heldout/**`, never the designated test opponents (baseline-weapon-spk2 and the historical bots are used only as out-of-sample **reports**, not for choosing between weights; there is only one TR-3 candidate, so nothing is tuned against them).
- If Saad wants real checkpoint selection (several TR-3 weights compared), the trainer needs a periodic checkpoint export (a further change, not made here, and a methodology change that needs his approval).

### 1.6 Acceptance criteria

TR3-RUNSPEC 5.3 stands (C1 to C8, pre-registered, TR-2 control on the same frozen engine, Wilson 95% intervals, any fail is a result, not a retry). Two changes for #283 and #284:

| # | Criterion | Rule |
| --- | --- | --- |
| C9 (new, #283) | Guard-sweep loops | In the same greedy and sampled dev-start games as C1 to C6, an episode is a **sweep-loop episode** if one guard is knocked down by the learner 20 or more times in the episode (the PT-7-p2-eval convention: TR-2 sweeps a guard 20+ times in 9 of 800 sampled episodes, was 2 before p2). TR-3's count of loop episodes must not exceed TR-2's on the same games (greedy and sampled reported separately, counts and rates, Wilson intervals), and TR-3's count of time-up draws that contain such a loop is reported. Higher than TR-2 on either mode is a fail of C9 and is reported to Saad; it does not by itself reject TR-3 for the other criteria. The Evaluation Specialist owns the exact detector (the knockdown events in the replay or `diag`); I did not write it |
| C7 (extended) | Training integrity | as TR3-RUNSPEC C7, plus: realised mix in the log within sampling noise of 26.7/20/26.7/26.7/0 for updates 1 to 5 and 20/15/20/20/25 from update 6, `opponent_substituted` empty in every row, `opponent_redistributed` equal to 16 for updates 1 to 5 and 0 after |
| C4 (adjusted) | Weapon-class | weapon-spk4 replaces spk3 as the in-sample sword bot; spk3 (a kind the trainer also wires, not in this mix) and spk2 are out-of-sample reports. spk4 caveats from the record: it also lunges a disguised rival it saw knocked down (PT-7-p2-qa2 N2) and changes stance before the lunge (N1); it is "validated" as far as PT-7-p2-qa2 ACCEPT WITH NOTES and PT-7-p2-eval go (STATUS 12-08). The orchestrator confirms that is the "final validated weapon bot" #284 requires; if not, the weapon entry reverts to `baseline-weapon-spk3=20` with no other change |

**TR-2 is the immutable fallback.** `agents/rl/weights/ppo-scroll-run-3.json` (SHA-256 `254690a8...6ebab`) is not touched by the run, `RIVAL_*` does not move until Gate 2, Gate 3 and Saad say so, and a failed or rejected TR-3 leaves the shipped rival exactly as it is. Test opponents and V7 starts are outside training (the mix names none of them; the 8 tuning starts and the 96-entry `TRAIN_COMBOS` are unchanged).

## 2. The #284 mix and its redistribution

| Phase | spk1 baseline-4 | disguise-spk1 | weapon-spk4 | lurk-spk1 | self-play (snapshot) |
| --- | --- | --- | --- | --- | --- |
| Pool non-empty (update 6 onward, #284) | 20 % | 15 % | 20 % | 20 % | 25 % |
| Pool empty (updates 1 to 5, first 80 episodes) | 26.67 % (20/75) | 20.00 % (15/75) | 26.67 % (20/75) | 26.67 % (20/75) | 0 % |

The redistribution is proportional across the scripted kinds, as #284 says. It is a **departure from the TR-2 recipe**, which kept the full weights and played an unavailable snapshot draw with baseline-4 (`NO_SNAPSHOT_RULE`, "the other weights are never renormalised", decision #203; in TR-2, 26 of 80 episodes of updates 1 to 5 were substituted that way). The departure is: (a) the first five updates draw from the rescaled scripted weights; (b) no baseline-4 substitution and no historical baseline in the mix at all; (c) `config.json` carries `opponent_rule = REDISTRIBUTE_RULE` instead of `NO_SNAPSHOT_RULE`; (d) the log gains `opponent_redistributed`. Scale: updates 1 to 5 are at most 80 of the run's episodes (about 0.2 % to 0.4 % of 1,200 to 3,000 updates; estimate). The in-run evaluation and final check still use the historical baseline-4 (logging only, as TR3-RUNSPEC 3.3; their numbers are not evidence), so TR-3's log is not comparable to TR-2's on those columns.

The draw uses one `rng2.random()` per episode in both phases (a different cumulative table, the same number of draws), so the mix stream is not shifted; this is a test (`test_redistribute_uses_one_mix_draw_per_episode_so_the_stream_is_not_shifted`). The TR-3 kind sequence is not the TR-2 sequence position by position (the weights differ); what is identical is the code path, and TR-2's draws are pinned by golden hashes.

## 3. Trainer change

### 3.1 Why it is needed
1. The trainer cannot name the new bots: `OPPONENT_KINDS` and `env.make_opponent` know only the historical ones. Without wiring the run cannot start (#280, #284).
2. #284 asks for proportional redistribution before the first snapshot. The existing rule substitutes baseline-4 and never renormalises (decision #203), so it needs a switch.
3. Not needed and not done: in-run evaluation against the new bots, new rewards, any encoder or PPO change.

### 3.2 Files (draft on `ml/TR3-D6`; nothing merged)
| File | Change |
| --- | --- |
| `tools/rl/env.py` | +`SPK_KINDS` (5 names), `specialist_opponent` accepts them, `make_opponent` builds a fresh controller per episode (lazy imports of `agents.spike_aware`, `hold_aware`, `lunge_aware`, `lurk_spike_aware`), all at `decision_every=6` (`EVERY`). `SPECIALIST_KINDS` is byte-identical |
| `tools/rl/train.py` | `OPPONENT_KINDS` and `SEALED_KINDS` byte-identical. `validate_sampling` accepts `OPPONENT_KINDS + SPK_KINDS`; `_plan` adds only the **named** spk kinds to the counter (a TR-2 mix still logs exactly the old five keys); `_plan` uses a second cumulative table with snapshot at weight 0 while the pool is empty, only when `getattr(cfg, "redistribute_no_snapshot", False)`; `REDISTRIBUTE_RULE`, `opponent_rule` and `opponent_redistributed` under that same condition |
| `tools/rl/train_tr3.py` (new, 50 lines) | `TR3Config(TrainConfig)` with `redistribute_no_snapshot: bool = False`; parser = `train.build_parser()` plus `--redistribute-no-snapshot`; same `main()` as the trainer. It is a separate module because four existing tests pin the `TrainConfig` field set and the parser option set (`test_M2_qa_independent.py`); adding the field there failed 13 existing tests when I tried it, so I moved it (no existing test edited) |
| `tests/test_TR3_D6_wiring.py` (new) | 25 tests, listed in 3.4 |
| merge of `566b18d` | `agents/lurk_spike_aware.py` and its tests and reports come in through merge commit `e367e7f`. One conflict, `evaluation/controllers.py`: both `LUNGE_AWARE` (from scroll) and `LURK_AWARE` (from LURK-SPK1) are kept, both factory branches present, the error-text tuple lists both. `git diff` shows the file differs from scroll only by the LURK additions |

Diff of the trainer files against `25f7f06`: `git diff 25f7f06 -- tools/rl/env.py tools/rl/train.py` (+50 -8 lines). Scale: about 58 changed lines in the trainer, 50 in the new module, 205 lines of tests.

### 3.3 Nothing else changed (diffs empty)
```
git diff 25f7f06 --stat -- agents/rl tools/rl/ppo.py tools/rl/diagnostics.py tools/rl/provenance.py \
  pop agents/macros.py agents/spike_aware.py agents/hold_aware.py agents/lunge_aware.py \
  agents/lurk_baseline.py agents/versus_baseline.py
(no output: empty diff)
```
So PPO hyperparameters (`ppo.py`, `TrainConfig` defaults and `asdict`), the reward (`RewardConfig` in `env.py` is outside the hunks), the architecture and the encoder (`agents/rl/**`), the observation and action contract, the engine (`pop/`) and the five bot files are byte-unchanged relative to experiment/scroll. The `config.json` diff against TR-2 is the mix, the redistribute flag and the output directory.

### 3.4 Tests (failing first, then passing)
Written before the code: `tests/test_TR3_D6_wiring.py` with `env.SPK_KINDS` missing, then 21 failed and 4 passed (the 4 were the checks of unchanged behaviour). After the change: `25 passed`. A first attempt that put the flag in `TrainConfig` made 13 existing tests fail (config and parser pins); that is why `train_tr3.py` exists. Coverage:
1. Registration: five kinds resolve, fresh controller each call, name equals kind, executor cadence 6, kind `scripted`; spk2 and unknown names still rejected.
2. Short fixed-policy rollout (WAIT-only seat) against each of the five opponents ends without error (240 frames, no optimiser step).
3. Provenance: `opponent_sha` is None for the five scripted kinds.
4. Hidden information: source scan that none of the five bot modules (and `lurk_baseline`) imports `pygame`, `evaluation`, `tools` or the engine and runner modules.
5. TR-2 unchanged: golden plan hashes for the TR-2 mix with and without a pool (computed at `e367e7f` before the change), same five counter keys in the same order, the old tuples unchanged; the default config and a TR-2 mix log row gain no keys; `TrainConfig` has no new field and the sealed parser has no new flag.
6. TR-3 mix: counter keys, shares over 20,000 episodes within 1.5 points of 20/15/20/20/25, historical kinds never drawn.
7. Redistribution: flag off substitutes as before; flag on with an empty pool gives 26.7/20/26.7/26.7 over 30,000 episodes (tolerance 1.2 points) and nothing substituted; flag on with a pool equals the flag-off plan exactly; the mix stream is not shifted; the validator rejects a snapshot-only mix; CLI flag parses; `config.json` and log row carry the rule text and `opponent_redistributed = 16`.

### 3.5 Independent checks required before launch
1. **QA (Gate 1)**, on `FREEZE_SHA`: re-derive the golden plan hashes at `25f7f06` (checkout, run the TR-2 plan, expect `c630ed347f9b7ded` and `107d5145c5b7eb72`); re-run the four existing pinned files (M2, M2-QA, M5, TR2I) unedited; confirm the diffs of 3.3 are empty; read `train.py` hunks above; run the full suite once; check that `python -m tools.rl.train` (the TR-2 module) is behaviourally unchanged (`--help`, config shape).
2. **Evaluation Specialist (Gate 2)**, because it is an opponent and training-methodology change: methodology of the departure (section 2), the choice of weapon-spk4 and its two caveats, the C9 detector and thresholds, the TR-2 control protocol, the claim limits of TR3-RUNSPEC 5.4. Neither implements.
3. **Orchestrator (Gate 3)**: freeze commit named, Saad's explicit approval of the exact run (section 1.1) recorded with the SHA, machine idle.
Neither check has been done; I claim nothing about them.

## 4. D8 timeline (proposal; all times ET; estimates, not measurements)

Today is Tue 2026-12-08 evening. PT-7 p2 is merged in the base (#284: PR #79, 25f7f06), so the earlier dependency on p2 acceptance is cleared; what remains is the wiring gates and the control.

| When | Event | Condition | If not |
| --- | --- | --- | --- |
| Tue 12-08 night | This branch pushed; orchestrator briefs QA and Evaluation Specialist on 3.5 (parallel, read-only for the code) | | |
| Wed 12-09 08:00 to 10:30 | QA Gate 1 and Evaluation Gate 2 on the wiring; orchestrator names `FREEZE_SHA`; Saad approves the exact run | both ACCEPT or ACCEPT WITH NOTES, no open finding on the draft | any rejection: one fix cycle; a second failure stops the line (CLAUDE.md) |
| **Wed 12-09 about 10:30 to 12:00** | **Train**: launch from a clean worktree of `FREEZE_SHA` after the preflight of 1.3; run ends about 12:00 to 12:15 (5,115 s plus final check). Machine otherwise idle: no suite, no evaluation, no playtest that loads the CPU | approval recorded; disk checked (551 GB free) | a start later than about 15:00 pushes the evaluation into the night; later than 12-09 evening makes internal G4 unreachable and the fallback is TR-2 |
| Wed 12-09 about 13:00 to 17:00 | TR-2 control on the frozen engine and TR-3 evaluation, dev starts, one process at a time (the control may also run earlier, before the launch, but not during training). Criteria numbers fixed from the control before any TR-3 row | `weights.json` present, no `weights.failed.json`, `policy_errors` 0 | a failed run is a result; a second run needs a new approval and does not fit the calendar |
| Wed 12-09 evening | **Playtest window A**: human playtest on the shipped TR-2 rival and the final engine (p2 guards, spk bots) while no job runs; observations only | machine free | |
| **Thu 12-10** | **Select**: QA Gate 1 and Evaluation Gate 2 on the TR-3 result (C1 to C9); one verdict per criterion; recommendation TR-3 or TR-2; Saad's decision by Thu evening | | any fail: TR-2 ships, TR-3 documented as an experimental artifact |
| Thu 12-10 afternoon | **Playtest window B**: TR-3 candidate through the rival interface (not integrated), while the evaluation reads are running only if CPU load is low | | |
| **Fri 12-11** | **Internal G4**: integration brief (weights file, `RIVAL_*`, bundle, docs, rollback to `254690a8...6ebab`) only if Gate 3 and Saad approved; otherwise internal G4 with TR-2 | | |
| Sat 12-12 to Sun 12-13 | Playtest window C, final docs sync (DOCS-PT9), regression tests on the integrated build | | |
| **Mon 12-14 23:59** | Official G4 submission | | |

Margin: if the launch holds on Wed 12-09 before noon, selection on 12-10 and internal G4 on 12-11 each have about one day of slack. All durations are my estimates (evaluation 1 to 2 h per policy from TR3-RUNSPEC 4). A single scratch run only (#284); no second run is planned.

## 5. Acceptance criteria to evidence

| # | Brief item | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | D6 exact: command, config, seed, budget, wall time, snapshots, first-valid rule, selection, acceptance incl. #283, TR-2 fallback | Yes | section 1 |
| 2 | Mix per #284 and proportional redistribution (resulting %) as departure | Yes | section 2 |
| 3 | Trainer change: why, files, diff, tests failing then passing, LURK-SPK1 merged from 566b18d, hyperparameters/reward/architecture/contract byte-unchanged, QA and Eval checks | Yes | sections 3.1 to 3.5; commits `e367e7f` (merge) and `3cb750d` (code and tests) |
| 4 | D8 timeline 12-09 train, 12-10 select, 12-11 internal G4, 12-14 official, with playtest windows | Yes | section 4 |
| 5 | No training, no smoke beyond unit tests, no H7/heldout/--live | Yes | header; the only trainer calls are the stubbed unit-test fixtures |

## 6. Tests run
```
uv run --frozen --extra train pytest -q tests/test_TR3_D6_wiring.py tests/test_M2_opponent_sampling.py tests/test_M2_qa_independent.py tests/test_M5_opponents.py tests/test_M5_qa_independent.py tests/test_TR2I_lurk.py tests/test_M3Fc_qa_independent.py tests/test_ML_SD1_6_replay_logging.py
133 passed in 24.63s
uv run --frozen --all-extras pytest -q -rfs      (once, on the committed tree 3cb750d)
7 failed, 4308 passed, 71 skipped, 49 xfailed, 10 warnings in 824.82s (0:13:44)
(the 7 failures are explained in section 7, item F1; I re-ran those files to name them, because the full-run output was cut to its last lines)
```

## 7. Findings and decisions for Saad
- **F1 [major for the gate, expected]** The full suite shows 7 failures, none in new code. I did not edit any existing test. Reproduced by file:
  - 4 are existing tests that pin the trainer as unwired, which the wiring necessarily contradicts: `tests/test_lurk_spk1_bot.py::test_historical_files_are_byte_identical_to_the_base[tools/rl/env.py]` and `[tools/rl/train.py]` (BASE 8babd41 blob compare), `::test_nothing_historical_or_trained_imports_the_new_bot` (no `tools/rl` file may mention `lurk_spike_aware`; `env.py` now imports it lazily; the trainer may not import `evaluation`, so there is no other route), and `tests/test_pt7_p2_guard_hearts.py::test_tr2_locked_pipeline_is_byte_identical_to_the_base` (`git diff BASE HEAD -- agents/rl tools/rl ...` must be empty). Proposed edits for an approved bug-fix task (same pattern as #281 and #282): drop `tools/rl/env.py` and `tools/rl/train.py` from `LOCKED` and exclude `tools/rl` from the import scan in the first file; pin `tools/rl` in the second to `25f7f06` plus this branch instead of the old base. The M2, M5 and TR2I pins, which guard the TR-2 draws and config shape, pass unedited.
  - 3 are `tests/test_lurk_spk1_qa.py::test_the_historical_lurk_does_die_there_so_the_test_above_is_red_on_it[validation_b-V7-8-A]`, `::test_spk1_dies_on_spikes_strictly_less_than_the_historical_lurk` and `::test_lurking_is_otherwise_unchanged_most_traces_are_identical_and_every_diff_is_spike_related`. They fail on the bare merge `e367e7f` too (checked in a temporary detached worktree, before any trainer change), so they come from LURK-SPK1 (566b18d, written on the pre-p2 engine) meeting the final engine in scroll, not from the wiring. Not diagnosed further; likely stale expectations. They test the bot, so the orchestrator should route them to QA or the bug-fix agent before the freeze; if they are real, spike behaviour of `baseline-lurk-spk1` on the final engine needs a look before it is a training opponent.
- [minor] The flag lives in `tools/rl/train_tr3.py`, not in `train.py`, to avoid editing four existing test files that pin the config and parser. Alternative if Saad prefers one entry point: add the field and flag to `TrainConfig` and `build_parser` and approve the edit of the pinned tests (13 assertions across `test_M2_qa_independent.py` and neighbours). I recommend the current route.
- [minor] The in-run evaluation, final check and `train_win_rate_vs_baseline` still use the historical baseline-4 (`None` under this mix); not evidence and not comparable to TR-2.
- [minor] "First valid snapshot" has no finite-weights check; stated in 1.4.
- [minor] There is no checkpoint selection among TR-3 weights, only TR-3 versus TR-2 (1.5).
- [for the orchestrator] Confirm weapon-spk4 is the "final validated weapon bot" #284 conditions on (1.6). The Evaluation record I could read says ACCEPT WITH NOTES on PT-7-p2-eval and PT-7-p2-qa2; I did not open those reports.
- [for the orchestrator] Wall-time and update-count figures are estimates; the dates in section 4 are mine.

| ID | Question for Saad |
| --- | --- |
| D6 | Approve the exact command of 1.1 and the freeze commit once named, with the preflight of 1.3 |
| D8 | Approve the section 4 timeline |
| T1 | Approve the trainer change (`train_tr3.py` route) and the departure of section 2 |
| C9 | Approve the sweep-loop criterion as stated in 1.6 (fail does not reject TR-3 alone; it is reported) |
| W | Confirm weapon-spk4 at 20 % or revert to spk3 |

## Known limitations
No run, so every behaviour in the run (shares, update count, wall time, stalemates against the lurker and spk4 on the final engine) is untested at scale. The shares are tested on the planner only, by sampling 20,000 to 30,000 draws. I did not open the PT-7-p2 or SPK4 reports. The rollout test is a smoke (WAIT-only seat, 240 frames), not a validation of the bots; validation is LURK-SPK1-qa/eval and the SPK4 gates.

## Unresolved findings
None beyond section 7.

## Requested next action
Orchestrator: take sections 1 to 4 and the table in section 7 to Saad. Brief QA (Gate 1) and the Evaluation Specialist (Gate 2) on `ml/TR3-D6` per 3.5 in parallel. No launch until `FREEZE_SHA` exists and Saad has approved the exact run.

## Student decision required
Yes: section 7 table. Not answered here.
