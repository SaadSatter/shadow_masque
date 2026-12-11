---
handoff_id: HO-TR3-REFREEZE-evaluation-specialist
task_id: TR3-REFREEZE
date: 2026-12-08 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR3-REFREEZE.md@main; reports/FREEZE-TR3-fix-bug-fix.md@dd54d63 (fix/FREEZE-TR3); reports/FREEZE-TR3-qa.md@c621b0c (gate/FREEZE-TR3-qa); reports/TR3-CRITERIA.md@c85c081 (gate/TR3-CRITERIA); reports/TR3-LAUNCH-eval.md@cd19aad (gate/TR3-LAUNCH-eval); DECISIONS rows 286, 287
source_branch: gate/TR3-REFREEZE
source_commit: the commit containing this file (base dd54d63)
reviewed_commit: dd54d63
verdict: ACCEPT (re-frozen; every result identical)
---

# TR3-REFREEZE

No training, H7, heldout, V7 or --live. Scope: re-run the TR-2 control on dd54d63, confirm identity with c85c081, regenerate the manifest.

## Result: every result is identical

Re-ran `python -m evaluation.tr3_criteria run --label tr2-control` (TR-2 weights, SHA 254690a8...6ebab, 11 cells, 704 games each, 7,744 games, greedy seed 10000, sampled 60000..60009, same starts and games) on dd54d63.

- 7,744 rows, same gid set, same order as `tr2_control.jsonl`.
- `state_hash` and `result` equal in all 7,744 rows. Every field is equal except `wall_s` (wall-clock timing; differs in 7,726 rows, as expected).
- Hash of the rows with `wall_s` removed is equal in both files: `3e0cd251863cb6dee64cd82356768d2567954d2bb06a67056acc993dac81643f`.
- The raw file hash of the new run (`e8206fbd...281e`) differs from `683f1e12...8093` only because of `wall_s`. I did not replace the committed control file: the manifest still pins `683f1e12...8093`, so the control results hash is unchanged.
- `tr3_thresholds derive` on old and new: byte-identical output (all nine thresholds, wins, spike deaths, time_up, losses). Thresholds untouched.
- C9 sweep loops: greedy 12 of 704 (lurk 6, lurk-spk1 6), as before. Replay: 55 games, 0 mismatches.

## Checksum

| | SHA-256 of PROTOCOL_MANIFEST.json |
| --- | --- |
| old (c85c081, stays in history) | `12478b09f36a093471d77a9a74304383a21c647b037614acd41afe3dab006790` |
| new (this commit) | `c79332a35d4154ea379e9955366f842596886797a500a7b174b17b0dccf412ec` |

Rebuilt twice, identical bytes. Written to `PROTOCOL_MANIFEST.json` and `.sha256`. The inner `protocol_sha256` is unchanged (`31a3d097...ff0dff`); the only top-level manifest key that differs is `code_sha256`. Control, seeds, game counts, opponents, starts and thresholds are unchanged.

## Which file hashes changed (old to new, first 12 hex)

Evaluation-side (the F1 repair; expected):
- `evaluation/pt6_eval.py` 97124ab18849 to 7787f74b7e8d
- `evaluation/tr3_criteria.py` 47ce9f9f5126 to a1ae41015e23

Trainer-side, the three expected differences, now pinned at their candidate SHAs (the protocol is frozen at the training commit):
- `evaluation/controllers.py` eb97956cb5fb to 3eb818e22287
- `tools/rl/env.py` 5c463c43649b to b2114e22b570
- `tools/rl/train.py` dd962674ca19 to 14a26c1570c3

Added to the pinned set (the manifest globs `tools/rl/*.py`; 70 entries became 72):
- `tools/rl/snapshot_gate.py` 275836b9795e
- `tools/rl/train_tr3.py` 25023fb35b1f

The candidate hashes for env, train and controllers equal those in TR3-LAUNCH-eval section 1. The two test files in the manifest, all of `pop/`, all of `agents/`, the other evaluation files and `train_distribution.json` are unchanged.

## Gate 2 headings

Leak findings: none; no encoder, observation, engine or bot file changed.
Baseline fairness: unchanged (bot sources hash-equal).
Reward and training method: not touched.
Checkpoint reproducibility: TR-2 weights loaded by SHA; same results.
Train / held-out separation: no heldout, V7 or H7 read; limits from TR3-CRITERIA stand (all 64 starts are training starts).
Evaluation validity and confounds: unchanged; the F1 repair alters no game outcome.
Local inference performance: about 8 to 9 games/s on a loaded shared machine (7,744 games in roughly 15 to 16 minutes); not a formal measurement.
Replay and fallback: 55 replayed, 0 mismatches; fallbacks and policy_errors equal to control (0).
Training-run readiness: protocol re-frozen at the new checksum; ready on the orchestrator's FREEZE_SHA once this commit is merged into the freeze.

## Known limitations

The raw control file hash is not reproduced bit for bit by a re-run (`wall_s`); I kept the committed file. I did not run the full test suite (QA runs it in parallel). Scratch scripts are in the session scratchpad, not committed.

## Student decision required

No.
