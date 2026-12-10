# P02-TR3-BUILD: playtest build with TR-3 as the rival

- Worker: tech-lead. Branch `task/P02-TR3-BUILD` from `freeze/TR3-final` (7996dc5, the commit TR-3 was trained on, which carries the tr3 vocabulary and the RC5 gameplay).
- Authority: decision #300 (TR-3 selected by documented exception, subject to external playtest; prepare P02 for 12-11 and P03 for 12-12).

## Scope
1. Make the local and hosted playtest launch able to use TR-3 weights (`7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`, from `../sm-tr3-run/tools/rl/logs/tr3-run-1/weights.json`; verify the sha) as the rival, with the shipped-weights check passing on that sha.
2. TR-2 (`254690a8…`) stays byte-identical and selectable. Don't delete, overwrite or retrain anything.
3. The rival seat presentation stays the same as RC5 (name, sprite, HUD, end screen). No rival-type text on screen.
4. No engine, observation, action-space, reward or architecture change. No training, no H7, no `evaluation/heldout/**`, no `--live`.
5. Tests first: the TR-3 rival loads with the verified sha, plays a full duel to a terminal state with 0 policy errors and 0 fallbacks, and keeps the 5:00 (3,600-frame) limit. Run the full suite with `uv run --frozen --all-extras pytest -q`.
6. Report the exact launch command for a facilitator. Don't use ports 8000, 8765, 8431, 8452, 8471–8473 or 8481–8483. Don't merge.

Commit your report at `docs/final/orchestration/reports/P02-TR3-BUILD.md` with a `consumed:` line. Deadline: 2026-12-11 morning.
