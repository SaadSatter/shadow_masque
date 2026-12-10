---
handoff_id: HO-TR3-FINAL-ml-agent
task_id: TR3-FINAL
date: 2026-12-10 ET
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR3-FINAL.md@3733705 (main); DECISION-293-TR3-FREEZE-2026-12-10.md@3733705; reports TR3-WIRE-ml@fc260b5-line (ml/TR3-WIRE), TR3-WIRE-qa@94692fc, TR3-WIRE-eval@7234f00, TR3-WIRE-fix@045545c, TR3-WIRE-fix-qa (all read from the merged tree)
source_branch: freeze/TR3-final
source_commit: 73ce79a (code, tests, manifest; the report commit follows it and changes only this file)
reviewed_commit: n/a
verdict: n/a
scope: final TR-3 freeze: manifest on the RC4 control, C7 wording, kicker as reported twelfth cell, full suite
next_action: QA independent review, then Saad approves the frozen configuration after RC5 playtesting
student_decision_required: yes (approve the frozen commit and the D6 command; training stays unstarted)
---

# TR3-FINAL: ml-agent report

Status: done. No training, no optimiser step, no H7, `evaluation/heldout/**` not opened, no `--live`, no `git stash`, `agents/rl/weights/**` untouched, `../sm-play-rc4`, `../sm-play-rc5` and servers untouched.

## Final freeze

- **Final commit to approve against:** `73ce79a1263cb6daf260fe8683c7b0165e832d4f` on `freeze/TR3-final` (the code head; the report commit after it changes only `docs/`). The report commit is recorded by the receiver.
- **Manifest:** `evaluation/results/TR3-CRITERIA/PROTOCOL_MANIFEST.json`, SHA-256 `c4a0034ea0b767cf91fc80b95a6ad6f35ed301d42d8b10ee9f9dc3508eb73a76` (in the `.sha256` file; a test regenerates the manifest from the tree and requires it byte-equal).
- **Branch:** `origin/gate/TR3-WIRE-fix-qa` (8fcc8a7) plus merge commit of `origin/gate/TR3-WIRE-eval` (7234f00), then one commit of mine. Merge commit, no force.
- Pin changes to existing code: none under `agents/`, `pop/`, `tools/`, no existing test edited. Changed: `evaluation/tr3_thresholds.py`, a comment in `evaluation/tr3_criteria.py`, the manifest and its `.sha256`, new `tests/test_TR3_FINAL.py`.

## 1. Manifest pins the RC4 control (verified, not assumed)

`tr3_thresholds.manifest` now calls the new `verify_control` and refuses (ValueError) unless every row of the control matches. Verified on `tr2_control_rc4.jsonl` (sha256 `846b67a4945d6def8ea5b1ccbccfb2b57a41c9a2e60efb02e79e0ece8c61f3cb`, recomputed here):

| Item | Value in all 7,744 rows |
| --- | --- |
| engine commit | `888172a` (no commit has touched `pop/` after it: `git log 888172a..HEAD -- pop` is empty) |
| policy label | `tr2-control-rc4`, vocabulary `tr2`, policy ppo-scroll-run-3 (TR-2) |
| weights sha256 | `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab` |
| evaluation config | protocol sha256 `bafaf7c24bb9a47dce1cc4b5173743c8ed6b9ab312848fe61d0bd9142a6301e5` (equals `C.protocol_sha()` now); 64 development conditions (V7 and held-out excluded), greedy seed 10000, sampled seeds 60000..60009, T = 1.0 |
| gids | unique, exactly the protocol's 7,744 |
| policy_errors / fallbacks | 0 / 0 |

Thresholds C1 to C9 are unchanged and are no longer provisional. `thresholds_frozen == derive(RC4 control)` and the stale control derives the same nine values (a test checks both): C1 >= 148 of 256, C2 >= 205 of 448, C3 <= 64 of 704, C4 spk4 >= 20 and spk2 >= 18 of 64, C5 time-up <= 71 and aborted 0, C6 <= 148 of 352, C9 greedy <= 12 of 704 and sampled <= 124 of 7,040. C7 and C8 are not control-derived.

Markers removed from the manifest: `status` "CODE FREEZE ONLY", `control.status` "STALE", `thresholds_frozen.provisional`, and the reference to `tr2_control.jsonl` (the `control_note` argument is gone; a test greps for "provisional", "STALE", "CODE FREEZE ONLY" and `tr2_control.jsonl`). The stale file itself stays in the repository as history, still refused as an output path by `_guard_out`.

## 2. C7 wording (before / after)

Before (`derive()["c7"]` tail and the module docstring): `opponent_substituted empty; opponent_redistributed 16 then 0` and `opponent_redistributed == 16 for updates 1-5 and 0 after`.
After: `opponent_substituted empty; opponent_redistributed equals the episodes of the update while the snapshot pool is empty (updates 1-5) and 0 once it is not`; docstring: `== the episodes of that update while the snapshot pool is empty (updates 1-5) and 0 after (what mix_check compares; at 16 episodes per update that is 16 then 0)`.
`mix_check` is untouched; a test shows the same accept/reject at 16 and at 24 episodes per update and rejects a wrong value. The mix text (20/14.7/20/18.7/26.7/0 and 15/11/15/14/20/25) is unchanged.

## 3. Kicker as the twelfth reported, ungated cell

In the manifest under `reported_cells.kick` (and `game_counts.reported_ungated_cells: 1`), `gated: false`, `threshold: null`, decision #293.1. The eleven gated cells, 7,744 games and `PROTOCOL` (hence `protocol_sha256`) are unchanged. Stratum is labelled train-only (in-sample, no generalisation claim).

- Same 64 conditions, seeds and temperature: 704 games per policy (64 greedy, 640 sampled).
- TR-2 reference pinned: `evaluation/results/TR3-WIRE-eval/tr2_control_rc4_kick.jsonl`, sha256 `c32ffb31f6f981300b90423181add6641783aa50a4d187dd3f25e106d3bf363a`, 704 rows, verified by the same `verify_control` (engine, label, weights, protocol, gids).
- TR-3 side, identical conditions, to run later: `python -m evaluation.tr3_criteria run --weights W --sha HEX --label NAME --vocab tr3 --opps kick --out FILE`, then `python -m evaluation.tr3_thresholds kick FILE` (new `kick_report`).
- Reported per arm, for both the kicker seat and the policy seat: win rate with Wilson 95%, kick attempts, successful kicks (kicks that knocked a rival down), guard knockdowns, disarms by kick and other, hearts lost within 30 and 60 frames of a kick knockdown (any cause; not proven caused by the kick), knockdowns on an armed victim.

TR-2 reference values (all 704 games, from the manifest):

| Measure | TR-2 vs kicker |
| --- | --- |
| wins / games | 425 / 704 = 0.6037 (Wilson 0.5671 to 0.6392); greedy 36 of 64 (0.4409 to 0.6771); sampled 389 of 640 |
| kicker kick attempts | 656 |
| successful kicks (knockdowns of TR-2) | 157, in 124 games |
| disarms by kick | 14 (other disarms of TR-2: 128) |
| hearts lost within 30 / 60 frames | 41 / 125 |
| knockdowns with TR-2 armed | 114 |
| TR-2's own kicks | 0 (it has no KICK) |

The TR-3 numbers do not exist yet. No threshold was added (#293.1).

## 4. Training configuration unchanged (#293.4)

`git diff origin/gate/TR3-WIRE-fix-qa -- agents tools pop tests` is empty (only my new test file is added). Mix 15/11/15/14/20/25, pre-snapshot redistribution (kicker 26.67 percent, others 20/14.67/20/18.67), knockdown reward 0, D6 command identical to TR3-WIRE-ml section 5 (a test compares this report's command with that one byte for byte). The three test narrowings (#293.3) are as approved and untouched; no new exemption.

## 5. Known limitation (#293.5)

A truncated or corrupt JSON line in an existing output file makes `tr3_criteria run` and `control` raise `json.JSONDecodeError` (a traceback, not a `refused:` message and exit 2). `_guard_out` reads the file before anything is opened for writing and before the checkpoint loads, so it can never modify, append to or truncate an existing results file and plays no game. Test: `test_a_malformed_results_line_raises_and_cannot_modify_existing_results` (file byte-identical afterwards, for `run` and `control`). Operational consequence: the run stops loudly; the operator repairs or moves the file. Not fixed (QA N6 judged it acceptable).

## 6. Exact command (nothing run; needs Saad's approval of this exact command against `73ce79a`)

```sh
uv run --frozen --extra play --extra train python -m tools.rl.train_tr3 \
  --out tools/rl/logs/tr3-run-1 --seed 0 --seconds 5100 --workers 2 \
  --opponent-mix baseline-4-spk1=15,baseline-disguise-spk1=11,baseline-weapon-spk4=15,baseline-lurk-spk1=14,baseline-kick-v1=20,snapshot=25 \
  --redistribute-no-snapshot --vocab tr3 --broad-eval-every 25 --broad-eval-seeds 1
```

Preflight before the clock: `git status` clean and `git rev-parse HEAD` equal to the frozen SHA; `tools/rl/logs/tr3-run-1` must not exist (the entry point now refuses an existing `--out`, exit 2). Output: `tools/rl/logs/tr3-run-1/weights.json`, `sm-ppo-mlp-1`, sizes [263, 64, 64, 11], loadable only by `load_net_tr3`. Not a TR-2 warm start; from scratch, seed 0.

## 7. Opponent distribution

| Phase | b4-spk1 | disguise-spk1 | weapon-spk4 | lurk-spk1 | kick-v1 | snapshot |
| --- | --- | --- | --- | --- | --- | --- |
| snapshot pool non-empty (update 6 on) | 15 | 11 | 15 | 14 | 20 | 25 |
| pool empty (updates 1-5; #284 redistribution) | 20.0 | 14.67 | 20.0 | 18.67 | 26.67 | 0 |

C7 checks the realised mix within 4 binomial SD per phase.

## 8. Budget

5100 seconds wall clock, 2 workers, 16 episodes per update (`TrainConfig.episodes_per_iter`), snapshot every 5 updates, pool 6. The number of updates is **not derivable**: no trusted throughput measurement exists (untrained nets end duels early, and I may not run a learning run). It will be known from the log only after Saad-approved training.

## 9. Evaluation criteria (all frozen, thresholds from the RC4 control)

| # | Criterion | Threshold | TR-2 control |
| --- | --- | --- | --- |
| C1 | in-sample strength, greedy, 256 games: wins | >= 148 (Wilson lower > control upper 0.5143) | 116 |
| C2 | out-of-sample non-regression, greedy, 448 games: wins | >= 205 (control rate minus 0.05) | 227 |
| C3 | spike deaths, greedy, 704 games | <= 64 (floor(control / 2)) | 128 |
| C4 | weapon class, 64 each: wins vs spk4 / vs spk2 | >= 20 / >= 18 | 27 / 25 |
| C5 | time-up draws, greedy 704 (aborted 0) | <= 71 | 36 (+35 slack) |
| C6 | losses on tuning starts, 352 games | <= 148 | 148 |
| C7 | training integrity: policy_errors 0, no weights.failed.json, checkpoint not chosen by score, completion verdict, realised mix within 4 SD, opponent_substituted empty, redistributed = episodes while pool empty then 0 | not control-derived | n/a |
| C8 | determinism and hidden information: 0 replay mismatches on 5 games per cell; key paths and vocab unchanged; source scan | 0 | not re-run on RC4 (run at TR-3 time) |
| C9 | guard-sweep loop games, greedy 704 and sampled 7,040 separately | <= 12 and <= 124 | 12 and 124 |
| reported | kicker twelfth cell | none | see section 3 |

Caveats unchanged from TR3-CRITERIA/eval: all 64 starts are training starts (no start-out-of-sample claim), C5 slack equals the control's own count, C9 sampled has natural noise of about 20, one training seed, sampled arm reported not gated for C1 to C6, kicker cell in-sample.

## 10. Tests run

```
uv run --frozen --all-extras pytest -q -rfs -p no:cacheprovider      (clean committed tree 73ce79a, git status empty before; no other pytest running)
4630 passed, 72 skipped, 49 xfailed, 11 warnings in 1071.85s (0:17:51)
```
Load average: 9.92 11.75 10.07 when the suite started (other sessions' idle servers and a background image job only; `ps` showed no other pytest), peaking about 27 shortly after (single pytest process of mine plus other sessions' load), 7.37 mid-run. The 72 skips are the existing ones plus one new: `test_the_final_report_command_is_the_unchanged_d6_command` skipped because this report did not yet exist in the tested tree (71 before). I then ran `tests/test_TR3_FINAL.py` with this report present: `11 passed in 1.92s`. New tests: `tests/test_TR3_FINAL.py` (11 tests). Earlier suites on this line: 4611 (fix) and 4619 plus one websocket timing flake in `test_online_rooms.py` (QA, passed alone); none here.

## 11. Acceptance criteria to evidence

| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Manifest pins RC4 control, identity verified, thresholds unchanged, markers removed | Yes | section 1; `test_the_manifest_pins_...`, `test_no_provisional_...`, `test_the_nine_thresholds_...`, `test_verify_control_refuses_...` |
| 2 | C7 wording corrected, acceptance unchanged | Yes | section 2; `test_c7_wording_...` |
| 3 | Kicker 12th reported ungated cell in the manifest | Yes | section 3; `test_the_kicker_is_a_reported_...`, `test_kick_report_has_every_...` |
| 4 | Training config unchanged | Yes | section 4; empty diff on agents, tools, pop, tests; command test |
| 5 | Three narrowings as approved, no new exemptions | Yes | no test file edited |
| 6 | Malformed-line limitation documented | Yes | section 5 and its test |
| 7 | Full suite clean on committed tree | Yes | section 10 |

## 12. Findings and open items

- [note] The manifest hashes `agents/`, `evaluation/`, `pop/`, `tools/rl` and the two criteria tests; any later change under them requires regenerating the manifest (a test fails otherwise): `python -m evaluation.tr3_thresholds manifest evaluation/results/TR3-CRITERIA/tr2_control_rc4.jsonl evaluation/results/TR3-CRITERIA/PROTOCOL_MANIFEST.json`.
- [note] C8 replay was not re-run on RC4 and `evaluation.tr3_criteria run` has never played a trained TR-3 net (none exists); the control's own state hashes agree with the stale control on 98.2 percent of games, every difference in a weapon cell (Evaluation report).
- [note] Open for Saad: approval of the frozen commit and the section 6 command, after RC5 playtesting. Training is not started.
