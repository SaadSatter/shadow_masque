---
handoff_id: HO-TR3-RUNSPEC-ml-agent
task_id: TR3-RUNSPEC
date: 2026-12-08 ET
from: ml-agent
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR3-RUNSPEC.md@85c06ad (main); docs/final/orchestration/agents/ml-agent.md@ec19fac (main); reports/TR3-PROPOSAL.md@125cf78 (ml/TR3-PROPOSAL); DECISIONS-2026-11-28.md rows 197, 204, 267, 268, 281 (origin/main @85c06ad); TR-2 run logs read-only (config.json, summary.json, log.jsonl, games.jsonl, snapshots.jsonl) at /Users/saadsatter/Classes/AI_Pract_Building_Games/sm-run-88e9978/tools/rl/logs/scroll-run-3
source_branch: ml/TR3-RUNSPEC
source_commit: 8babd41 (origin/experiment/scroll; base, report-only task)
reviewed_commit: n/a
verdict: n/a
scope: exact TR-3 run specification for Saad's D6/D8 approval; nothing run, nothing implemented
next_action: orchestrator takes sections 1 to 5 to Saad; no wiring merge, no run until his explicit approval
student_decision_required: yes (section 6)
---

# TR3-RUNSPEC: ml-agent report

Status: done. Specification only. I ran no training of any size (no zero-update trainer call, no timing rollout), no tests, no H6/H7, `evaluation/heldout/**` not opened, no `--live`, no weights written. What I did run: `git` reads, `sed`/`grep` over the trainer code, and a read-only Python pass over the TR-2 `log.jsonl` and `games.jsonl` (counting rows). Every forward number is labelled an estimate. The only file added is this report.

Reading note: `decision_every`, reward, encoder and the network are not touched anywhere in this spec. Saad's #281 constraint "preserve the reward, architecture and training settings" holds: section 3.2 lists the full configuration diff and it is the opponent mix, the output directory and the commit, nothing else.

## 1. Why baseline-weapon-spk3 gets only 10% (Saad's #281 question)

### 1.1 The honest answer first
The 10% is not derived from any measured weakness. It was inherited. Saad approved 25/15/10/50 in #204 as "proposed weights, not an approved final training configuration" (the M5 report notes the weapon share was kept smaller because the weapon specialist's difference from baseline-4 is narrower, "throw-only", and says "I have no evidence that favours" 12.5%). TR-2-I then reduced self-play from 50 to 30 and added lurk 20, leaving baseline 25, disguise 15 and weapon 10 untouched (`config.json` of scroll-run-3). TR3-PROPOSAL kept the proportions one-for-one so that only the opponents' behaviour changes. The weakness against sword bots (TR-2 0.312 / 0.338 / 0.362 against weapon-spk1/2/3, PT-7-p1-eval Table 1, quoted in TR3-PROPOSAL F1) was measured on 2026-12-08, after the weight was chosen. So 10% was never reasoned against that weakness; that is the part of Saad's question the evidence answers with "it was not".

### 1.2 What the evidence says about whether more exposure would help
Evidence, from the TR-2 logs (stochastic training policy, the last 20% of `games.jsonl`, 9,657 games, historical bots on the old engine):

| Opponent kind | Games | Wins | Draws | Losses | Mean frames |
| --- | --- | --- | --- | --- | --- |
| baseline-weapon | 933 | 912 | 4 | 17 | 739 |
| baseline | 2,427 | 2,373 | 13 | 41 | 724 |
| baseline-disguise | 1,431 | 1,400 | 10 | 21 | 684 |
| baseline-lurk | 1,905 | 1,781 | 64 | 60 | 939 |
| snapshot (self-play) | 2,961 | 753 | 1,356 | 852 | 2,848 |

(The win/loss columns are the learner's, computed by comparing `outcome` with `learner_seat`.)

1. By the end of TR-2's training the learner beat the historical weapon bot 97.8% of the time, the same as the other scripted bots. Under-exposure to the weapon bot was not a binding limit on the old engine; the gap appeared when the engine and the bot changed.
2. The 0.31 to 0.36 figure is a result on a different engine (PT-7 p1 disarm roll, a changed spike rule) against a different bot (spk3 holds back on rising rivals). TR-2 has never played one game under the roll. Any training exposure to the roll is new to it, whatever the weight; the open question is only the rate of signal.
3. Rate of signal: 10% of 16 episodes is 1.6 weapon games per update. At TR-2's realised pace (3,018 updates) the weapon share played was 4,678 games (9.7%). On the revised engine the update count may differ (TR3-PROPOSAL 4.2 estimate 1,200 to 3,000 updates); at 1,200 updates that is about 1,900 weapon games. Not small in absolute terms, but I cannot show it is enough. I have no measurement of the learning rate per weapon episode.
4. The other three scripted kinds also use the sword. The aggregate numbers imply the non-weapon spk bots (baseline-4-spk1 and disguise-spk1) are beaten about 52% (164 total wins minus 81 weapon wins, over 160 games; my arithmetic from the reported figures, not a re-measurement). So the weapon bots are about 18 points harder, and the lurk bot is not in that evaluation at all. This supports "the weapon class deserves attention"; it does not show a 10% share is why.
5. Cost: a weapon game is short (739 frames) and self-play games are long (2,848 mean, 46% drawn). Update wall time is dominated by self-play, not by scripted games. A higher weapon share would not cost wall clock; if anything the other way.
6. Self-play also contributes sword exposure: the snapshot opponents are learner copies, and after PT-7 p1 they will learn the roll as the learner does. I did not measure how often snapshots arm and strike.

Conclusion for Saad: keep 10% for run A (primary recommendation, as in the "accept in principle" answer), because (a) it keeps one change group relative to TR-2 (engine plus opponent behaviour), (b) there is no evidence under-exposure is the cause, and (c) the first test of whether weapon exposure matters is the pre-registered weapon-class criterion in section 5 (C4). The alternative below is held ready, decided after A.

### 1.3 Alternative weighting, W20, and its risks
Proposal: `baseline-4-spk1=15, baseline-disguise-spk1=15, baseline-weapon-spk3=20, baseline-lurk-spk1=20, snapshot=30` (10 points moved from baseline-4-spk1 to weapon-spk3; lurk keeps its share because it is new and has no history). Same CLI order, so kind-draw positions still match TR-2.

Risks:
1. Confound: a second change inside the comparison to TR-2 (the mix is already changed by substitution). If A is trained at 10% and B at 20%, B versus A isolates the weight, but only if A exists. A single run at 20% cannot say which of the three changes mattered.
2. In-sample inflation: spk3 enters training; spk2 and spk1 weapon bots play nearly the same game (TR3-PROPOSAL section 7: three bots, true n about 40), so more weapon exposure makes the weapon rows of the evaluation closer to in-sample. #281 keeps spk2 out of training; with W20 its out-of-sample value as a check weakens further.
3. Narrower teacher: spk3 holds back on rising rivals (`agents/hold_aware.py` docstring: removes rival knockdown chains). A policy tuned to that restraint may do worse against bots that do chain knockdowns. Moving exposure from baseline-4-spk1 reduces the most general teacher. The largest TR-2 failure on the PT-6 engine was spike deaths (562 of its losses, mostly early frames 39 to 81 in three starts); baseline-4-spk1 shares the spike behaviour of the rest, and the spike lesson is learned from the scripted opponents too, but I have no per-kind attribution.
4. Stalemate risk: the hold-back bot can produce more time-up draws against a policy that does not close; a larger share of such games is more draws in training (3,600-frame games, slower updates) and a stalemate-prone policy. Unmeasured.
5. Variance: 3.2 versus 1.6 weapon games per update does not remove the noise per update (a binomial of 16 draws).
6. Process: it is an opponent-mix change; per #197 and #281 it needs Saad's explicit approval and the Evaluation Specialist's methodology review before a run.

Decision rule I propose to pre-register: W20 (run B) is considered only if A fails C4 (weapon-class non-regression) or the weapon rows are the only failing rows, and only if the calendar of section 4 still holds. I do not propose running A and B at once (TR3-PROPOSAL D4 stays optional and is not part of this spec).

## 2. Self-play opponent selection and snapshot/checkpoint strategy (exactly as TR-2)

All of it is existing code, unchanged for TR-3. Cited at the base 8babd41 of `origin/experiment/scroll`; `tools/rl` is byte-identical to 88e9978 (the TR-2 run commit) except for an 8-line addition in `agents/rl/policy.py` (`git diff --stat 88e9978 origin/experiment/scroll -- tools/rl agents/rl/encoder.py agents/rl/policy.py agents/macros.py`).

1. **Config (TR-2 `config.json`, unchanged):** `snapshot_every 5`, `snapshot_pool 6`, `snapshot_prob 0.5` (ignored when a mix is set; still validated, `tools/rl/train.py:91-105`).
2. **Pool update (`train.py:405-409`):** after update number `u` (after the PPO step, the eval episodes and the log row), if `u % 5 == 0` the current actor is appended as `ppo.actor_dict(params)` (a fresh copy as nested Python lists, `ppo.py:154-159`, so later updates cannot change it) and the pool is cut to the last 6. The pool therefore holds the learner as it was after updates u, u-5, ..., u-25: self-play opponents are between 0 and 29 updates old.
3. **Kind draw (`_plan`, `train.py:107-150`):** for each of the 16 episodes of an update, one `rng2.random()` against the cumulative weights, in the order the kinds are given on the command line. `rng2 = np.random.default_rng(seed ^ 0x4D325F4D4958)` (`MIX_STREAM_XOR`, `train.py:88, 293`). The learner's seat and start pair come from `_combo(i)` by episode index, not from an RNG.
4. **Snapshot selection (`train.py:137-138`):** if the draw is `snapshot` and the pool is non-empty, `pool[int(rng2.integers(len(pool)))]`: uniform over the pool, one extra draw from `rng2` per snapshot game. The opponent plays greedily: `env.make_opponent` wraps `PolicyMacro(net)` in a `MacroController` with no sampler, so it takes the argmax (`env.py:157-160`; `agents/rl/policy.py:120-132`, sampler `None` keeps the greedy path).
5. **No snapshot yet (`NO_SNAPSHOT_RULE`, `train.py:84-87`; `_plan` line 134-136):** while the pool is empty, a `snapshot` draw is played by baseline-4 (`baseline`, the historical one in TR-2; see 3.4 for what changes in TR-3) and the other weights are never renormalised. Log keys `opponent_sampled`, `opponent_mix`, `opponent_substituted`, `snapshot_pool_size` record it.
6. **Observed in the TR-2 log (3,018 updates):** sampled shares baseline 25.1%, snapshot 30.0%, disguise 15.0%, weapon 9.7%, lurk 20.2%; first non-empty pool at update 6; 26 snapshot draws substituted, all in updates 1 to 5; pool size 6 from the sixth snapshot onward.
7. **Checkpoint strategy:** none beyond the above. The exported weights are the last weights of the run (`ppo.export_json(params, out/"weights.json")`, `train.py:426`); `checkpoint_chosen_by_score` is `false` in `summary.json`. No best-of selection, no snapshot of the final learner is evaluated in place of the last weights. Snapshots are stored by SHA-256 under `snapshots/` with `snapshots.jsonl` (provenance logging, ML-SD1-6; 637 MB for TR-2).
8. **Differences for TR-3:** the pool starts empty (no TR-2 weights enter it, per the proposal's "not proposed" list), so the snapshot opponents are TR-3's own earlier selves. Everything above is otherwise identical, and `--workers 2` keeps the per-worker episode order the same.
9. **What I could not measure:** how often self-play games are stalemates in TR-3. In TR-2 they were 46% draws in the last 20% (table above); with the roll the share may differ. Logged per update in `diag` (`stalemates`, `by_opponent`).

## 3. D6: the exact run

Not authorised; this is the specification Saad would approve or change. Nothing below was run.

### 3.1 Command (exact)
From a dedicated clean worktree of the frozen commit (as `sm-run-88e9978` was for TR-2), with the freeze commit recorded in `config.json`/`summary.json` (`"commit"` is written by the trainer):

```
uv run --frozen --extra play --extra train python -m tools.rl.train --out tools/rl/logs/scroll-run-4 --seed 0 --seconds 5100 --workers 2 --opponent-mix baseline-4-spk1=25,baseline-disguise-spk1=15,baseline-weapon-spk3=10,baseline-lurk-spk1=20,snapshot=30 --broad-eval-every 25 --broad-eval-seeds 1
```

This is the TR-2 command (RUN-scroll-run-3-record.md "Command (exact)") with the output directory and the four opponent names changed. Order of kinds in `--opponent-mix` is load-bearing: it is the same positional order as TR-2 (scripted baseline, disguise, weapon, lurk, snapshot), so with seed 0 the per-episode kind sequence and the self-play draws are the same code path as TR-2 (by reading `_plan`; I did not run it).

| Item | Value |
| --- | --- |
| Seed | 0 (init `ppo.init_params(sizes, 0)`, main RNG `default_rng(0)`, mix stream `0 ^ 0x4D325F4D4958`) |
| Budget | `--seconds 5100` wall-clock cap (course limit 5400 s); stops on `time_cap`; no iteration cap (`max_iters` null). The run took 5,115 s end to end in TR-2 (5,107.9 s in the loop). Expect about 86 to 90 minutes including the final check; estimate of updates 1,200 to 3,000 (TR3-PROPOSAL 4.2), not a measurement |
| Workers | 2 (decision #197: any increase needs throughput evidence). No concurrent run, no concurrent full test suite |
| Episodes per update | 16 (default) |
| Output dir | `tools/rl/logs/scroll-run-4/` (uncommitted, never in `agents/rl/weights/`) |
| Artifact | `scroll-run-4/weights.json` (`sm-ppo-mlp-1`, 251-64-64-9). Version name: **TR-3, `ppo-scroll-run-4`**; the shipping copy `agents/rl/weights/ppo-scroll-run-4.json` is a byte copy of `weights.json` made only by a separate Saad-approved integration brief that names the writer and the path (F5). TR-2's `ppo-scroll-run-3.json` (SHA-256 254690a8...6ebab) is never touched and `RIVAL_*` does not move until Gate 2 and Saad say so |
| Weights written by the run itself | None under `agents/rl/weights/`. If `final_check` fails, the trainer renames to `weights.failed.json` and the run is a failure |
| Logging | `log.jsonl` per update (including `diag`, `opponent_sampled`, `opponent_mix`, `opponent_substituted`, `snapshot_pool_size`, entropy, `broad_eval` every 25 updates), `config.json`, `summary.json` (with `commit`, `weights_sha256`, `policy_errors`, `stopped`, `checkpoint_chosen_by_score: false`), provenance (`games.jsonl`, `snapshots.jsonl`, `snapshots/`). 637 MB for TR-2: confirm free disk beforehand |
| Run record | A `RUN-scroll-run-4-record.md` like `RUN-scroll-run-3-record.md`: exact command, freeze SHA, start/end time, load, exit code, SHA-256 of `weights.json`, the preflight outputs |
| Preflight (before the clock starts, zero optimiser steps) | `max_iters=0` trainer call, parse the mix, assert that all four names resolve and that a short fixed-policy rollout against each new opponent ends without error. Allowed under F6, but it is a step the approval brief should name, as it is a trainer call |

### 3.2 Full configuration diff against TR-2 (`config.json` of scroll-run-3)

| Field | TR-2 | TR-3 | Changed? |
| --- | --- | --- | --- |
| seed | 0 | 0 | no |
| total_seconds | 5100.0 | 5100.0 | no |
| episodes_per_iter | 16 | 16 | no |
| workers | 2 | 2 | no |
| hidden | [64, 64] | [64, 64] | no (architecture 251-64-64-9) |
| gamma / lam / lr / clip / epochs / minibatch / vf / ent | 0.995 / 0.95 / 0.0005 / 0.2 / 4 / 256 / 0.5 / 0.01 | same | no |
| snapshot_every / snapshot_pool / snapshot_prob | 5 / 6 / 0.5 (ignored under a mix) | same | no |
| eval_episodes / final_eval_seeds | 8 / 2 | 8 / 2 | no |
| shaping | true (+0.1 heart dealt, -0.1 heart lost, +0.05 disguise, terminal +/-1, draw 0) | same | no |
| fail_on_policy_error / diagnostics | true / true | same | no |
| broad_eval_every / broad_eval_seeds | 25 / 1 | 25 / 1 | no |
| opponent_mix | baseline 25, baseline-disguise 15, baseline-weapon 10, baseline-lurk 20, snapshot 30 | baseline-4-spk1 25, baseline-disguise-spk1 15, baseline-weapon-spk3 10, baseline-lurk-spk1 20, snapshot 30 | **yes (D2, #281)** |
| opponent_rule text | NO_SNAPSHOT_RULE | same text | no |
| out_dir | tools/rl/logs/scroll-run-3 | tools/rl/logs/scroll-run-4 | yes (name) |
| commit (in summary) | 88e9978 | the freeze commit | yes (engine: PT-6, PT-7 p1, pickup, p2; and the wiring) |

Not changed: reward values, the 8 tuning starts and the 32/64 combos (`TRAIN_COMBOS`), the 251-feature encoder, the 9-slot vocabulary with `RIG_TRAP` masked (#191), the 6-frame cadence, spike and guard rules for the learner (the learner's macro expansion keeps the locked planner, #264.2/#267/#268). Per #281 spk2, the historical bots and V7 duel starts are not in the mix.

### 3.3 In-run diagnostics that change meaning (logging only; flagged so no one reads them as TR-2 continuity)
- `eval_vs_baseline_tuning`, `win_rate_vs_baseline_tuning`, the broad eval and `final_check` use `env.baseline_opponent()`, the **historical** baseline-4 (`train.py:351, 387-390`, `final_check` at 247). On the revised engine that bot steps onto spikes (TR3-PROPOSAL F4/F5), so those win rates are not comparable to TR-2's 128/128 and are never evidence (section 5). I propose leaving them unchanged (they are logging, not part of training); changing them is optional and not needed for the run.
- `train_win_rate_vs_baseline` (`train.py:344`) counts only episodes whose opponent kind is exactly `"baseline"`; under the TR-3 mix that kind is absent, so the field will be `None` in every row (expected, not an error). Per-opponent results are in `diag.by_opponent`.

### 3.4 Trainer wiring for the spk opponents (code change to be reviewed; NOT implemented)

Scope: `tools/rl/env.py` and `tools/rl/train.py`, plus a new test file `tests/test_TR3_wiring.py`. No change to `agents/rl/**` encoder/policy, reward, `ppo.py`, or the existing agents' files. The lurk class comes from the LURK-SPK1 task (new file under `agents/`), which must be independently validated first (section 4, #281).

1. `tools/rl/env.py`
   - Add `SPK_KINDS = ("baseline-4-spk1", "baseline-disguise-spk1", "baseline-weapon-spk3", "baseline-lurk-spk1")`. Keep `SPECIALIST_KINDS` as it is.
   - `specialist_opponent(kind)` accepts `SPECIALIST_KINDS + SPK_KINDS` (dict `{"kind": kind}`).
   - `make_opponent(opp)`: four new branches, each importing lazily and building a fresh controller per episode like the existing ones: `baseline-4-spk1` to `agents.spike_aware.make_spike_aware_baseline()`; `baseline-disguise-spk1` to `make_spike_aware_disguise()`; `baseline-weapon-spk3` to `agents.hold_aware.make_hold_aware_weapon()`; `baseline-lurk-spk1` to LURK-SPK1's factory. All four default `decision_every=6` (equal to `EVERY`); assert it in the test.
2. `tools/rl/train.py`
   - Leave `OPPONENT_KINDS` (5 entries) and `SEALED_KINDS` byte-identical: three existing tests pin it (`tests/test_TR2I_lurk.py:154`, `tests/test_M5_opponents.py:35`, `tests/test_M2_opponent_sampling.py:104`), and `test_M2_qa_independent.py:133` pins the counter's key set. No edits to existing tests are needed on this route.
   - `validate_sampling` accepts `OPPONENT_KINDS + env.SPK_KINDS`.
   - In `_plan`, the non-default-mix counter is `{k: 0 for k in OPPONENT_KINDS}` plus any `SPK_KINDS` named in `cfg.opponent_mix`. A TR-2-style mix therefore logs exactly the old five keys; the TR-3 mix logs the five old keys at 0 plus the four new ones. (If Saad prefers a simpler diff that pins `opponent_mix` to the kinds named, the existing pinned tests need an approved edit; I recommend the additive route above.)
   - `_plan`'s `else: opp = env.specialist_opponent(kind)` already routes any non-`baseline`/`snapshot` kind; no other branch change. The `snapshot` with empty pool still falls back to `env.baseline_opponent()`: **an explicit decision for Saad (S1 below)**: during updates 1 to 5 (26 of 80 episodes in TR-2) the substitute is the historical baseline-4, not the spk1 bot; I recommend `baseline-4-spk1` for consistency with the mix, a one-line change of `env.baseline_opponent()` use in that branch, and say so in the config text. This is a change of `NO_SNAPSHOT_RULE`'s wording and an extra kind drawn only in the first five updates.
   - CLI: no flag change; `--opponent-mix` already parses `kind=weight` with hyphens. Help text lists the kinds.
3. Tests (failing first, targeted, no full-suite until the end):
   - Registration: all four names resolve through `make_opponent`, return a fresh controller each call, and play a short fixed-policy rollout without error.
   - Default golden (as TR-2-I did): with no flags and with the TR-2 mix, `plan_opponents` output and `train.py` log keys byte-identical to the base (the existing M2/M3/TR2I tests keep passing unedited).
   - Frequencies: on a fixed seed with zero-update `_plan` calls, the four new kinds are drawn at the stated proportions, and the kind sequence for the TR-3 mix equals the TR-2 mix's sequence position by position (same weights order).
   - Hidden information: a source scan that no module imported by the four kinds reads `GameState`, the engine or the seed (the `evaluation/pt7_p1_probe.py` pattern) and a test that each consumes only `obs` and `legal`.
   - Provenance: `prov.opponent_sha` returns None for scripted kinds including the new ones; `games.jsonl` records `opponent_kind` as the new names.
4. Review path: Tech Lead or QA reviews the diff; Evaluation Specialist (Gate 2) for the opponent change; neither implements. Estimated size: about 40 lines of code and 150 lines of tests; unmeasured.

## 4. D8: go/no-go against G4, and dependency on PT-7 p2

Dates in the repository: STATUS says internal target Friday 2026-12-11 (`STATUS.md`, "G4 = Fri 2026-12-11 (confirmed)"); decision #215 (STATUS 2026-12-05) says "internal target Dec 11; official G4 Dec 14 23:59; G5 Dec 18", official main at 939a445. I use both and have not verified either against the course site. Today is Tuesday 2026-12-08. Everything below is a proposal for the orchestrator; the dates are estimates I cannot check against the part 2 schedule.

**Dependency on PT-7 p2.** The run trains on the final engine. PT-7-p2-impl was dispatched 2026-12-08 from 8babd41 (brief: guards with 2 hearts, about 40 lines of engine change per PT-7-p2-prep; #278 amendments). The pickup change (PR #76) and PR #77 are approved to merge (#281). TR-3 starts from the commit that contains (a) p1, pickup, p2, (b) the wiring of section 3.4, (c) the validated lurk bot, in one frozen tree. "p2 accepted" means: p2 Gate 1 QA ACCEPT or ACCEPT WITH NOTES, the Gate 2 evaluation that it requires, Saad's merge into `experiment/scroll`. Anything less and the run would train on rules that are still changing (TR3-PROPOSAL 2.1). The wiring and LURK-SPK1 do not depend on p2 and proceed in parallel now.

| When (ET, proposed) | Event | Go if | Otherwise |
| --- | --- | --- | --- |
| Tue 12-08 to Wed 12-09 | Wiring branch (brief to Tech Lead/ML), LURK-SPK1 built, then QA validation of the lurk bot and the differential test vs baseline-4-spk1; p2 implementation and QA | all in progress | n/a |
| **Wed 12-09 18:00** | Checkpoint 1 | LURK-SPK1 validated by QA (Saad's #281 condition: "independently validate ... before including it in training") and wiring merged to a branch; p2 implementation done and in QA | if lurk validation fails, drop `baseline-lurk-spk1` and decide with Saad: substitute weight to baseline-4-spk1 or run without lurk; never include an unvalidated bot |
| **Thu 12-10 12:00** | Checkpoint 2, the freeze | p2 accepted as defined above and merged; one frozen commit exists; TR-2 control measurement can start | **no-go for a retrain that integrates for G4 (fallback: ship TR-2 with disclosure, TR3-PROPOSAL section 6).** Saad may instead choose option Y (run on the present engine) or a late run for the record, not for integration |
| Thu 12-10 12:00 to 16:00 | TR-2 control on the frozen engine, dev starts (1 to 2 h wall, one process at a time, estimate) | control tool results recorded and criteria numbers fixed from the control (section 5) before any TR-3 row | |
| **Thu 12-10 about 17:00** | Run launch, with Saad's explicit approval of the exact run (section 3.1) | control recorded; machine idle; disk checked; preflight (`max_iters=0`) clean | slips: the run is about 90 min, so a start after about Fri 12-11 06:00 breaks the schedule below; then no-go |
| Fri 12-11 about 19:00 | Run ends (5,115 s) | `policy_errors` 0, no `weights.failed.json` | a failed run is a result; one new run needs a new Saad approval and the calendar will not allow it before the 12-11 target |
| Fri 12-11 19:00 to Sat 12-12 | Evaluation (1 to 2 h wall plus reading), QA Gate 1, Evaluation Gate 2 | pre-registered criteria evaluated, one verdict per criterion | any fail: ship TR-2 |
| **Sun 12-13 12:00** | Checkpoint 3: integration go/no-go | Gate 2 passed, Gate 3 passed, Saad approves | not integrated; TR-3 stays a documented experimental artifact |
| Sun 12-13 to Mon 12-14 | Integration (weights file, `RIVAL_*`, bundle, docs, rollback to 254690a8...6ebab) and the official G4 submission 12-14 23:59 | | |

Consequence to state plainly: with the freeze on Thu 12-10 noon, TR-3 cannot reach the internal 12-11 target; it fits the official 12-14 deadline with about one day of margin and no slack for a second QA-fix cycle or a second run. If p2 is frozen by Wed 12-09 evening, each date above moves up about 18 hours. The orchestrator knows the p2 date and should adjust.

## 5. Acceptance criteria and evaluation protocol (pre-registered; numbers fixed before any TR-3 row)

Development starts only. No H6, no H7, nothing under `evaluation/heldout/**` is opened or run by anyone in this protocol. The Evaluation Specialist writes and owns the tool (extending `evaluation/pt7_p1_eval.py`) and may tighten, but not loosen, anything here without a recorded reason.

### 5.1 Order of measurement
1. **Freeze** the commit (section 4, checkpoint 2). Record the SHA, bot versions and mode ids (baseline-4-spk1, baseline-disguise-spk1, baseline-lurk-spk1, baseline-weapon-spk1/2/3), seeds.
2. **TR-2 control first, on the frozen engine**, with the SHA-256 of `ppo-scroll-run-3.json` checked in `load_net`: 40 development starts, both seats = 80 conditions per opponent; greedy seed 10,000; sampled seeds 60,000 to 60,019 (the PT-6/PT-7 eval convention). Results and the per-criterion thresholds derived from them are committed before TR-3 is evaluated. Per PT-7-p1-eval's note, the engine effect and the bot effect on TR-2 are reported separately (the Table 5 repeat with the guard hunk).
3. **TR-3** (`weights.json` of scroll-run-4, last weights, SHA-256 recorded) through the same tool, same seeds, same commit.
4. Same-seed replay on 5 games per opponent class (determinism), key-path and legal-digest checks (76 key paths, 21-action vocabulary unchanged), the source scan for the four new opponent kinds.

### 5.2 Strata (in-sample versus out-of-sample, reported in separate tables)
| Stratum | Opponents and starts | Status |
| --- | --- | --- |
| In-sample (training classes) | baseline-4-spk1, baseline-disguise-spk1, baseline-weapon-spk3, baseline-lurk-spk1 | the exact bots TR-3 trained against; training-start overlap must be labelled (the evaluation tool must list which of the 40 dev starts coincide with the 8 tuning starts; those rows are in-sample on starts too) |
| Out-of-sample (opponent) | baseline-weapon-spk2, baseline-weapon-spk1 (near-identical class to spk3: reported, not weighted as independent evidence), historical baseline-4, disguise, weapon, lurk | not trained on (#281 keeps spk2, historical out of training) |
| Out-of-sample (starts) | the dev starts not among the 8 tuning starts; V7 duels (16) | not trained on |
| Never evidence | the trainer log's win-rate columns, `eval_vs_baseline_tuning`, the 128/128 final check, `train_win_rate_vs_baseline` | in-run only |

### 5.3 Criteria (one verdict each; any fail is a result, not a retry)
All comparisons are TR-3 versus the TR-2 control on the same frozen commit, same conditions, greedy. "Win rate" is wins over games (draws counted separately, as in PT-6/PT-7 tables). Wilson 95% intervals. Because the conditions are paired and several bots play near-identical games, n is stated as conditions and as effective clusters; the clustered/approximate interval convention of E1-D1/D2 applies.

| # | Criterion | Rule |
| --- | --- | --- |
| C1 | In-sample strength | Win rate over the four in-sample bots above the control by a margin whose Wilson interval does not overlap the control's |
| C2 | Out-of-sample non-regression | Win rate over the out-of-sample opponent bots not below the control by more than e = 0.05 (the E1-D4 validation margin); weapon-spk2/spk1 reported alone |
| C3 | Spike deaths | TR-3 spike deaths at most half of the control's, on the same games (on the PT-7-p1 candidate the control was 66 of 400 greedy games for spk bots; the control on the final engine replaces it) |
| C4 | Weapon-class non-regression | Win rate against weapon-spk3 (in-sample) and against spk2 (out-of-sample), each not below the control's Wilson lower bound; if C4 fails, section 1.3's W20 is considered |
| C5 | Stalemates | Time-up draws (`draw:time_up`) not above the control's count plus 0.05 of games; aborts separate (E1-D7) |
| C6 | Loss accounting | Losses on the tuning starts not above the control's |
| C7 | Training integrity | `policy_errors` 0; no `weights.failed.json`; `checkpoint_chosen_by_score` false; `python -m tools.rl.completion scroll-run-4` verdict recorded; entropy and realised mix logged (sampled shares near 25/15/10/20/30, substituted draws only in updates 1 to 5) |
| C8 | Hidden information and determinism | no change in key paths or legal digests; same-seed replay identical; the four new kinds read only their own seat's observation (source scan and test) |
| Reported, not gated | Seat symmetry; per-opponent tables; sampled-mode results (experimental only, #202 D5); the in-run broad-eval curve | |

A pass on C1 to C8 makes TR-3 a candidate to propose, nothing more. Replacing TR-2 as the rival or as the H7 candidate is Saad's decision: the one-claim ledger (E1-D6, #202, #203) means the H7 package that names TR-2 would need a new package for TR-3.

### 5.4 Claims and limits to state with every result
- Development starts, labelled "pre H7"; no strength claim beyond them.
- Single training seed (0): the run cannot separate the recipe from seed luck; TR-2 is also a single seed. Any difference is one comparison of two runs.
- Training on spk3 makes weapon-spk3 rows in-sample; spk1 and spk2 weapon are near-identical bots, so out-of-sample for the weapon class is weaker evidence than the row count suggests.
- Engine and opponent-behaviour changes are both in the TR-2 to TR-3 difference; the control on the final engine is what separates the engine effect from the retraining effect.
- Estimates (run length, updates, wall clock) are not measurements.

## 6. Decisions and clarifications for Saad (not answered here)

| ID | Question | My recommendation |
| --- | --- | --- |
| D6 | Approve the exact run: the command and seed in 3.1, `--workers 2`, `--seconds 5100`, output `tools/rl/logs/scroll-run-4`, version name `ppo-scroll-run-4`, the freeze commit (to be named when it exists), and the preflight trainer call (`max_iters=0`). Name who writes `agents/rl/weights/ppo-scroll-run-4.json` (no one until Gate 2; a separate brief) | Approve only after checkpoint 2 and the control, with the SHA filled in |
| D8 | The checkpoint dates in section 4 | Adopt with the orchestrator's p2 date |
| D2 | The wiring diff in 3.4, including the additive-tuple route (no existing-test edits) | Yes |
| S1 | Substitute for the first five updates' snapshot draws: baseline-4-spk1 (a one-line change and a text change to `NO_SNAPSHOT_RULE`) or keep the historical baseline-4 | baseline-4-spk1 |
| W | Weapon share: 10% in run A (recommended) or W20 now | 10% in A; W20 only after C4 |
| LURK | If the lurk bot fails independent validation by checkpoint 1: drop it or move its weight to baseline-4-spk1 | drop it and reweight to baseline-4-spk1 (45 combined), logged as a deviation, needs Saad's answer |

## Acceptance criteria to evidence
| # | Brief item | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Why weapon-spk3 gets 10%; alternative weighting and risks | Yes | section 1 (evidence table from the TR-2 `games.jsonl`; inherited from #204; W20 and six risks) |
| 2 | Self-play selection and snapshot/checkpoint strategy as TR-2, with code and log | Yes | section 2 (`train.py` line cites; log counts) |
| 3 | D6: command, seed, budget, config diff, artifact name, logging, trainer wiring as a reviewed code change | Yes | sections 3.1, 3.2, 3.4 (not implemented) |
| 4 | D8: go/no-go dates against G4, PT-7 p2 dependency | Yes | section 4 |
| 5 | Acceptance criteria and evaluation protocol, pre-registered, dev only, TR-2 control first, in-sample vs out-of-sample, no H7 | Yes | section 5 |
| 6 | Run nothing, no H7, no heldout | Yes | header |

## Tests run
None. No code, test or weights file changed; this report is the only file added. The full suite is not needed for a document-only change and was not run.

## Findings
- [minor, for the orchestrator] The existing trainer logs `train_win_rate_vs_baseline` only for kind exactly `baseline` (`train.py:344`); under the TR-3 mix it is `None` in every row. Expected; do not read it as a failure.
- [minor] The in-run evaluation and `final_check` use the historical baseline-4 (`env.baseline_opponent()`), which steps onto spikes on the revised engine; their numbers are not comparable to TR-2's 128/128 and are not evidence.
- [minor] Four existing tests pin `OPPONENT_KINDS` and the mix counter's key set (listed in 3.4). The additive route avoids editing them; the simpler route would need Saad's test-edit approval.
- [minor] Calendar facts conflict in the repository (internal 12-11, official 12-14). I used both and did not verify against the course site.
- No findings on hidden information or the observation contract (nothing changed). Not verified by running: that the TR-3 kind sequence equals TR-2's under seed 0 (read from `_plan`, to be asserted in the wiring tests); update counts and wall times are estimates.

## Known limitations
All forward numbers (updates, run length, evaluation hours, checkpoint dates, code and test size) are estimates. I did not open the PT-6-eval or PT-7-p1-eval reports themselves, only their figures as quoted in TR3-PROPOSAL; the 52% figure for the non-weapon bots is my arithmetic from those quoted totals. The state of PT-7-p2-impl was not inspected (branch not on my base). The new lurk bot does not exist yet; its name and factory are placeholders until LURK-SPK1 lands.

## Unresolved findings
None.

## Requested next action
Orchestrator: take sections 1 to 6 to Saad (D6, D8, S1, W, LURK). On his approval, brief (a) the wiring implementation of 3.4 (no run), (b) the Evaluation Specialist to build the tool of section 5 and the TR-2 control, and, only after the freeze and control, a separate exact-run approval brief naming the writer of the weights file. Read this file at the sha the receiver records.

## Student decision required
Yes: section 6. Not answered here.
