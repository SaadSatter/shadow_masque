---
handoff_id: HO-TR3-FT-eval-evaluation-specialist
task_id: TR3-FT-eval
date: 2026-12-10 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR3-FT-eval.md@74a2833 (main); docs/final/orchestration/reports/TR3-FT-IMPL-ml-agent.md@4db0153 (ml/TR3-FT, code c10be4a); docs/final/orchestration/reports/TR3-FT-PROPOSAL-ml-agent.md@e5facd9; docs/final/orchestration/reports/TR3-EVAL.md@f511ea5 (gate/TR3-EVAL); decisions #297, #298
source_branch: gate/TR3-FT-eval
source_commit: 4db0153 (base; this report is the only addition)
reviewed_commit: 4db0153 (code c10be4a)
verdict: APPROVE the wiring for the approved command, with 3 conditions and 4 notes (section 7); no defect found. This is a review, not a performance claim.
---

# TR3-FT-eval: evaluation-specialist report (Gate 2, wiring review before training)

Status: done. Nothing trained, no new weights evaluated, no H7, no `evaluation/heldout/**`, no V7 starts, no `--live`, no stash. I read code and logs and ran only unit tests. `tools/rl/logs/tr3-run-1` is not present in this worktree; I used the byte-identical test fixture (sha256 `7723bcee...de7ab`, recomputed equal to the IMPL report's).

## Work completed

- Read the wrapper `tools/rl_ft/train_tr3_ft.py` (204 lines) against `tools/rl/train.py` (`_plan`, `_batch`, per-update and broad evaluation, snapshot gate), `tools/rl/env.py` (starts, kinds), `tools/rl/completion.py`, `evaluation/tr3_criteria.py` (strata), `evaluation/tr3_thresholds.py` (`derive`, `judge`, `mix_check`) and the TR3-EVAL rows.
- Confirmed `git diff --stat 7996dc5 4db0153 -- agents tools/rl pop evaluation` is empty: the trainer, encoder, engine and evaluation code are those TR-3 was trained and scored with.
- Ran `uv run --frozen --all-extras pytest -q -p no:cacheprovider tests/test_TR3_FT.py tests/test_TR3_FINAL.py tests/test_rl_train.py tests/test_tr3_thresholds.py`: **57 passed in 33.98s** (including manifest regeneration byte-equal to `c4a0034e...`). I did not run the full suite (QA does).

## 1. Training opponents and starts: nothing from the evaluation "out" stratum, held-out or V7

| Check | Result |
| --- | --- |
| Mix kinds (`FT_MIX`): lurk-spk1 30, b4-spk1 14, disguise-spk1 10, weapon-spk4 14, kick-v1 10, snapshot 22 | Strata in `evaluation/tr3_criteria.OPPONENTS`: lurk-spk1, b4-spk1, disguise-spk1, weapon-spk4 are `in`; kick-v1 is `train-only`; snapshot is self-play. None of the seven `out` cells (weapon-spk3/2/1, baseline-4, -disguise, -weapon, -lurk). |
| Kicker | `OPPONENTS["kick"]`: stratum `train-only`, not in `IN_KEYS`, `OUT_KEYS` or `MEASURED_NOW`, "never a designated test opponent, never H7" (#292.2, #293.1). A reported, ungated twelfth cell. Agrees with the orchestrator's check in #298. |
| Can an `out` opponent enter the batch by fallback? | No. `_plan` plays baseline-4 (the historical `out` cell) only when a drawn `snapshot` finds an empty pool without redistribution. The run uses `--redistribute-no-snapshot`, which draws from the snapshot-free cumulative list while the pool is empty, so `baseline` is never drawn. `mix_check` also flags any kind outside the mix as `stray`. |
| Snapshot opponent | Pool entries are the learner's own actors (at updates 5 and 10 exactly TR-3-final, actor frozen). TR-2 and TR-3 are not evaluation opponents. In-sample. |
| Starts | `_combo` draws from `env.TRAIN_STARTS` (the 16 T28-prep pairs). `evaluation/t28prepdist/check_separation.out`: "T intersect H6 cells: []"; V7 duel starts are not in the list. The source-scan test in `test_TR3_FT.py` finds no `heldout`, `h7`, `--live`, `pop`, `evaluation` or network import in the new file. Seed 1 gives episode seeds `100003 + i` and rng seeds `7919 + i`, clear of the evaluation seeds 10000 and 60000..60009. |
| Monitoring only (note F2) | `train()` plays 8 greedy episodes per update and a broad evaluation every 25 updates against `baseline-4` (`env.baseline_opponent()`), the historical C2 `out` cell (key `b4`), on training starts. These episodes are never in the batch (no gradient), no checkpoint is chosen from them, and the trainer is byte-identical to TR-3's, so the exposure equals TR-3's. The final check (2 seeds, tuning starts) is the same. Disclose it; it is not selection. |

## 2. Penalty and warm-up cannot reach evaluation scoring

- The wrappers exist only inside `installed()` and are restored in a `finally` (tests: no residue after exit, exception or bad sha; double install refused). Nothing in `evaluation/`, `agents/` or `pop/` imports `tools.rl_ft` (grep: only the new file and its test mention it).
- The penalty is applied to copies inside the wrapped `_batch`. The episode dicts that feed `mean_return`, `mean_terminal`, `diag`, `games.jsonl` and the snapshot gate are untouched. The evaluation harness scores `reason == "draw:time_up"` from the engine outcome in its own rows (`judge`, C5); it shares no code path with the trainer's reward.
- Penalty condition: `outcome == "draw:time_up"` and `status` not starting `aborted`; last reward only; 0.25; once per episode. Per the IMPL tests, wins, losses, `both_died`, aborts and empty episodes are not penalised.
- The warm-up (first 10 non-empty-batch `ppo.update` calls) fits only the critic with a private Adam state. The actor is a separate MLP in `ppo.py` (no shared layer, so the "shared layers" wording in #298 does not apply); tests show bit-identical actor arrays and logits through the warm-up and a first actor step on update 11.
- Neither exists at inference: the exported `weights.json` is the 263-64-64-11 actor only, loaded by `load_net_tr3` with its SHA, so the shipped rival cannot read the penalty or critic.
- Observation, action vocabulary, hidden-information, encoder and replay files are byte-identical, so TR3-EVAL's C8 key-path, legal-vocabulary and source-scan results carry over in design; they must be re-run on the new weights (section 6).

## 3. The locked protocol applies unchanged

- `PROTOCOL_MANIFEST.json` sha `c4a0034e...` regenerates byte-equal. It hashes `tools/rl/*.py` and not `tools/rl_ft/`, so "same locked protocol" holds literally, but the manifest does not cover the training wrapper (condition C-1).
- Conditions for TR-3-FT are exactly TR3-EVAL's: 64 development conditions, greedy seed 10000, sampled seeds 60000..60009 at T = 1.0, engine 888172a, protocol sha `bafaf7c2...`, eleven gated cells (7,744 games) plus the kicker cell (704), thresholds 148 / 205 / 64 / 20 and 18 / 71 / 148 / 12 and 124, the unmodified `tr3_thresholds judge` against `tr2_control_rc4.jsonl`. No threshold, cell, seed or start may change.
- The design of this run was chosen after seeing TR-3's results on these same development conditions (lurk-spk1 is one of the gated C1 cells, and the penalty size was derived from those games). A pass is therefore a result informed by development data, not an independent confirmation. I do not recommend touching the thresholds; the claim must say this (section 8).

## 4. C7 for a warm-started run

The manifest's C7 text names the TR-3 mix (15/11/15/14/20/25). For TR-3-FT the check is `mix_check(rows, mix=dict(FT_MIX))` (the function takes a mix; expected shares are 38.5/17.9/12.8/17.9/12.8 over the five non-snapshot kinds while the pool is empty, then 30/14/10/14/10/22). That is the mix Saad approved in #298 under the same 4 SD rule: a substitution of approved numbers, not a relaxation, and the report must say so.

| C7 clause | For TR-3-FT |
| --- | --- |
| `policy_errors` 0, no `weights.failed.json`, rejections | Applies. `fail_on_policy_error=True` is kept and warm-up rows still run the greedy evaluation. `snapshots_rejected` must be 0 (consecutive 0). A rejection at update 5 or 10 would put TR-3 itself through the gate; treat it as an integrity result, not a retry. |
| `checkpoint_chosen_by_score` false | Applies, true by construction (last actor exported). The warm start is TR-3-final, itself a last checkpoint and not a score selection. "Last weights" must not be read as "better than TR-3"; the evaluation decides. |
| Mix within 4 SD, `opponent_substituted` empty, `opponent_redistributed` = episodes in updates 1 to 5 and 0 after, no invalid fallback | Applies with `FT_MIX`. First snapshot at update 5 as in TR-3. The run is shorter (about 250 updates, about 4,000 episodes), so SDs are larger: an easier pass, not a different test. |
| Completion verdict recorded | `tools.rl.completion` floor (100 updates, 50,000 steps) should be met. Its `learning_signal` reads `train_win_rate_vs_baseline`, `None` in any mix run (no `baseline` kind), so that field is not meaningful here, as for TR-3; record the verdict as given and do not read it as strength. |
| Warm-up rows with zero policy loss | Updates 1 to 10 log `policy_loss` 0, `clip_frac` 0, `entropy` 0 (actor not evaluated); `value_loss` is the critic's. `ft_events.jsonl` marks them `critic_only: true`. By design: C7 checks no loss value, so these rows must not be read as collapse or counted as actor updates. Any loss or entropy curve starts at update 11. Their play is TR-3's, so the first greedy-evaluation rows say nothing about the fine-tune. |
| Extra checks for this run | (a) exported sha256 differs from `7723bcee...` (a run with fewer than 11 non-empty updates would export TR-3 unchanged); (b) `ft_events.jsonl` has 10 `critic_only` rows then `false`, and `penalty_total` = 0.25 x `time_up_penalised`; (c) per update, `time_up_penalised` equals the genuine `draw:time_up` count in `games.jsonl`; (d) `mean_terminal` and `mean_return` are unpenalised, so they compare with TR-3's log. |

## 5. Method and reproducibility

- Reward: terminal +/-1, draw 0, TR-3's shaping unchanged, plus -0.25 on a time-up (a quarter of a loss), so win > draw > loss holds and the terminal dominates. It reads only engine outcome and status inside the trainer. The proposal itself notes that discounting dilutes it (0.25 x 0.995^600 = 0.012 at the first decision); I make no prediction.
- Seed 1, 1,200 s, 2 workers, lr 2e-4 and the mix reach `config.json` through `asdict`. The entry point refuses an existing out dir, a missing `--init-sha256` and a wrong sha before creating anything. Episode seeds and order do not depend on the worker count, but with a wall-clock cap the update count depends on machine speed, so the run is not bit-reproducible by seed alone (note F4). Record the actual update count and run `python -m tools.rl.replay <run>` as for TR-3. A same-seed retrain is not required.
- The run needs `tools/rl/logs/tr3-run-1/weights.json` in the frozen worktree (untracked; it lives in `sm-tr3-run`). The fixture `tests/fixtures/tr3_ft/tr3-run-1-weights.json` has the same sha256 and may be used instead; the SHA check protects either path. The command Saad approves must quote the path actually used.

## 6. Evaluation plan for TR-3-FT (after the weights exist and Saad has approved the run; not run here)

Same commands and conditions as TR3-EVAL, new label and sha, new output directory `evaluation/results/TR3-FT-EVAL/`:

1. Recompute the manifest sha (`c4a0034e...`), the new weights sha256 against `summary.json`, and confirm it differs from TR-3's.
2. Per cell, 12 processes (the eleven `MEASURED_NOW` keys and `kick`), as in TR3-EVAL: `python -m evaluation.tr3_criteria run --weights <run>/weights.json --sha <sha> --label tr3-ft --vocab tr3 --opps <key> --out <part>`; merge; `python -m evaluation.tr3_thresholds judge evaluation/results/TR3-CRITERIA/tr2_control_rc4.jsonl <tr3_ft.jsonl>`; `tr3_thresholds kick` on the twelfth cell; `criteria_values.py`, `training_record.py` (with `mix=FT_MIX`), `replay_check.py` (120 games, 0 mismatches), the key-path and legal-vocabulary probe, and the leak and encoder tests. Engine 888172a, frozen commit.
3. One table for TR-2 (pinned control rows), TR-3 (`evaluation/results/TR3-EVAL/tr3_final.jsonl`) and TR-3-FT, by cell and overall, greedy and sampled arms apart: wins, losses, time-ups, W/L/D, rival sighted (`sighted` and `first_sight` are in every row), time-ups with and without a sighting, spike deaths (`learner_cause == "died:spikes"`), guard-sweep loops (`sweep_loop`, learner-attributed as C9 and any-cause), Wilson intervals. The two lurk cells and the kicker cell get their own lines. TR-2 and TR-3 numbers come from the committed rows.
4. Search share (finding F1): evaluation rows carry no macro counts; the only shares on record are training-log shares (SEARCH 10 to 2 percent in TR-3's lurk games). For a like-for-like measure I propose a read-only analysis script in `evaluation/results/TR3-FT-EVAL/` that replays the same greedy game keys (the two lurk cells and the kicker cell, 64 games each) with a macro-counting wrapper around the net for all three policies, and accepts a game only if its `state_hash` equals the stored row, which proves the wrapper changes nothing. It must not edit `evaluation/*.py` or the manifest. If it is not run, search share is reported for training games only.
5. C1 to C9 one by one, failures first, whatever the outcome. A miss is reported as a failed trial next to TR-3's (TR-3's failure and its 7,744 rows stay committed). No re-roll, seed change, second run or threshold change.
6. Strata as in TR3-EVAL section 5: `in` cells and the kicker are in-sample; `out` bots are out-of-mix but all 64 starts are training starts; no claim about unseen starts, V7 or H7. Choosing among TR-2, TR-3 and TR-3-FT on the same development rows is itself a selection on that data; the single authorised H7 run, on the chosen policy and once, is the only independent test.

## 7. Findings and conditions

No defect, leak or process finding in the wiring.

| # | Type | Item |
| --- | --- | --- |
| C-1 | condition | The approval quotes the commit and `sha256sum tools/rl_ft/train_tr3_ft.py` (outside the manifest); the run is from a clean worktree at that frozen commit; the run's `provenance.json` or `summary.json` records the same commit. |
| C-2 | condition | Post-run C7 uses `mix_check(..., mix=dict(FT_MIX))`; the report states the substitution and the extra checks in section 4. |
| C-3 | condition | Any snapshot rejection, policy error or `stray` kind makes C7 fail and the run a result, not a retry. |
| F1 | note | Search share cannot be read from evaluation rows; script proposed in section 6, item 4. |
| F2 | note | Per-update and broad evaluations play baseline-4 (an `out` cell) on training starts, monitoring only, identical to TR-3; disclose. |
| F3 | note | The brief's "72 files" versus 83 manifest code entries is explained (72 without `tools_rl`, which has 11); both counts are asserted in `test_the_protocol_manifest_still_matches...`. |
| F4 | note | A time-capped run is not bit-reproducible by seed alone; record the update count and replay logged games. |

## 8. Disclosure text (draft for Saad)

"TR-3 trained for 1,722 updates and failed two of nine pre-registered criteria on the development conditions: 146 wins of 256 in-sample games against a threshold of 148, and 186 time-up draws of 704 against a cap of 71, mostly against the scripted lurker, which it saw in only 6 of 64 games. Those results are kept in the report. After seeing them, a follow-up was designed from those development results: a warm start from the TR-3 weights, a 20-minute fine-tune with the lurker raised from 14 to 30 percent of training games, and a reward penalty of 0.25 for a time-up draw. Because the design was informed by TR-3's failed evaluation on the same development conditions that now judge it, a pass is not independent confirmation; only the one authorised held-out run is. The thresholds, opponents, starts, seeds and scoring code are unchanged from those fixed before TR-3 was trained. TR-3-FT is one training seed. If it fails its thresholds, that is reported and TR-2 stays the shipped rival. The kicking bot is a training-only opponent and is reported separately."

## Acceptance criteria to evidence

| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Training excludes every `out` or held-out opponent and V7/H7 starts; kicker train-only | Yes | section 1 |
| 2 | Penalty and warm-up cannot affect evaluation scoring | Yes | section 2 |
| 3 | Locked protocol `c4a0034e...` applies unchanged | Yes, with the informed-design caveat | section 3; manifest test passes |
| 4 | C7 applicability, warm-up zero-loss rows | Yes | section 4 |
| 5 | Evaluation plan for TR-2, TR-3, TR-3-FT with the requested measures | Yes (search share needs the F1 script) | section 6 |
| 6 | Disclosure text | Yes | section 8 |
| 7 | No training, new-weights evaluation, H7, heldout, V7, `--live` | Yes | header |

## Tests run

```
uv run --frozen --all-extras pytest -q -p no:cacheprovider tests/test_TR3_FT.py tests/test_TR3_FINAL.py tests/test_rl_train.py tests/test_tr3_thresholds.py
57 passed in 33.98s
git diff --stat 7996dc5 4db0153 -- agents tools/rl pop evaluation   (empty)
sha256sum tests/fixtures/tr3_ft/tr3-run-1-weights.json   7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab
```

## Known limitations

- Wiring review only. The forked-worker and full-run path were not executed (the IMPL tests stub the rollouts), so a crash at launch is possible; it would be a result, not a retry.
- No isolated inference latency measured; inference code is unchanged (TR3-EVAL's 6.5 ms per decision interval upper bound stands for the same architecture).
- The full suite is QA's and is not claimed here.

## Unresolved findings

None that block approval. F1 to F4 are notes; C-1 to C-3 are conditions.

## Requested next action

Orchestrator: Gate 3 on this report and QA's. If both pass, bring Saad the exact command from the IMPL report with the commit and the wrapper file hash (C-1). After the run, the Evaluation Specialist runs section 6.

## Student decision required

Yes, Saad's: approval of the exact training command and commit (#298 requires it before any run), and later whether any policy is promoted after the results.
