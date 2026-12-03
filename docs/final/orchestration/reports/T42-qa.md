---
handoff_id: HO-T42-qa
task_id: T42
date: 2026-12-02 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/T42-eval.md@b0164e9; docs/final/orchestration/tasks/T42.md@a90d851
source_branch: gate/T42-qa
source_commit: b0164e9a2af8fbaf3653bddb278c0602235a809b
reviewed_commit: aa2c0dd27ab20ee68e71b4fbe05edb9af0194595
verdict: ACCEPT
---

# T42: QA (Gate 1) report, verification of the H7 / batch (b) seal

Status: done. Report only: no tests added, no sealed file or test touched, nothing committed to `seal/T42`.

## Work completed
Checked `seal/T42` aa2c0dd (parent 58b6115, one commit) against the brief and the Evaluation Specialist's report. Recomputed the seal facts independently (hashes, diff scope, separation, strata, regeneration), ran `verify_sealed` and `check_frozen` read-only, and ran the full suite in a clean detached worktree at aa2c0dd. No game was played, no ledger write, no H6 run, no training, no paid call, no ports, nothing under `agents/rl/weights`, main checkout untouched.

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | H7 SHA-256 63c61cd6... matches the manifest and the raw bytes | met | `sha256sum evaluation/heldout/H7.json` = `63c61cd6817531c37c2ef4e3cd42c196efb423a44f183ffa548b4a80ab902820`; `git show aa2c0dd:evaluation/heldout/H7.json \| sha256sum` same; `H7.manifest.json` = `{"file": "H7.json", "sha256": "63c61c...2820"}` |
| 2 | `H7.frozen_commit` = 58b6115... | met | file holds `58b6115147b95707147b4455d2aed281529e38cf` plus newline (41 bytes); `git rev-parse 58b6115` is that SHA and it is aa2c0dd's parent |
| 3 | `git diff 58b6115..aa2c0dd` inside the allowed set | met | 6 files: `H7.frozen_commit`, `H7.json`, `H7.manifest.json`, `evaluation/scenarios/validation_b.json`, `tests/test_t28prep_h7_rule.py`, `tests/test_t41_fix3.py`; `run_h7.check_frozen(DEFAULT_FROZEN, ROOT)` accepts and returns 58b6115... (see 8). `git rev-list --count 58b6115..aa2c0dd` = 1 |
| 4 | Only the two authorised test edits, nothing else | met | `git diff 58b6115 aa2c0dd -- tests`: `test_no_h7_or_validation_file_exists_and_the_cli_prints_counts_only` and `test_default_paths_are_the_ones_the_cli_reads` change from "absent" to "exists and sha256(H7.json bytes) == manifest sha256"; rest of each test unchanged (+8/-3 lines in total across the two) |
| 5 | Separation recomputed | met | Own script (scratchpad `chk.py`, `chk2.py`, not committed) using `R.wc`: 16 distinct rival cells in H7 and in batch (b); H7 and batch (b) cells disjoint; both disjoint from the 28 training cells, the 54 used set U, the 54 S2 keep-out cells and the 16 H6 rival cells; 32 guard posts distinct and none in `used_posts()`; min rival column separation 11 (H7) and 9 (b), both at least 9; no guard span within 5 columns of either rival on the same or adjacent world row; guard 2 at least 9 columns from guard 1 where on the same row. Every start: hearts 3/3, nobody disguised, 2 guards, no `other_controller`. Splits: H7 `heldout`, batch (b) `tuning` |
| 6 | Strata 0 ground / 8 ledge recorded | met | Counted by `stratum_of` rule (ground only if both rivals on room row 2): H7 ground 0, ledge 8; batch (b) ground 0, ledge 8. H7 rival cells by world stratum: upper 11, mid 5, ground 0, which matches the report. The report states the consequence (ground "insufficient sample, no claim" at run time) |
| 7 | H6 hash and ledger unchanged | met | `H6.json` SHA-256 `d013152a...a5266`, identical at 58b6115 and aa2c0dd (`git show 58b6115:... \| shasum`); `ledger.jsonl` 348 bytes, SHA-256 `f59c9d95...2ff3`, not in the diff, unchanged before and after my read-only calls |
| 8 | `verify_sealed` / `check_frozen` accept, no game, no ledger touch | met | In the clean aa2c0dd worktree: `verify_sealed(DEFAULT_H7, DEFAULT_MANIFEST)` returned hash 63c61c...2820 and 8 starts; `check_frozen(DEFAULT_FROZEN, ROOT)` returned 58b6115...; ledger SHA before and after identical; `git status` clean |
| 9 | Timestamp precedes any training | met | aa2c0dd committer and author date 2026-12-02T19:50:45-05:00 (00:50:45 UTC on 12-03). The only commit ever touching `agents/rl/weights` is 21efc5d (2026-11-24, T07 run 1). No newer weights on any branch |
| 10 | Full suite on aa2c0dd | met | see below |
| extra | Seal is reproducible | met | In-memory `h7_rule.real_generate()` + `to_scenario_file` + `_bytes` (no write, no `--write-sealed`) reproduces both `H7.json` (SHA-256 63c61c...2820) and `validation_b.json` byte for byte at aa2c0dd |

## Tests run
Clean detached worktree at aa2c0dd (`git status --short` empty before the run):
```
uv run --frozen --all-extras pytest -q -rfs -p no:cacheprovider
2787 passed, 33 skipped, 6 xfailed, 21 warnings in 451.26s (0:07:31)
```
Same counts as the Evaluation Specialist's line. The skips seen include PIL not installed (`tests/test_web_build.py:122`) and the sword-test skips; xfails are the known set. No failures.

## Findings
No blocker, major or minor findings.

Notes (not defects, all already recorded by the Evaluation Specialist, confirmed here):
- N1 (note): the ground stratum has 0 of 8 starts in both H7 and batch (b), below the 4-start minimum. The post-run report must say "insufficient sample, no claim" for ground. The pool is dominated by upper and mid cells.
- N2 (note): `check_frozen` accepts only HEAD that differs from 58b6115 by the allowed set. This branch (b0164e9, which adds report files under `docs/final/orchestration/reports/`) was not itself used for the run-path check; I ran the check on aa2c0dd. The H7 run must be made from `seal/T42` (or a fast-forward carrying only allowed files), not from a tree with orchestration-record commits.
- N3 (note, carried): a direct `run_h7(...)` call without `frozen_commit_path` skips the frozen check; only the CLI is guarded. Reference is vacuous by symmetry (T41-fix3 F4).

## Not checked
- No H7 run, no H6 run, no game of any kind, by instruction. Nothing about policy strength.
- The selection rule's design (decisions #165, #175, #180, #182) was not re-reviewed; only the sealed outputs against its stated checks, plus reproduction by the rule's own code.
- I did not run `check_frozen` on the b0164e9 report tree (see N2).

## Student decision required
none
