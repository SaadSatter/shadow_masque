---
handoff_id: HO-TR-XP-evaluation-specialist
task_id: TR-XP
date: 2026-12-03 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: tasks/TR-XP.md@origin/main (55749d0); proposals/TR-X-greedy-vs-sampled.md@769e06c; reports/TR-XR-c2-eval.md@0e5417f; RUN-scroll-run-2-record.md@origin/main
source_branch: eval/TR-XP
source_commit: d0c6b86
reviewed_commit: d0c6b86
verdict: n/a
scope: execution package for Option 1 (baseline-4 only); replay gate and runtime projection only, no run
next_action: Saad approves or declines the run (projection exceeds 10 minutes, so a quoted approval is required)
student_decision_required: no
---

# TR-XP: execution package, Option 1

Status: done. Gate passed on the checkpoint, projection measured. `run`, `verify` and `report` were NOT started. No training, no H7, no specialists, no setting changes. Nothing in the repository was edited (this file is the only addition).

## Gate result
- Checkpoint: `/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-run-03ead03/tools/rl/logs/scroll-run-2/weights.json`, read in place (not copied, not committed). SHA-256 verified a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45 (`shasum -a 256` and `load_net` both).
- Code: `experiment/scroll` d0c6b86, worktree branch `eval/TR-XP`, clean.
- Gate: **passed true**, failed [], skipped []. All six items passed: same_process, fresh_processes (PYTHONHASHSEED 1 and 2), greedy_path, replay_without_policy, liveness, stream_independence (see `gate.json`).
- Slice (the gate's defaults, uncapped, full 3,600-frame limit): 24 games = 4 conditions (tuning/T0/A/first, tuning/T0/A/second, validation/V7-1/A, validation/V7-1/B) x seeds 30000, 30001 x arms G, S1, S05.
- Wall time of the gate: 91 s (budget 10 min respected).
- Scope: reproducibility verified on macOS-26.5.2-arm64, Python 3.13.5, numpy 2.5.5 only.

## Runtime projection (the runner's own `project_runtime`, from the gate's measured per-game cost)
Gate per-game cost: G 1.176 s, S1 0.761 s, S05 0.642 s; mean 0.860 s. Total games-equivalent 2,880 (1,584 main + 48 greedy repeats + 1,248 replay re-plays).

| Estimate | Basis | run + verify |
| --- | --- | --- |
| Central | per-arm weighted mean, 0.70 s per game-equivalent | **35.0 min** (2,101 s) |
| Conservative | dearest arm (G, 1.18 s) for every game; this is what `run` itself prints | **56.4 min** (3,386 s) |
| Upper bound | every game replayed three times (6,528 games) | 79 min central, 128 min conservative |

Both exceed the 10 minute budget, so `run` refuses without `--approval` quoting Saad. Caveats: the gate slice is two starts only (T0, V7-1), so per-arm cost may differ on other starts; outcome-driven replays (every sampled loss, draw and abort) are excluded from the central and conservative figures and are what the upper bound covers. The machine was heavily loaded during the gate (load average 65 at start, 36 at end, 10 cores), so measured cost is probably pessimistic; the projection has not been re-measured on an idle machine.

## Resources
- Machine: Apple arm64, 10 CPUs, 24 GB RAM. `run` plays games sequentially in one Python process (one core); `verify` spawns fresh processes for its fresh-process item. No GPU, no network, no API key, no paid call.
- Disk: gate output is 12 KB; full output is expected to be small (JSONL rows and JSON reports, order of megabytes). 545 GB free.
- Output folder (outside git): `/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-xp-runs/TR-XP-d0c6b86` (already holds `gate.json`, `gate.stdout`, `start.txt`). `refuse_h7_path` blocks any `heldout` path.

## Exact commands (run from the `eval/TR-XP` worktree at d0c6b86)
```sh
W=/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-run-03ead03/tools/rl/logs/scroll-run-2/weights.json
S=a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45
OUT=/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-xp-runs/TR-XP-d0c6b86
R="uv run --all-extras python -m evaluation.greedy_vs_sampled"   # --all-extras is needed for numpy

$R plan                                                           # 1,584 games; 1,632 with greedy repeats (executed here)
$R gate --weights $W --sha256 $S --out $OUT                       # executed here: passed, 91 s
# --- not executed; need Saad's approval, quoted in --approval ---
$R run --table tuning     --weights $W --sha256 $S --out $OUT --approval "<Saad's quoted approval>"
# commit the tuning table record (hash of rows-tuning.jsonl) first; V7 refuses without a valid commit
$R run --table validation --weights $W --sha256 $S --out $OUT --approval "<Saad's quoted approval>" --tuning-commit <sha>
$R verify --weights $W --sha256 $S --out $OUT
$R report --out $OUT
```
Settings are the module constants, unchanged: opponent baseline-4 only, arms G (greedy, `sampler=None`), S1 (T=1.0), S05 (T=0.5), seeds 30000 to 30015, greedy repeat seed 30015, 32 tuning conditions (in-sample) and 16 V7 conditions (validation, previously read), 3,600-frame limit. Order: tuning, then validation, then verify, then report. `run` re-checks the gate SHA and refuses a capped gate.

Process note: `--tuning-commit` only checks that the sha is a commit in this repository; the rows live outside git. The orchestrator should commit a record of the tuning rows' SHA-256 before the V7 run so the "written and committed first" rule of section 2 is meaningful.

## F3 disclosure (required text for the real-run report, from reports/TR-XR-c2-eval.md@0e5417f)
"Outcomes of non-replayed rows were not independently re-derived; only replay-set rows had result, reason, status and fallback counts checked."

## Findings
- [info] Gate-slice cost may not represent the whole set; see caveats.
- [info] Machine load during measurement was high; an idle-machine re-measure would likely lower the projection.
- [info] `plan` and the gate need `--all-extras` (numpy); plain `uv run` fails with ModuleNotFoundError.

## Tests run
No pytest run (task is gate and projection only). Commands executed: `plan` and `gate` above (`gate` exit 0).
