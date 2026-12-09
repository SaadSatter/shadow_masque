---
handoff_id: HO-TR3-ACT-qa
task_id: TR3-ACT-qa
date: 2026-12-09 ET
from: qa
to: orchestrator (then Evaluation Specialist, Gate 2)
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/TR3-ACT-ml.md@b50bf5f; reports/TR3-KICKBOT-tech-lead.md@cea972c; reports/TR3-ACT-r1-ml.md@371df95; DECISION-292-TR3-2026-12-09.md and tasks/TR3-ACT-qa.md@adfaf98
source_branch: gate/TR3-ACT-qa
source_commit: the commit that contains this file (branch head)
reviewed_commit: 371df95079656b623e3b693eddafe89a4f835589 (origin/ml/TR3-ACT; code 69c7b6a)
verdict: ACCEPT WITH NOTES
---

# TR3-ACT-qa: Gate 1

Verdict: **ACCEPT WITH NOTES**. No blocker or major finding reproduced. Full suite on the clean committed tree:
`4427 passed, 71 skipped, 49 xfailed, 10 warnings in 833.99s (0:13:53)`, no FAILED lines. No training, no H7, no `--live`; `../sm-play-rc4`, `../sm-play-rc5` and servers untouched.

## Suite (every line)
Run in this worktree at 371df95, `git status --short` empty before and after, `uv run --frozen --all-extras pytest -q -rfs`:
```
4427 passed, 71 skipped, 49 xfailed, 10 warnings in 833.99s (0:13:53)
```
`grep -c FAILED` of the output: 0. The skips are the existing ones (e.g. `tests/test_web_build.py:122` PIL not installed, historical spike-rule skips). Same counts as the implementer's run (4427/71/49). My 26 added tests were run separately after, on the tree with my file added: `26 passed in 7.00s`.

## Acceptance criteria to evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | TR-2 untouched: 8 macros, files byte-identical to d312a56, weights 254690a8 load, loaders refuse each other | Met | `git diff --name-only d312a56 371df95 -- agents tools pop render server web play.py evaluate.py .github ci pyproject.toml uv.lock docs/RULE_SOURCE_MAP.md` lists only `agents/kick_bot.py`, `agents/modes.py`, `agents/rl/tr3.py`. So encoder/policy/sampling/macros/env/train/ppo are byte-identical by diff, and also by the pins in `test_TR3_ACT_vocab.py` (pass). `shasum` of `agents/rl/weights/ppo-scroll-run-3.json` = 254690a8e5ab...; my `test_tr2_weights_and_loaders_unchanged_and_mutually_refusing` (TR-2 loader refuses a TR-3 net, TR-3 loader refuses TR-2 weights and a net with a wrong macro name) and `test_tr2_vocabulary_has_no_throw_or_kick` pass. "8 macros" is the 9 TR-2 slots with RIG_TRAP always masked, unchanged |
| 2 | THROW/KICK only from the engine legal list, never sent illegally, no KICK from a hop; encoder's 12 new features from own observation and legal list only | Met | My probes over a real engine with a TR-3 seat (random nets, nets biased to KICK, a draw-then-throw policy), 3 opponents (kick bot, spk4, TR-2 `ai`), both seats, several starts: every sent action is `WAIT` or in that decision's legal list; every `KICK` sent had `KICK` in the legal list and `motion.effect` in (flipped, jumped); every `THROW` had `armed` and `THROW` listed; `policy_errors()==0`, `substituted==0`. Non-vacuous: the biased and draw-then-throw tests assert kicks > 0 and throws > 0 (the first draft with random nets sent 0 of each, so I replaced it with these; the random-net test remains as a legality check only). Hop: `test_a_hop_never_lists_kick` (engine) passes in the suite. Hidden information: `test_encoder_and_kicker_ignore_anything_outside_the_seat_observation` feeds real observations with extra keys (seed, trap owner, identity, state hash) added and shows identical features and identical kicker actions. Feature count: 263 = 251 + 2 last-macro + 10 (the brief's "12 new" is 2+10; matches). Code read: `EncoderTR3` reads only `obs["me"]`, `obs["figures"]`, `obs["tiles"]`, `legal`, `status` |
| 3 | Kicker uses own observation and legal list, no engine import, deterministic, by name only | Met | Code read of `agents/kick_bot.py`: imports `agents.*` and `pop.seats.WAIT` only (AST test `test_the_bot_imports_no_engine_module` passes). My legality probe for the kicker over 8 duels: every action legal, `KICK` only in a flip with `KICK` listed, n>0 kicks. Determinism: `test_same_seed_same_trace`, mine too (`test_determinism_same_seed_same_trace`: identical action list and engine log twice). Registered in `EXTRA_RIVALS` only: `baseline-kick-v1` not in `MODE_IDS`, in `RIVAL_IDS` (my test) |
| 4 | Mix 15/11/15/14/20/25 matches #292.2 (rounding stated); pre-snapshot unchanged; reward untouched; KickMeter does not change the game | Met | `TR3_MIX` equals [15,11,15,14,20,25], sum 100 (my test and `test_mix_numbers_are_292_2`). Kicker 20, snapshot 25 as #292.2. Scale 55/75 of 20/15/20/20 = 14.67/11/14.67/14.67; largest-remainder gives 15/11/15/14; the report states it, and notes it differs from its own earlier 15/10/15/15. Each share is within 0.33 of exact. Lurk at 14 vs 15 for the two siblings is a tie-break artefact, not a policy choice; fine. `mix_before_first_snapshot()` reuses the #203/#284 proportional rule (kicker 26.67 percent early), no `tools/rl` change (diff above), `test_no_reward_or_trainer_file_reads_the_kick_metrics` passes. `test_kick_meter_does_not_change_the_game` passes in the suite |
| 5 | Test edits: exactly the two #292.1 narrowings by exact path, TR-2 checks kept; flag third and modes.py renames | Met, with two flags | `git diff d312a56 371df95 -- tests/test_pt_dk_qa.py tests/test_pt7_p2_guard_hearts.py`: dk3 skips exactly `{agents/kick_bot.py, agents/rl/tr3.py}` by `Path ==` (no glob) and keeps `"KICK" not in MACROS`; pt7 keeps the same `git diff --name-only BASE HEAD` path list and now tolerates only the literal `agents/rl/tr3.py`. See N1 and N2 for the flags |
| 6 | Reproduce the dirty-tree cause of the 3 failures; full suite clean | Met | Reproduced. On the clean tree the 3 tests pass (`3 passed in 1.47s`, also in the full run). With one untracked file `evaluation/_qa_dirty_probe.txt` they fail with `error: a real held-out run needs a clean tree: commit or remove uncommitted changes, including new files under evaluation/ and tools/eval/ (decision #64)` (file removed after). Note an untracked file under `tests/` does NOT trigger it (my own new test file was present and they passed), so the cause is specifically new or modified files in the guarded paths. The TR3-KICKBOT F2 failures are explained the same way. No test changed for this |

## Findings
None at blocker, major or minor level reproduced. Notes (for the orchestrator and Saad; none blocks Gate 2):

- N1 [note, needs Saad] Third narrowing, outside #292.1: `tests/test_tr3_kickbot.py:114-116` now skips `agents/rl/tr3.py` in the "legacy and TR-2 do not import kick_bot" loop (+2 lines vs cea972c). It is by exact filename, and the loop still forbids `kick_bot` in every other `agents/rl/*.py` (TR-2 files). It is a test introduced by the KICKBOT task, not an old test, and it contradicts #292's own wiring, so the narrowing is necessary; I judge it as harmless but it is unapproved wording. Orchestrator takes it to Saad as the brief says.
- N2 [note] `agents/modes.py` renames (`FACTORIES_KICK` to `FACTORIES_KB`, comment reworded) are behaviour-neutral and were needed so the narrowed dk3 test (which scans `agents/modes.py` for the literal) passes. Check on the diff: the only changes are the one `Mode` row and the factory branch.
- N3 [note, scope] The brief's items for #292.4 (explicit early/middle/late flip-cancellation tests, win rates with kick success rates, the middle-flip investigation) are Gate 2 / evaluation work and were not done here. The kicker's own report says no middle-flip kicks occurred; that is still open. My probes only show legality, not the timing distribution.
- N4 [note, limitation] The 3 environmental failures depend on the working tree. Running the suite from a tree with any new file under `evaluation/` or `tools/eval/` will fail them again; future gates should run from a clean checkout.
- N5 [note, carried from the ML report, not changed] The trainer wiring (`tools/rl/env.py`/`train.py`, `make_opponent`, `validate_sampling`, `tr3_criteria.OPPONENTS`, evaluator loaders) is not done; `TR3_MIX` is a constant not yet consumed by any trainer, so the mix is verified as numbers only, not as a realised draw. The kicker's realised share cannot be checked until that wiring exists.
- N6 [note] `KICK` mask has a launch precondition (same-row live figure within 4 columns, no wall) that is not engine legality; the policy cannot choose KICK with no target in reach. Intentional, documented, tested. The encoder's `tgt_*` features use the nearest live figure by Manhattan-like distance, not only same-row; harmless.

## Tests added (not production code, existing tests untouched)
`tests/test_qa_TR3_ACT.py`: 26 tests (mix, legality over real duels for the TR-3 seat and the kicker, non-vacuity of kicks and throws on both seats, determinism, hidden-field invariance of encoder and kicker, TR-2 weights/loaders/vocabulary, kicker is not a menu mode). All pass.

## Not checked
- Training, snapshots, H7, the frozen TR-3 configuration, live calls: out of scope per brief.
- Early/middle/late flip cancellation, win rates and kick success rates (#292.4): left to Evaluation (Gate 2).
- Browser/Playwright and web build: no change to `web/`, `server/` or `render/` in the diff.
- No rule change in the diff, so `docs/RULE_SOURCE_MAP.md` and the rules-reviewer checklist were not applied beyond confirming `pop/` is unchanged.
- Mutation testing of the implementer's tests was not done beyond the non-vacuity checks above.
