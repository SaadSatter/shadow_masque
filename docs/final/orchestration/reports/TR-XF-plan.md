---
handoff_id: HO-TR-XF-eval
task_id: TR-XF
date: 2026-12-04 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: tasks/TR-XF.md@c4c31e8; DECISIONS-2026-11-28.md #210@c4c31e8; reports/TR-XP-results.md@06a3a95 (sections 7 to 9); evaluation/greedy_vs_sampled.py (TR-XR) at experiment/scroll 8e35b97
source_branch: eval/TR-XF
source_commit: 8e35b97 (base; the work is the commit that adds this file, see the final message)
reviewed_commit: n/a
verdict: n/a (plan and harness for QA; nothing was run at experiment scale)
scope: focused greedy-vs-sampled follow-up: harness, exact command, game count, timed-slice projection
next_action: QA reviews the harness and the frozen plan; the orchestrator executes under the 600 s cap only after QA
student_decision_required: no (the 600 s cap is met by the projection; see section 5 for the margin and the one disclosed departure)
---

# TR-XF: execution plan and harness (evaluation specialist)

Status: done (harness, tests, timed slice, gate). The experiment was **not** run. No fresh-seed game
of the plan was played; no result exists. No H7, no training, no paid call.

## 1. Work completed

- `evaluation/greedy_vs_sampled_xf.py` (new, evaluation code only). It imports TR-XR
  (`evaluation/greedy_vs_sampled.py`, unedited) and adds the TR-XF plan, a read-only probe, a parallel
  runner, a parallel replay verify, the gate, the report with the frozen criteria, and the timed slice.
  Policy, executor, observation, encoder, trainer and gameplay are untouched.
- `tests/test_TRXF_harness.py` (17 tests, all pass, 2 s) and the evidence files
  `evaluation/xf_plan/slice.json`, `evaluation/xf_plan/gate.json`.
- The slice (600 games, shifted seeds 41000+, so no game of the experiment's seeds was played) and
  the gate (real checkpoint, 22 games) were run on this machine.

## 2. Frozen design (post-hoc criteria informed by Option 1)

Label printed in every report: "These criteria are post-hoc: they were written after Option 1 (TR-XP)
was read, frozen before this follow-up, and apply to development conditions and one checkpoint only."

- Checkpoint `a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45` (hash checked at load;
  file `scroll-run-2/weights.json`, last weights), opponent baseline-4 only (anything else is refused),
  arms G, S1 (T=1.0, primary), S05 (T=0.5).
- Unit = start configuration: a `TRAIN_STARTS` pair plus order (first/second), or a V7 start. Seats are
  conditions; seeds are replicates. 16 pairs x 2 orders + 8 V7 starts = 40 starts, 80 conditions.
- Draw starts (both seats, not pooled): `p04f` (pair 4, first; Option 1's T4 first), `p11l` (pair 11,
  second; not covered by Option 1), `V7-1`, `V7-5`. **32** fresh-seed replicates per seat per sampled arm
  (minimum 20 met).
- Collateral: the other 36 starts (72 conditions), **16** replicates per seat per sampled arm.
- Greedy reference: draw-start conditions on seeds 40000 to 40003 (4 games per seat condition, so the
  greedy rate is not one game); collateral on seed 40000; every greedy condition also repeated once on
  seed 40031 (deterministic duplicate, counted once). The 4-seed greedy reference on draw starts is my
  addition (the brief does not specify it); QA should confirm or strike it. It costs 24 more games.
- Fresh seeds 40000 to 40031, checked in code against 30000-30015, the training episode seeds
  (0 to 5183 for the run that made this checkpoint) and the training eval seeds (900000 to 901999);
  a source search found no other use of the range. Public-suite seeds derive from a secret key and are
  not enumerable, so disjointness from them rests on the key, not on a check (disclosed).
- Criterion (a), per draw start, S1 primary and S05 reported: seat-equal-weighted sampled draw rate
  strictly below half of greedy's seat-equal-weighted draw rate; met if at least 3 of the 4 starts pass.
  A start where greedy's rate is 0 cannot pass and is flagged "not evaluable".
- Criterion (b): a previously successful start (greedy won both seats) is "newly failing" only if its
  seat-equal combined draw+loss rate rises by at least 10 percentage points over greedy. Draws and losses
  are reported separately beside it.
- Measured per start and per seat (W/D/L, never pooled across seats): SEARCH share of new picks made with
  no figure in view; first-sighting frequency and mean frames to first sighting (first decision whose
  own observation holds any figure); WAIT-lock frequency (all of the last 100 decisions, 600 frames,
  WAIT, at macro level and at input level); new failures; competitive cost (collateral win rate and mean
  game length against greedy, loss and abort counts).
- Replay gate and F3 as TR-X. F3 text carried verbatim into every report.

## 3. Harness mechanics (what QA should read)

- `Probe` wraps `PolicyMacro.choose` on the instance. It forwards the call and returns the policy's own
  answer; it only records. A test and the gate item `same_process` compare the instrumented trace hash
  with a plain run and with TR-XR's `play_game` for the same start: identical.
- Games use the same `VersusRunner` and `policy_controller` as TR-XR. The only new episode builder is for
  `TRAIN_STARTS` pairs 8 to 15 and p11l, which TR-XR's builder cannot index; a test shows it builds the
  same episode as TR-XR's for pair 4.
- `run` refuses without a passed gate for the same weights, without a timed slice, and when the slice's
  projection exceeds 600 s. `report` refuses unless a passing `replay-full.json` exists.
- Resumable rows; mixing checkpoints in one rows file is refused (F1 carried over).
- Replay set: every greedy game, sampled games on seeds 40000 and 40001, every sampled draw, loss, abort
  or fallback (the TR-X rule on the fresh seeds).

## 4. Exact commands (to be run by the orchestrator after QA; do not run before)

Weights path as of this plan: `/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-run-03ead03/tools/rl/logs/scroll-run-2/weights.json`
(the SHA-256 is checked at load, so a different file refuses).

```sh
W=<weights.json>; S=a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45; O=<out dir>
uv run --extra train python -m evaluation.greedy_vs_sampled_xf gate   --weights $W --sha256 $S --out $O --conditions 2
uv run --extra train python -m evaluation.greedy_vs_sampled_xf slice  --weights $W --sha256 $S --out $O --workers 8
uv run --extra train python -m evaluation.greedy_vs_sampled_xf run    --weights $W --sha256 $S --out $O --workers 8
uv run --extra train python -m evaluation.greedy_vs_sampled_xf verify --weights $W --sha256 $S --out $O --workers 9
uv run --extra train python -m evaluation.greedy_vs_sampled_xf report --out $O
```

`gate` and `slice` are about 30 s each and play no game of the experiment's seeds (the gate plays
seeds 40000 and 40001 of four conditions, which are part of the plan and are re-played by `run`; the
orchestrator may drop those 22 rows from the gate and nothing else). `run` and `verify` are the
experiment. Run it on an otherwise idle machine (section 5).

## 5. Game count and timed-slice projection

**Games: 3,000 = 2,920 main games + 80 greedy duplicates.** Main games: draw starts 8 conditions x
(4 greedy + 32 S1 + 32 S05) = 544; collateral 72 conditions x (1 + 16 + 16) = 2,376. Plus the replay
executions below (the replay set is about 864 games, run 3 times).

Timed slice: every 5th game of the real plan, outcome-blind (600 games, the real class mix), on shifted
seeds 41000+, 8 worker processes, on this machine with other jobs running (load average 4.9 before,
21.5 after, on 10 cores). Raw: `evaluation/xf_plan/slice.json`.

| Measured on the slice | Value |
| --- | --- |
| Slice wall time (600 games, 8 workers) | 29.6 s |
| CPU seconds summed over the 600 games | 192.3 s; effective parallelism 6.5 |
| CPU s per game: draw-start greedy / sampled | 1.11 / 0.91 |
| CPU s per game: collateral greedy / sampled | 0.20 / 0.18 |
| CPU s per sampled draw, loss or abort | 1.17 (78 such games seen) |
| Sampled non-win share: draw starts / collateral | 0.63 / 0.03 |

| Projection to the full plan | Play | Replay verify | Total |
| --- | --- | --- | --- |
| Central (CPU cost, measured parallelism 6.5; play also directly 5 x slice wall = 148 s) | 148 s | 265 s | **413 s** |
| Ideal parallelism (8 and 9 workers, no contention) | 120 s | 215 s | 335 s |
| Loaded upper estimate (verify extrapolated linearly from its own timing, below) | 148 s | about 390 s | about 540 s |

The verify figure was timed directly on the slice's 115 replay-set games (3 passes, 9 workers, load
17 to 30): 52 s, all passed. Scaling that to the 864-game set gives at most 390 s (it includes fixed
start-up, so the true figure is lower). **All three estimates are at or under 600 s, so no revised game
count is needed and no replicates were cut.** The margin is real only on a quiet machine: under the
load seen here the upper estimate is 540 s. If the orchestrator measures load above about 15 before
starting, wait or accept that the run can approach the cap. `run` itself refuses if the slice projection
is over 600 s.

Caveats on the projection: the slice shares of non-wins (0.63 on draw starts, 0.03 on collateral) are
from 103 and 460 sampled slice games and size the replay set, which is the dearest part. If the real
draw-start non-win share is near 1.0 (Option 1's S05 on T4 was 100 %), the replay set grows by about
110 games and verify by roughly 50 s (central total about 465 s). Cost figures are for this machine and
Python 3.13.5 only, not a speed claim.

**Disclosed departure from TR-X (QA to confirm):** to fit the cap, the "same process" replay pass is run
as a pool of worker processes that rerun every replay-set game (item `rerun`), together with the two
fresh-process digests (PYTHONHASHSEED 1 and 2) and the replay without the policy, all concurrently.
TR-X ran the rerun in the run's own process. The comparisons (state hash, trace hash, recorded result,
reason, status and fallback counts) are the same.

## 6. Acceptance criteria to evidence

| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Harness under `evaluation/` with tests; no change to policy, executor, observation, gameplay | Yes | `git diff 8e35b97 --stat` lists only `evaluation/greedy_vs_sampled_xf.py`, `evaluation/xf_plan/*`, `tests/test_TRXF_harness.py` and this report |
| 2 | Frozen checkpoint, baseline-4, arms G, S1, S05; start as unit, seats as conditions | Yes | section 2; `test_frozen_minima_and_counts`, `test_opponent_and_h7_refused` |
| 3 | Draw starts p04f, p11l, V7-1, V7-5 both seats, 32 replicates (min 20), not pooled | Yes | `test_draw_starts_are_the_four_with_both_seats`; per-seat cells in the report |
| 4 | Collateral: every other start, both seats, 16 replicates | Yes | 72 conditions x 16; `test_frozen_minima_and_counts` |
| 5 | Criteria (a) and (b), labelled post-hoc, seat-equal, strict half, 3 of 4, 10 pp | Yes | `test_criterion_a_*`, `test_criterion_b_*` on hand-made rows |
| 6 | Metrics: W/D/L, SEARCH share, first sighting, WAIT-lock, new failures, cost | Yes | `Probe`, `build_report`; probe tested on fabricated calls and a real game |
| 7 | Fresh seeds disjoint from 30000-30015, public seeds, training logs | Yes, public seeds by key not by enumeration | `check_fresh_seeds`, `test_fresh_seeds_disjoint_and_slice_never_plays_them` |
| 8 | Replay gate and F3 as TR-X | Yes, with the disclosed pooled rerun | gate on real weights passed (all 6 items), `evaluation/xf_plan/gate.json`; slice verify passed (115 games) |
| 9 | Total runtime incl. verify at most 600 s, else stop and report | Yes by projection | section 5 |
| 10 | Do not run the full experiment; no H7 | Yes | no fresh-seed experiment game was played; heldout never opened (test) |

## Tests run

```
uv run --extra train --group dev pytest -q tests/test_TRXF_harness.py tests/test_TRXR_runner.py
(an arithmetic slip in my own test was fixed before the final run below)
uv run --extra train --group dev pytest -q tests/test_TRXF_harness.py
17 passed in 2.24s
uv run --extra train --group dev pytest -q        (clean tree, at 0d946ea)
5 failed, 3022 passed, 86 skipped, 5 xfailed, 20 warnings in 594.93s (0:09:54)
```

The 5 failures are all in `tests/test_t38_rig_key.py` and fail with `ModuleNotFoundError: No module
named 'pygame'` (I ran without the `play` extra). They do not touch this change; I did not run them at
the base with pygame installed. An earlier run on an uncommitted tree also failed
`test_a_real_heldout_run_is_claimed_once_per_frozen_policy` because it refuses a dirty tree; it passes
on the clean tree.

```
```

## Findings

No defects found in code I did not write. Items for QA, none a blocker:

- [minor] The 4-seed greedy reference on draw starts and the pooled rerun pass are my additions to the
  brief (section 2 and 5). Strike or confirm.
- [minor] `p11l` is read as pair 11, order second ("last"), per TR-XP section 9; TR-XP's `p04f` mapping
  to Option 1's T4 first is an inference by hash-free comparison. The start builders were checked equal
  for pair 4 by a test.
- [minor] Criterion (b) uses "previously successful" = greedy won both seats on its single collateral game
  per seat; greedy is one game per seat there. A collateral start where greedy's single game happened to
  be a draw or loss is excluded from "newly failing" (still reported).
- [cosmetic] The gate plays 22 games on seeds 40000 and 40001 that the run replays; they are plan games,
  not extra seeds, and the gate rows are not data.

## Known limitations

- Timings are from a loaded machine (section 5); the CPU-based and slice-based figures agree at 413 s
  but the verify step was timed once on a 115-game set.
- The slice is a stride sample of the real plan, so sampled outcome shares from it are rough.
- Reproducibility is verified on this platform and Python build only. Public-suite seed disjointness is by
  construction (secret key), not enumerated.
- F3 disclosure (verbatim): "Outcomes of non-replayed rows were not independently re-derived; only
  replay-set rows had result, reason, status and fallback counts checked."

## Unresolved findings

None blocking.

## Requested next action

QA: review `evaluation/greedy_vs_sampled_xf.py` and `tests/test_TRXF_harness.py` on `eval/TR-XF` (sha in
the final message), confirm the two disclosed additions, then hand to the orchestrator to run section 4
on a quiet machine under the 600 s cap.

## Student decision required

None. The projection fits the cap, so no revised game count is requested.
