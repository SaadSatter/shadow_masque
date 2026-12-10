# TR3-FT-RESULT-EVAL: evaluate TR-3-FT on the locked protocol

- Worker: evaluation-specialist. Branch `gate/TR3-FT-RESULT-EVAL` from `main`.
- Authority: decisions #297, #298, #299. Gate 2 conditions C-2, C-3 (`gate/TR3-FT-eval` @ 41f1374).
- Read first: `docs/final/orchestration/reports/TR3-EVAL.md` (gate/TR3-EVAL @ f511ea5) and the TR3-FT Gate 2 report (@ 41f1374).

## Inputs (verify every sha before use)
- Run: worktree `../sm-tr3ft-run` @ 4db0153, output `tools/rl/logs/tr3-ft-run-1/` (untracked; read-only).
- TR-3-FT weights `4ce94660f60c86cd59cefd2138a3e81377de2bb3a026265ef3a0714b342176af`.
- TR-3 weights `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`; TR-2 weights `254690a8…` (as in TR3-EVAL).
- Protocol manifest `evaluation/results/TR3-CRITERIA/PROTOCOL_MANIFEST.json` sha `c4a0034e…` at 7996dc5; RC4 control `846b67a4…`.
- Run summary: exit 0, time_cap, 423 updates, 6768 episodes, 1206.5 s, 0 policy errors, 0 snapshots rejected, final check 122/128.
- Orchestrator observation from games.jsonl (not a gate result): training time-up fraction first 100 updates 0.454, last 100 updates 0.475; lurk-spk1 1794/2065 time-ups.

## Task
1. Run the locked TR3-CRITERIA protocol (C1–C9) on TR-3-FT exactly as for TR-3; C7 uses FT_MIX (C-2). No protocol, threshold or code changes.
2. Side-by-side TR-2 / TR-3 / TR-3-FT: W/L/D per cell (12 cells, kicker reported, not gated), time-ups (total and lurk), spike deaths, guard loops, lurker sighting rate, search share (read-only replay script).
3. Any rejection or error is the result; no retries (C-3).
4. Disclosure text: separate training-start performance from unseen-opponent (C2 "out") generalization; make no claim about unseen starts.
5. Never open `evaluation/heldout/**`; no H7; no `--live`; no training.
6. Verdict: PASS/REJECT per criterion, and a recommendation for Saad among TR-2 / TR-3 / TR-3-FT (Saad decides; #298 fallback is TR-2).

Commit your report at `docs/final/orchestration/reports/TR3-FT-RESULT-EVAL.md` with a `consumed:` line. Deadline: verdict before 2026-12-11 12:00.
