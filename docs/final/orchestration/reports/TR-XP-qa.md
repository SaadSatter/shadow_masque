---
handoff_id: HO-TR-XP-qa
task_id: TR-XP
date: 2026-12-04 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: RUN-TR-XP-record.md@origin/main (6d66afa); reports/TR-XP-eval.md@2088faf; tasks/TR-XP-qa.md@origin/main (6d66afa)
source_branch: gate/TR-XP-qa
source_commit: see the branch head (this file's own commit)
reviewed_commit: 2088faf668be1fe754accf7ad177a2538cc39c7e (code d0c6b86; run header git_commit 2088faf, git_dirty false)
verdict: ACCEPT WITH NOTES
scope: Gate 1 of the TR-XP run output (read-only), recompute, report re-run, optional verify
next_action: Gate 2 or Gate 3 as the orchestrator decides; carry F3 disclosure and the notes below
student_decision_required: no
---

# TR-XP Gate 1: QA

Verdict: **ACCEPT WITH NOTES**. No blocker or major finding. The run output is complete, internally consistent, reproducible, and every outcome-table cell is classified as the TR-X section 8 rule prescribes. Notes: one wording sensitivity in the validation S1 cell (N1), one cosmetic non-determinism in `report.json` key order (N2), and a scope limit (N3).

Scope: read-only checks of the output folder. No training, no H7, no new games beyond the optional `verify` in a scratch copy. No production code, tests or output file was modified. My additions: `docs/final/orchestration/reports/trxp-qa/recompute.py` (stdlib only) and this report.

## Classification finding (the specific question)

**Validation S1 "Fewer draws without more losses" is correct under TR-X section 8, even with 7 conditions where sampled lost and greedy did not.**

- Section 8 (proposal @769e06c) defines direction on the **table-level shares**: draw share (`draw:time_up`) and the share of games lost by the subject. Item 6.2 (count of conditions with a sampled loss where greedy did not lose) and item 1(b) are "printed beside it as a count, not used to set the direction".
- Validation S1 vs G, recomputed by me: draw share G 2/16 = 0.1250, S1 9/256 = 0.0352 (strictly fewer). Loss share G 1/16 = 0.0625, S1 11/256 = 0.0430 (not above). Row "fewer / equal or fewer" gives "Fewer draws without more losses on this table (descriptive, one checkpoint, in-sample if tuning)". `classify_cell` (greedy_vs_sampled.py:361) implements exactly this and my independent classifier agrees.
- Same for the other three cells: tuning S1 0.0625 vs 0.0723 and tuning S05 0.0625 vs 0.0820 are "equal or more" so "No reduction of stalemates observed"; validation S05 0.1250 vs 0.1055, loss 0.0625 vs 0.0234 so "Fewer draws without more losses". All four match `report.txt`. Cells are not pooled, and no greedy repeat mismatch (the "unreadable" gate) occurred.
- **Sensitivity (N1, note, not a defect).** The "without more losses" half rests on the greedy arm's single loss (1 of 16 conditions, V7-6) against 11 sampled losses in 256 games spread over 7 more conditions plus V7-6 (per-start sampled S1 losses: V7-1 3, V7-3 1, V7-4 1, V7-5 2, V7-6 2, V7-7 1, V7-8 1; G: V7-6 1). With n=16 greedy conditions one greedy loss moves the greedy loss share by 0.0625, which is more than the whole gap. The label is correct by the pre-registered rule but is the least robust cell: a single fewer greedy loss would have made it "Trade of draws for losses". The draw side is also carried by two starts (greedy draws V7-1 and V7-5; S1 sampled draws 8/32 and 1/32). The eval report should word it with the section 7 counts ("in 7 conditions a sampled replicate lost where greedy did not"), which the runner already prints. This is wording guidance only; the pre-registered text may not be changed after the fact, and I do not suggest changing it.

## Acceptance criteria to evidence

| # | Criterion (brief) | Met | Evidence |
| --- | --- | --- | --- |
| 1 | Output hashes match the record | met | `shasum -a 256` of rows-tuning, rows-validation, replay-full.json, report.json, report.txt equals the five hashes in RUN-TR-XP-record.md (559ce417…, cf46c017…, e13d9308…, cb764b81…, 9dab661d…). |
| 2 | Row counts equal the plan (1,056 + 528 + 48 repeats) | met | tuning 1,088 = 32 x (1 G + 16 S1 + 16 S05) = 1,056 plus 32 G repeats; validation 544 = 528 plus 16 repeats; 48 repeats total; 1,632 rows. `recompute.py`: per-(arm,kind) counts exact, game_ids unique. `plan` says 1,584 / 1,632. |
| 3 | Settings, seeds, arms, checkpoint in headers and rows | met | Both headers: opponent baseline-4, seeds 30000-30015, git_commit 2088faf, git_dirty false, weights_sha256 and file sha256 a6fac3c8…89eb45, same scenario hashes, same approval text. Rows: temperatures G None, S1 1.0, S05 0.5; greedy seed 30000 and repeat 30015; sampled 30000-30015; 8 starts per table; every row carries the same weights SHA and opponent. The checkpoint at the recorded path re-hashes to a6fac3c8…89eb45 (checked in the scratch `verify`). |
| 4 | Tuning-hash commit precedes validation header | met | main 3b28606 (Fri 2026-12-04 02:12:37 -0500) adds the line with rows-tuning.jsonl SHA 559ce417…; header-validation.json `started` 02:12:39. The hash in the commit equals the file's current hash. Margin is two seconds, so the order rests on the commit timestamp versus the header's `started` field; I could not check the header file's write time independently of the run's own record. |
| 5 | `replay-full.json` passed and covers the whole replay set | met | passed true, failed [], skipped []; all six items passed (rows_checkpoint, rows_complete, same_process, recorded_outcome with result/reason/status/fallbacks/sampler_fallbacks/policy_errors, replay_without_policy, fresh_processes). My own replay-set definition (all G, sampled seeds 30000/30001, every sampled draw/loss/abort/fallback/error) gives 424 ids; `verified_game_ids` contains all 424 (n_replayed 424, no extras). |
| 6 | `report` re-run in a scratch copy gives identical output | met, with N2 | Scratch copy of the output folder, `report` re-run (rc 0): `report.txt` byte-identical (9dab661d…). `report.json` has a different byte hash (7c795fae… vs cb764b81…) because dict key order differs between processes (e.g. "tuning"/"validation" ordering inside cells); after `json.loads` and `sort_keys` re-dump the two are equal. No value differs. |
| 7 | Per-cell W/D/L and per-start draw rates recomputed independently | met | `recompute.py` (reads rows only; no repo imports). Tuning G 30/2/0 (n=32), S1 458/37/17 (512), S05 464/42/6 (512). Validation G 13/2/1 (16), S1 236/9/11 (256), S05 223/27/6 (256). All 12 numbers equal the runner's. Draw reasons are all `draw:time_up`; no aborted games, no fallbacks, no policy errors in any row. Condition counts: tuning S1 10 and S05 2, validation S1 7 and S05 2, greedy-draw conditions with a sampled non-draw 2/2/2/0 as printed. Greedy repeat equals main for result, state_hash and trace_sha in all 48 conditions. |
| 8 | Every cell classified per the TR-X table, specifically validation S1 | met | See "Classification finding". |
| 9 | Optional `verify` in a scratch copy | met | Run in a scratch copy: `{"passed": true, "failed": [], "skipped": [], "n_replayed": 424}`, rc 0, 4 min 16 s (the run record says 221 s). The scratch copy is in the session scratchpad, not in the output folder. |
| 10 | No new games, training or H7; output not modified | met | Only `report` and `verify` ran, on the scratch copy. The original folder was read through `shasum`, `head`, `cp` and my script. Nothing under `evaluation/heldout` opened. |

## Per-start draw rates (my recompute, main games, draw:time_up per games)

Tuning: G T4 2/4 (others 0/4). S1 T0 1/64, T4 27/64, T5 2/64, T6 3/64, T7 4/64. S05 T0 1/64, T1 1/64, T4 32/64, T6 2/64, T7 6/64.
Validation: G V7-1 1/2, V7-5 1/2 (others 0/2). S1 V7-1 8/32, V7-5 1/32. S05 V7-1 15/32, V7-4 2/32, V7-5 9/32, V7-6 1/32.
Sampled losses concentrate at tuning T6 (S1 8/64, S05 6/64) and are spread over seven of eight V7 starts for S1. (T9: the draw effect is carried by T4 in tuning and V7-1 and V7-5 in validation.)

## Findings

- **N1 [note]** `report.txt` validation S1 and S05 cells, `evaluation/greedy_vs_sampled.py:361` — the label is correct per section 8, but "without more losses" depends on a greedy loss share from n=16 and one loss. See "Classification finding". Reproduce: `python3 docs/final/orchestration/reports/trxp-qa/recompute.py <OUT>`. Expected and actual agree; this is robustness wording only.
- **N2 [cosmetic]** `report.json` is not byte-reproducible. Reproduce: copy the output folder, delete report.json and report.txt, run `uv run --all-extras python -m evaluation.greedy_vs_sampled report --out <copy>`; `report.txt` matches, `report.json` differs in key order only (`json.loads(a) == json.loads(b)`). Likely set or dict iteration ordering across processes (`PYTHONHASHSEED` is unset in the run header). Expected byte-identical; actual equal in value. Does not affect any figure. Not fixed by me.
- **N3 [note, scope]** F3 disclosure, carry verbatim in the evaluation report: "Outcomes of non-replayed rows were not independently re-derived; only replay-set rows had result, reason, status and fallback counts checked." My recompute checks the rows' internal consistency (counts, seeds, greedy repeat equality, result versus reason), not the game outcomes of the 1,208 non-replayed rows. Reproducibility is verified on macOS-26.5.2-arm64, Python 3.13.5, numpy 2.5.5 only (scope field in replay-full.json).
- **N4 [info]** The run header `pythonhashseed` is null and `forward_path` is pure-python `Net.logits`; both are as recorded in the eval report.

## Not checked

- Games of the 1,208 non-replayed rows were not re-played (no new games beyond verify, by brief).
- Another platform, Python or numpy build.
- Whether the Student or Saad find the wording acceptable; no recommendation, deployment or H7 inference is made or implied. Greedy stays the default (#202 D5).
- `pytest` full suite was not run (no code under review changed; the reviewed commit adds only the eval report over d0c6b86).

## Tests run

- `python3 docs/final/orchestration/reports/trxp-qa/recompute.py /Users/saadsatter/Classes/AI_Pract_Building_Games/sm-xp-runs/TR-XP-d0c6b86`: "ALL CHECKS PASS", exit 0.
- `uv run --all-extras python -m evaluation.greedy_vs_sampled report --out <scratch copy>`: rc 0 (txt identical; json equal in value).
- `uv run --all-extras python -m evaluation.greedy_vs_sampled verify ... --out <scratch copy>`: `{"passed": true, "failed": [], "skipped": [], "n_replayed": 424}`, rc 0.
