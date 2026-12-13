# scroll-run-2 run record (orchestrator, #206)

- Start 2026-12-03T23:01:38Z; exit 0 at 2026-12-04T00:27:18Z (5,140 s wall including setup; trainer wall_seconds 5133.9; course limit 5,400 s not reached; no interruption).
- Commit 03ead03f4a9d267d2037b72a09c7d9b6f2982d4a; command exactly as READINESS-TR-1.md §2; one run, no retry.
- summary.json: updates 324, episodes 5,184, steps 342,733, stopped time_cap, policy_errors 0, weights_failed false, checkpoint_chosen_by_score false.
- Weights SHA-256 a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45 (last weights; shipped policy untouched).
- `python -m tools.rl.completion` (orchestrator, verified): successful true, floor_met true, updates_ok, steps_ok, learning_signal true (first-20 window 0.265, last-20 window 0.911; interpretation limited by the changing opponent mix, #206).
- After run: `git status --short` shows only `?? tools/rl/logs/` (untracked, not committed).
- Artifacts (outside git, /Users/saadsatter/Classes/AI_Pract_Building_Games/sm-run-03ead03/tools/rl/logs):
  - scroll-run-2/config.json 3fd486698bcc733b094ad056f6187a7da96ac9aad334bf01164c784ed3ee2800
  - scroll-run-2/log.jsonl e9962095a5939879f56145efeaccc765084201a6904204ac4eace30d0662429b
  - scroll-run-2/summary.json 059157b08287c2cc51c584e227decb2485fc7cbe8ebd8c83ccd029390288b692
  - scroll-run-2/weights.json a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45
  - scroll-run-2.stdout.log 512c86cbcdcc0fdcdef36e04a7f196506ced775a4977ff05a4a830efc72c63a5
