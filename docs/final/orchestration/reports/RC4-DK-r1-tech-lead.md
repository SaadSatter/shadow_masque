---
handoff_id: HO-RC4-DK-r1-tech-lead
task_id: RC4-DK-r1
date: 2026-12-09
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/RC4-DK-r1.md@09f102a; reports/RC4-DK-tech-lead.md@14e4f2a; decision #290 @ main
source_branch: task/RC4-DK-r1
source_commit: see the final message
reviewed_commit: n/a
verdict: n/a
---

# RC4-DK-r1: tech-lead report

Status: done (clean full suite). Gate 2 applies (rule change to a rival's attack).

## Work completed
1. Rule numbers (#290.1) match the code: start at the cell nearest the drawn flip, land one cell on without passing the flip's landing, hit only the cell beyond landing (reach 4 standing, 5 running, `test_kick_reaches_a_rival_up_to_four_cells...`), no kick from a hop. R-V10 row now says "approved, #290.1".
2. Both pins re-pinned `5b7b54b` -> `14e4f2a` (the commit holding the final `pop/versus.py`; unchanged since).
3. Spikes test (baf6211): the old kill test moved its spikes to the new landing cell (col 4), so a kick landing directly on spikes is still fatal and explicit; a new test checks the kick flies over spikes it does not land on.
4. test_t41 scrolling `[0-B]`: investigated. Not a camera regression. No camera code changed (`git diff 25f7f06..HEAD` over pop/render/agents touches only `pop/versus.py`, `pop/display_view.py`, `render/*`), and the same random driver on base 25f7f06 versus this branch gives identical window counts and end frames for seeds 1 and 3 (seed 1: 78 obs, 12/15 windows, end 467; seed 3: 42 obs, 4/3 windows, end 246). Seed 0 diverges because its random game plays a KICK: base ends at frame 250 (42 obs, 10/6 windows), now at frame 106 (18 obs, 4/1 windows), the kick landing path ending the game early (R-V10 plus the spike rule). So the single window is an expected consequence of the shorter game. Test seed 0 -> 1, assertion unchanged (`tests/test_t41_qa.py`). Probe script was scratch, not committed.
5. The 3 "unrelated" failures: root cause found, test-environment not code. `test_eval_suite::test_a_real_heldout_run_is_claimed_once_per_frozen_policy` and the two `test_qa_T08_probes` ledger tests need a clean git tree (the CLI refuses a real held-out run with uncommitted changes, decision #64: "error: a real held-out run needs a clean tree"). They failed while I had uncommitted edits and pass once the work is committed (`39 passed, 1 xfailed` for both files). In the previous run the tree was dirty or other worktrees interfered; no code or test change needed. Nothing weakened.
6. No art generated.

## Paths
`tests/test_pt6_spikes_qa.py`, `tests/test_t41_qa.py` (baf6211), `tests/test_t44_qa.py`, `tests/test_t44c1_qa.py`, `docs/RULE_SOURCE_MAP.md` (R-V10 wording), this report.

## Tests run
```
SDL_VIDEODRIVER=dummy uv run --extra play --extra train --extra online --extra model pytest -q -p no:cacheprovider
4284 passed, 71 skipped, 49 xfailed, 10 warnings in 2046.59s (0:34:06)
```
(run on the committed tree at the re-pin commit; the rule-map wording edit came after and is docs only.)

## Findings
None new. Not checked: macOS rendering, live play.

## Requested next action
QA review; Evaluation Specialist re-check under revised R-V10 before TR-3 (#289). Orchestrator: add the 4-frame strip at `DIVE_KICK_STRIP`; Saad to see frames and animation (#290.3).

## Student decision required
No new one; art look check pending per #290.3.
