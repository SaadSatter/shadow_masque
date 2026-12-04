---
handoff_id: HO-SD-1-qa
task_id: SD-1
date: 2026-12-03 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: reports/SD-1-ml-agent.md@1105c8440200c4b8f3b7a8b97e650f0a22314f40 (ml/SD-1); docs/final/orchestration/tasks/SD-1-qa.md@8d8a22b (origin/main)
source_branch: gate/SD-1-qa
source_commit: 1105c8440200c4b8f3b7a8b97e650f0a22314f40
reviewed_commit: 1105c8440200c4b8f3b7a8b97e650f0a22314f40
verdict: ACCEPT WITH NOTES
scope: Gate 1 for SD-1: reproduce the ML Agent's replays and recount its headline numbers; docs-only diff and backlog reconciliation; the three failing ledger tests
next_action: Evaluation Specialist reviews labels; orchestrator decides on wording note N1 and the ledger-test fragility N3
student_decision_required: no
---

# SD-1: QA report (Gate 1)

Status: done. Labels: **observed** (I saw it run), **demonstrated** (a control or recount shows it).

I touched no production code, no existing test and no H7 file, and read none of `evaluation/heldout/**`. No training, no sampled inference, no paid call. My game time: the full `all` replay 30 s, other replays, controls and fixed point about 10 s (about 1 minute in total).

## 1. Reproduction (observed)

| Item | Expected (report) | Got |
| --- | --- | --- |
| checkpoint SHA-256 (`shasum -a 256`, read-only) | a6fac3c8...89eb45 | `a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45` (equal) |
| `check_vs_tr1a.py` against TR-1A `dev_compare_results.json` (`git show d007e7c:...`) | 80 of 80 | `{'compared': 80, 'identical_state_hash_result_frames': 80, 'different': 0}` |
| `REPLAY one "T:p11l:A:b4" 3000 3600` | state b46d4e03b95a9866, trace b00217227917775b | state `b46d4e03b95a9866bf8cb920...`, trace `b00217227917775bd7514fd7...`, draw:time_up, 3600 frames, pattern never_sighted |
| `sd1_controls.py` | 6 C2 draws | 6 of 6 C2 draws; C1 5 wins (123, 123, 183, 183, 381 frames) and V7-5 A draws; `rows` equal the committed `sd1_controls.json` (only `seconds` differs) |
| `sd1_fixedpoint.py` | 500 picks / 1 vector (p11l); 98 / 9 (p04f); 288 / 14 (self) | output equal to committed `sd1_fixedpoint.json` |
| full `sd1_replay.py all` into a scratch dir | 248 games | all 248 game records equal the committed `sd1_games.json` (wall time aside): 0 differ |

The regenerated files agree with the committed ones, so the replays are reproducible in a second checkout, and the TR-1A hashes still match.

## 2. Independent recount (observed; `sd1-qa/recount.py`, output `sd1-qa/recount_output.txt`)

My script reads the regenerated `sd1_games.json` and `sd1_picks.json` and counts with its own code (it does not import `sd1_analyze.py`).

| Claim | Report | My count |
| --- | --- | --- |
| baseline-4 draws, never sighted | 6 of 80 | 6 of 80; 6 of 6 never sighted |
| draw rows vs scripted opponents | 14, all never sighted, 6 trajectories | 14 (6 + 4 + 4); 14 never sighted; 6 distinct trace hashes |
| picks with no live figure | 26,098 of 28,846 | 26,098 of 28,846 |
| SEARCH argmax among them | 32 (0.12 %) | 32 (0.123 %); WAIT 18,347, BLEND 7,687, DISGUISE 32 |
| mean probabilities, no figure | WAIT .412, BLEND .394, SEARCH .181, CLIMB .012 | same |
| SEARCH probability median / p99 / max | 0.24 / 0.38 / 0.59 | 0.243 / 0.377 / 0.594 |
| median top probability, in view / no figure | 0.9986 / 0.617; none >= 0.99 without a figure | same; share >= 0.99 is 0.0 |
| WAIT lock | 500 picks, 1 vector | reproduced by `sd1_fixedpoint.py` |
| mutual SWEEP >= 20 each | 78 of 193 wins; 28 of 73 baseline-4 wins on 15 starts | 78 of 193; 28 of 73 on 15 distinct starts |
| learner throws / loses sword | 0 / 0 | 0 / 0 |
| policy errors, fallbacks | 0, 0 | 0, 0 |
| results | 60/4/0 for each of 3 opponents on training starts; V7 13/2/1 | baseline-4 73 W, 6 D, 1 L (= 60+13, 4+2, 0+1); disguise 60/4/0; weapon 60/4/0 |

Not re-derived by me (they come from `sd1_analyze.py`, not contradicted): the 166 of 179 "opponent moves first" and the 260 unexplained in-range rows.

## 3. Diff and backlog (observed)

- `git diff --name-only 03ead03 1105c84`: 13 files, all under `docs/final/orchestration/` (the backlog, the report, 11 files in `reports/sd1/`). Nothing under `pop/ agents/ tools/ evaluation/ tests/ render/ server/ web/`. 03ead03 is an ancestor of 1105c84. Docs-only: met.
- `main`'s `ML_BACKLOG.md` is the template (header paragraph, empty Demonstrated and Speculative tables). The branch file keeps that paragraph and both table headers and adds one paragraph, 6 demonstrated rows (ML-SD1-1 to 6), 3 speculative rows (7 to 9) and a details section. It is a strict superset; the merge keeps the branch file. Reconciles.

## 4. The three failing ledger tests (demonstrated)

Command: the three tests only (`sd1-qa/ledger_tests.sh`). They use a temporary ledger through their own monkeypatch. I ran no held-out evaluation myself.

| Checkout | Location | Result |
| --- | --- | --- |
| 03ead03 | outside `.claude/worktrees` (scratch dir) | 3 passed in 0.78 s |
| 03ead03 | inside `.claude/worktrees` (my worktree, detached) | 3 passed in 0.48 s |
| 1105c84 | outside `.claude/worktrees` | 3 passed in 0.60 s |
| 1105c84 | inside `.claude/worktrees` | 3 passed in 0.58 s |

So the failure is not the path, not the worktree location, and not introduced by the branch (all four pass clean).

Cause, demonstrated by control: a held-out run refuses with exit 2 when `git status --porcelain` shows any tracked change (`evaluation/suite.py` `_dirty` and `git_state`, `manifest.require_known_clean_tree`; only the ledger files are exempt). In the 1105c84 scratch checkout I appended one blank line to the tracked `ML_BACKLOG.md` and re-ran the same three tests: 3 failed, with `test_eval_suite.py:332 assert 2 == 0`, `test_qa_T08_probes.py:100 assert 2 == 0` and `test_qa_T08_probes.py:141 DID NOT RAISE KeyboardInterrupt`. That is the ML Agent's signature (exit code 2; the third test does not see its `KeyboardInterrupt`). I reverted the line and removed the scratch worktrees. The ML Agent's report says it edited the report and the backlog (tracked files) while the 15-minute suite ran, which fits. Finding: environmental (a dirty working tree during the run), not a defect in the branch. The orchestrator's 0-failure suite at 03ead03+TR-XR is consistent.

## 5. Acceptance criteria

| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | `check_vs_tr1a.py` 80/80 | met | section 1 |
| 2 | REPLAY p11l state and trace hashes | met | section 1 |
| 3 | `sd1_controls.py` 6 C2 draws | met | section 1 |
| 4 | Recount: never-sighted 6/80 and 14, SEARCH 32 of 26,098, WAIT-lock 500, SWEEP 78/193, 248 games 1 loss | met, note N1 | section 2 |
| 5 | Diff vs 03ead03 docs-only; backlog reconciles with main | met | section 3 |
| 6 | Three ledger tests at both commits, both locations; environmental or real | met | section 4: environmental (dirty tree) |
| 7 | No training, sampled inference, H7, real held-out run; game time under 10 min | met | about 1 minute; no `evaluation/heldout/**` file opened |
| 8 | Checkpoint SHA verified, read-only | met | section 1 |

## Tests run

```
uv run --frozen --all-extras pytest -q -rf --tb=line <the three ledger tests>   (4 clean checkouts)
3 passed (0.78 s, 0.48 s, 0.60 s, 0.58 s)
same command, 1105c84 scratch checkout with one tracked file modified
3 failed in 0.30s
```

I did not run the full suite (15 minutes; the brief asks for the three tests only).

## Findings

- [minor] N1: `reports/SD-1-ml-agent.md` section 4.10 and `ML_BACKLOG.md` ML-SD1-7 say "one loss in 248 games". The 248 include 40 self-play games, and 2 of those are recorded as "loss" for seat A (`S:V7-1:A:self`, `S:V7-6:A:self`; the same policy wins as seat B, and the report's own section 3 table shows V7/self 0/6/2). Against scripted opponents it is 1 loss in 208. Wording and denominator only, no number is wrong. Suggest "1 loss in 208 scripted-opponent games".
- [minor] N2: the independent unit for the baseline-4 draws is about 4 starts (p04f, p11l, V7-1, V7-5), not 6 or 80 games; the report says so in its section 2. Flagged only so the Evaluation Specialist does not treat 80 as n.
- [minor] N3: test fragility, not this branch. The three ledger tests fail whenever any tracked file is modified, so editing a document while the full suite runs yields three spurious failures (exit 2). Reproduction: section 4. Owner: whoever owns `evaluation/suite.py` or those tests (Tech Lead). Either state the clean-tree precondition or have the tests use a clean temporary repository. No action needed for SD-1.
- No blocker or major finding.

## Paths

- `docs/final/orchestration/reports/SD-1-qa.md` (this report)
- `docs/final/orchestration/reports/sd1-qa/`: `recount.py`, `recount_output.txt`, `probe_formats.py`, `ledger_tests.sh`
- Regenerated data used for the recount stayed in the scratchpad and is not committed.

## Known limitations

Greedy deterministic replays only. Hypotheses about sampled inference and the logged self-play mechanism were not tested (out of scope under #207). I did not re-derive every `sd1_analyze.py` output.
