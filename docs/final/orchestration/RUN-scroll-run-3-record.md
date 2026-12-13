# TR-2 run record: scroll-run-3 (orchestrator, session cb3e2471; authorised #212)

## Preflight (2026-12-04 ~23:53 local)
- Worktree ../sm-run-88e9978 detached at 88e997892c84c115f67f1aa3f7e8a492e594d3c9; `git status --short` empty.
- Output tools/rl/logs/scroll-run-3 did not exist.
- TR-1 checkpoint SHA-256 a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45 (verified on file).
- Disk free 567 GiB (N-2: ≥1 GB; budget 500 MB). Replay logging (ML-SD1-6) on by default at this commit.
- No orchestration workload running; machine sleep prevented with `caffeinate -dimsu`; load average 6.4 (user applications only; none stopped).
- Frozen criteria and evaluation configuration: `evaluation/tr2_eval.py` constants at 88e9978; proposal r2 §6 at ml/TR-2-I d046f33 (QA 5db3d28, Gate 2 ebb5c3b with C1–C5); verdict rule PASS/MARGINAL/FAIL per #212.
- Command (exact): `uv run --frozen --extra play --extra train python -m tools.rl.train --out tools/rl/logs/scroll-run-3 --seed 0 --seconds 5100 --workers 2 --opponent-mix baseline=25,baseline-disguise=15,baseline-weapon=10,baseline-lurk=20,snapshot=30 --broad-eval-every 25 --broad-eval-seeds 1`
- Driver: <scratchpad>/tr2_train.sh (caffeinate; course-limit kill at 5,390 s; no retry).

## Run (2026-12-05)
- Start 04:53:49Z, end 06:19:04Z, driver elapsed 5,115 s, exit 0, trainer wall 5,107.9 s, stopped `time_cap`. Course limit not reached; no retry; no interruption.
- Updates / episodes / steps: **3,018 / 48,288 / 2,082,275** (TR-1: 324 / 5,184 / 342,733). Policy errors 0.
- Completion (`tools.rl.completion`): successful true, floor_met true, learning signal first-20 0.146 vs last-20 0.987.
- Final weights SHA-256 **254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab** (last weights; checkpoint_chosen_by_score false). Final 128-duel tuning check 128/0/0.
- Replay (ML-SD1-6 condition): `--n 10` 10 of 10; `--only-snapshot --n 10` 10 of 10 replayed to logged hashes.
- Artifact SHA-256: config da228b33…c2bd; games.jsonl 058e43f6…53ae; log.jsonl 47be3f94…51ab; provenance e89c82ee…d261; snapshots.jsonl 33fa7452…21ed; summary 03252b81…bd2d; weights 254690a8…6ebab; stdout 65a8e5bf…bab.
- **STORAGE OVERRUN (N-2 breach, escalated to Saad):** run folder 1.3 GB against the 500 MB budget (snapshots/ 1.2 GB, 3,018 files; games.jsonl 34 MB; log.jsonl 40 MB). Cause: 3,018 updates instead of the projected 270–330 (about 1.7 s per update vs TR-1's 15.7 s). Storage was not monitored during the run (orchestrator omission). Nothing deleted, compressed or disabled. Disk free after: 565 GiB.

## Matched comparison (authorised #212; 1,800 s cap)
- Code 88e9978 worktree; output ../sm-xp-runs/TR2-cmp/{tr1,tr2,tr1-repro,tr2-det}; driver log ../sm-xp-runs/TR2-cmp.driver.log; drivers <scratchpad>/tr2_cmp.sh, tr2_cmp_cap.sh, rowcmp.py. TR-1 control rows 1,296 taken from d046f33 reports/tr2i/ (QA-verified), collateral completed to 20 reps.
- 06:19:59Z–06:24:46Z, elapsed 288 s, RC 0, cap not hit, no coverage reduced. 4,896 rows (tr1 2,448; tr2 2,448).
- C3: TR-1 greedy-b4 reproduction 80 vs 80, 0 differing; TR-2 greedy-b4 determinism 80 vs 80, 0 differing. Passed before any TR-2 result was read.
- report.json SHA-256 d37835b8…0475. Tool verdicts: all six "pass" (provisional, pending ML report, QA and Gate 2).

## Snapshot compression (#213 one-time storage exception)
- Script <scratchpad>/compress.sh; log ../sm-xp-runs/scroll-run-3-compress.log; per-file manifest ../sm-xp-runs/scroll-run-3-snapshots-manifest.tsv (file, original SHA-256 and bytes, gzip SHA-256 and bytes), manifest SHA-256 ee4eb32e…be75.
- `gzip -9 -n` per file; every one of 3,018 files decompressed and re-hashed equal to its original before any original was removed. Filenames kept (`<sha>.json.gz`), so snapshot ids and `snapshots.jsonl` provenance are unchanged.
- Replay workflow on recovered snapshots: all files restored into a temporary copy of the run folder; `tools.rl.replay --n 10` 10 of 10 and `--only-snapshot --n 10` 10 of 10 replayed to logged hashes; temporary copy removed afterwards.
- Size: snapshots 1,270,164 KB → 579,452 KB; run folder 1.3 GB → 638 MB (still above 500 MB under the one-time exception). Weights, log.jsonl and games.jsonl hashes unchanged after compression.
- To use with the replay tool: decompress `snapshots/*.json.gz` (e.g. `gunzip -k`) first; the tool reads `.json`.
- Why the estimate was wrong: it assumed TR-1's throughput (≈15.7 s/update, 270–330 updates); TR-2 ran ≈1.7 s/update with no stalls and saved one snapshot (≈0.42 MB) per update for 3,018 updates. Storage was not monitored during the run. General N-2 policy unchanged.

## Closure and lesson (#214)
- Storage issue CLOSED under the one-time exception; manifest, compressed snapshots and restore instructions retained.
- Production-process lesson: storage was not monitored during TR-2 and the estimate assumed TR-1's throughput. Future estimates must use the maximum plausible throughput (no stalls), and the orchestrator checks run-folder size during monitored runs. No new storage infrastructure.
