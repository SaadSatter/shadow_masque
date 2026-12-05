---
handoff_id: HO-TR-2-V-qa
task_id: TR-2-V
date: 2026-12-05 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/TR-2-V-ml-agent.md@330bc43 (ml/TR-2-V)
source_branch: gate/TR-2-V-qa
source_commit: recorded by the receiver (head of gate/TR-2-V-qa; this file is in it)
reviewed_commit: 330bc4331fba80ad500c237f338726dae556f4ec
verdict: ACCEPT WITH NOTES
---

# TR-2-V: QA report (Gate 1)

Targeted tests only (another QA runs the full suite). Load average at run: 3.0 to 4.7 (3 users). No held-out, H6 or H7 file opened (`evaluation/heldout/**` untouched); the only H7-related reads were git blob hashes of `run_h7.py`, `h7_decision.py`, `stats.py`. No production code or existing test edited, nothing pushed.

## Tests run (real results)
```
uv run --frozen --all-extras pytest -q tests/test_qa_tr2v_independent.py tests/test_tr2v_figures.py tests/test_tr2v_freeze_facts.py
20 passed in 11.04s      (13 mine + 7 ML Agent's; no skips, local evidence present)
python3 -m tools.rl.analysis.tr2v_figures cmp   .../TR2-cmp                 vs reports/tr2v/cmp_figures.json   -> identical
python3 -m tools.rl.analysis.tr2v_figures train .../scroll-run-3/games.jsonl vs reports/tr2v/train_figures.json -> identical
python3 reports/tr2r/cmp_an.py vs cmp_an.out.txt -> identical
shasum -a 256 -c reports/tr2v/hashes.txt (62 files, run from the evidence base dir): 62 OK, 0 failed
```
My tests (`tests/test_qa_tr2v_independent.py`) do not import `tools.rl.analysis.tr2v_figures`; they re-derive from the raw rows. They skip if the local run folders are absent (the evidence is outside git).

## Acceptance criteria to evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Six #212 criteria rows recomputed | yes | Independent: C1 33/36 needs per-start; I verified WAIT-only 2 vs 63 sighted games, 19 TR-2 draws (9 never sighted), >= 6 starts improved, 0 worsened (tests `criterion_1`). C2 via `cmp_an.py` re-run identical (48.3% vs 29.6% not independently re-derived; definition of "learner-initiated" lives in that script). C3 draws 0.925/0.625/0.225 to 0/0/0 over 40 games each (test). C4 train 0 of 64, V7 1 of 16 = V7-4 A (test). C5 36 collateral starts, only p02f rises >= 10 points, 2 to 9 of 40 (test). C6 on 1,433 paired wins: hearts 0.529 to 0.537, share 7.9 to 8.5, length ratio 0.681 (test). |
| 2 | Self-play / stalemate / regression counts | yes | Training W/D/L for 5 opponent kinds and self-play seat draws 2,780 / 2,691 recomputed from `games.jsonl` (48,288 games); matched blocks W/D/L (greedy b4, wait, lurk; sampled lurk; sampled b4 1,600) equal report 2.2; 28 regressions recomputed independently; committed JSON equals regenerated output |
| 3 | Evidence-inventory hashes (>= 10 incl. weights, 20 snapshots) | yes, exceeded | 62 of 62 hashes OK incl. weights `254690a8...6ebab` (428,208 bytes), manifest `ee4eb32e...be75`, report.json `d37835b8...0475`. All 3,018 snapshots: gzip hash and size, decompressed hash and size equal manifest, file name equals original hash, 3,018 files on disk, 0 mismatches (test) |
| 4 | H7 freeze facts | yes | `h7_decision.py` and `stats.py` blobs equal at the seal `aa2c0dd` and at HEAD with the quoted hashes; `run_h7.py` at ad47780 and at HEAD hashes to `ca5e9e83...`; the `58b6115` blob starts `a517b506`, ends `db934` and differs from HEAD (post-seal change, E2). `allowed_after_seal` excludes `tests/test_e1_i_docs.py`, the run script and decision code (ML Agent's test passes). Statement that no candidate commit C exists was not contradicted (not re-derived from remotes) |
| 5 | Never open heldout / H6 / H7 data | yes | not opened |
| 6 | Tests only `tests/test_qa_tr2v_*.py`, report path | yes | one test file, this report |

## Findings
No blocker, no major.
- [minor] `docs/final/orchestration/reports/TR-2-V-ml-agent.md` section 4.1: the cited hash file lists paths relative to the evidence base directory, not the repo root; `shasum -c` works only from `/Users/saadsatter/Classes/AI_Pract_Building_Games`. Documentation only.
- [minor, note] Brief item "hashes of snapshots" in the report says 62 files hashed; the 16 TR2-cmp row-file hashes are in that list but the report's inventory table points to the list rather than quoting them. Verified here, not a defect.
- [note] Evidence is local only (report 4.3). QA confirms the files exist and match today; reproduction by anyone else depends on Saad keeping or archiving them. Not a defect of this task.
- [note] The task's first criterion line 2.5 ("no significant weakness by proposed thresholds") is an interpretation under unaccepted proposals, labelled as such by the author; I did not re-judge it.

## Not checked
- Criterion 2 (D2 share, Wilson and clustered bounds): only via the committed `cmp_an.py` output (identical), not independently re-derived.
- Criterion 1 exact "33 of 36 testable starts": I checked components (sightings, draw split, no start worse, >= 6 improved) not the testable-start definition.
- Replay-based claims (45 of 45, 27 of 27 stalemate replays) and the tr-LL4 per-pair outlier: not replayed (no engine run requested); per-pair draw cells were checked only through the committed JSON totals.
- Existence of candidate commit C / remote head SHAs (`git ls-remote`): not queried (no network).
- Correctness of `h7_decision.decide` arithmetic and `check_frozen` against a real C..F list: belongs to Gate 2.
- Full suite: not run, by instruction.

## Requested next action
Evaluation Specialist (Gate 2) on sections 2.5 and 3 and the H7 pre-F reading; then Gate 3.

## Student decision required
none.
