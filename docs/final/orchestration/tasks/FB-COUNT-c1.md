# FB-COUNT-c1 — Bug Fix: one failed decision counted as two fallbacks

Corrective task, decision #317. Separate from TR3-DEFAULT's gates.

## Defect handoff
- Reviewed commit: `task/TR3-DEFAULT` @ `0de32d6`. Evidence: `docs/final/orchestration/reports/TR3-DEFAULT-tech-lead.md`, "Update after #316", section 2(b). QA's independent reproduction will be in `docs/final/orchestration/reports/TR3-DEFAULT-qa.md` on `gate/TR3-DEFAULT-qa`; read it if committed when you start.
- Reproduction: inject one TR-3 inference error (as in the report's probe). `rival.fallback_log` holds 2 entries at the same call number: `controller_failed_no_input` and `policy_error`. `rival.fallbacks` = 1.
- Actual: these count log entries, so they show 2 for one failed decision:
  - `play.py:413-414`, the pygame exit message (`len(rival.fallback_log)`);
  - `server/__main__.py:67-68`, the per-duel summary (`len(trace['fallbacks'])`);
  - `server/match.py:442`, the `trace()["fallbacks"]` count.
- Expected: each reports the number of unique failed decisions. One failed decision = 1, even with two diagnostic records.
- Correct already, do not change: `web/bridge.py:202`, `pop/versus_runner.py` summaries, `evaluation/*`.

## Requirements
1. Keep both diagnostic reasons, still available for debugging, e.g. in the log or trace entries.
2. A decision's identity must include seat or player, and match or room, plus its decision or call number. Failures from different players or matches must never be merged.
3. Write failing regression tests first, covering:
   - zero failures;
   - one failure with two reasons;
   - several distinct failures, including the same call number on different seats or matches.
4. Do not touch:
   - gameplay or the engine;
   - fallback execution (`agents/modes.py` decision path, the `sm_playtest._tr3_rival` wrapper behaviour);
   - weights;
   - `agents/rl/tr3.py`, TR-2 or TR-3 policies;
   - evaluation code or frozen results.
5. Existing tests must not be edited (needs Saad's approval). If the trace format change would break one, stop and report instead of editing it.

## Working rules
- Branch `fix/FB-COUNT-c1` from `task/TR3-DEFAULT` @ `0de32d6`, in your own worktree.
- Run the full suite in a clean worktree with `--extra online --extra train --extra play` and report the real result line.
- Commit and push the report `docs/final/orchestration/reports/FB-COUNT-c1-bug-fix.md`. It is the handoff to QA.
- Do not merge or deploy.
