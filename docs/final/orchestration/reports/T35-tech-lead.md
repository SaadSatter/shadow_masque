---
handoff_id: HO-T35-tech-lead
task_id: T35
date: 2026-11-28
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/T35.md@577a6bf (plus decision #141 and the message of 2026-11-28 at 504c083; decision #143 by message)
source_branch: task/T35
source_commit: 8051671855e52d698847c2381a66bb98ed297aff
reviewed_commit: n/a
verdict: n/a
---

# T35: tech-lead report

Status: done (documentation only; no gameplay, code or test change)

## Work completed
Refreshed `TRACKER.md` (task states T01 to T35, tasks through Gold, Saad's own PPP verbatim per #141), added a dated Risk Register update and a Final G3 production plan to `PROJECT_PLAN.md`, and corrected stale lines in `docs/final/README.md`. Facts come from REVIEW_LOG and DECISIONS on `main` at 577a6bf and from read-only `gh`. Files edited in place; no heading renamed, moved or split (#143). The root `README.md` has no stale coverage-map sentence, so it is unchanged.

## Paths
`docs/final/TRACKER.md`, `docs/final/PROJECT_PLAN.md`, `docs/final/README.md`, this report.

## Acceptance criteria → evidence
| # | Criterion (from the brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Every task's state with evidence links (T01 to T35; T03 merges a251335 and 3e6c769; T30 to T34; T33 PR #17 open; T28 held) | yes | TRACKER.md "Tasks"; T31, T03-fix1, T33, T26, T27 reports exist only on their own branches and are named as such |
| 2 | Alpha, Beta, Gold tasks with owner, verbatim #140 criteria, due, dependencies, links or "not started" | yes | TRACKER.md "Tasks through Gold" |
| 3 | Weekly PPP | yes, replaced by Saad's text | TRACKER.md "Weekly PPP", #141, verbatim; no agent draft (instruction of 504c083) |
| 4 | Risk Register update dated 2026-11-28 | yes | PROJECT_PLAN.md "Risk Register update, 2026-11-28"; G1 history kept; new ratings only as "Proposed" |
| 5 | Final G3 production plan | yes | PROJECT_PLAN.md "Final G3 production plan (2026-11-28)", stale statements superseded by dated notes |
| 6 | README coverage-map statement | yes, with a note | No such sentence in `README.md` or `docs/final/README.md`. Added a dated coverage-map note to `docs/final/README.md` and fixed its stale scope-lock, tracker, playtest and PR #12 lines. See Findings |

## Tests run
```
uv run --frozen --extra train --extra online pytest -q
FAILED tests/test_eval_suite.py::test_a_real_heldout_run_is_claimed_once_per_frozen_policy
1 failed, 2298 passed, 48 skipped, 5 xfailed, 2 warnings in 396.65s (0:06:36)

Re-run alone: `uv run --frozen --extra train --extra online pytest -q tests/test_eval_suite.py::test_a_real_heldout_run_is_claimed_once_per_frozen_policy` -> `1 passed in 0.14s`.
```
(A first `uv run pytest -q` without extras stopped at collection: `ModuleNotFoundError: No module named 'numpy'`, 13 errors. The CI command above installs the `train` and `online` extras. Docs-only change; no code touched.)

Scope check: `git diff --name-only 577a6bf..HEAD` lists only `docs/final/TRACKER.md`, `docs/final/PROJECT_PLAN.md`, `docs/final/README.md` and this report.

## Findings
- [test, not caused by this change] One failure in the full run (`cli.main` returned 2, expected 0, in a held-out claim test); it passes alone. The diff touches only three markdown files and this report, so no code path changed. It matches the "T08 probe failures" flake QA could not reproduce at T30 (REVIEW_LOG), but I did not run it on the base commit, so cause is unverified. QA should re-run it.
- [real status, differs from #139 wording] Official CI is **not queued**. `gh run list -R columbia-university-ai-games/final-saadsatter` (2026-11-28): `Final` succeeded on a251335 (push run 46058158697), on 3e6c769 (push run 46076565357), and on the PR runs 46057961937 and 46076546183. Six earlier PR runs are `cancelled` (cause not recorded). The one `failure` (44949063621, 2026-11-21, 32fa606) predates the migration. Written this way in PROJECT_PLAN.md.
- [dev CI] Run 46076569276 success on `main` 54445c2. Run 46210678040 on 577a6bf was `in_progress` when read; not claimed.
- [STATUS.md disagrees] It still says gameplay on `main` is unchanged since 721b3e6 and lists nothing after 2026-11-24; `main` has PR #11, #12, #13, #14, #15, #16. I used REVIEW_LOG and DECISIONS. STATUS.md is out of scope for this task.
- [stale, out of permitted paths] `docs/final/CONFIGURATION.md` B2 (line 228) still says the formal coverage map "is not written yet". Not edited (not permitted). The official root `README.md` line 37 has the same stale sentence ("placeholders for Saad to decide"); fix it at the official refresh step. Per #143 any edit must be in place.
- [wording] The PPO "NOT SUPPORTED" and "no paid live evaluation run" lines: the second is "none recorded in REVIEW_LOG or the decisions for the final project" (the `traces/live` files are the midterm's); QA should confirm.
- [unverified] Dates `mergedAt` for PR #11 are UTC (2026-11-26 03:18Z); I wrote the draft facts only into this report, not the tracker, since Saad's PPP replaced mine.

## Known limitations
Report links for T03, T03-fix1, T31, T33, T26, T27 point to branches, not `main`. Owner roles for Alpha, Beta, Gold are proposals. The T33 gate reports were not read; its row relies on REVIEW_LOG.

## Unresolved findings
None blocking. CONFIGURATION.md B2 and the official README line are outside this task.

## Proposed production decisions (all "Proposed — for Saad's approval"; none in force)
Also listed in TRACKER.md, "Proposed — for Saad's approval":
- P1 the owner-role column for A1 to G3 (#140 gives checks, not owners);
- P2 define "aborted" (runner abort, not a win, draw or time-up) and the number of duels and seeds for "a full 5-minute duel vs the AI";
- P3 confirm what "the approved budget" for the fuller live suite is: decision #8 (under $1 total, smoke only) or a new figure; Saad's #141 says no new evaluation runs, which also bears on B3;
- P4 the combat-balance test plan is drafted by the evaluation-specialist and approved by Saad; fixes follow the B2 approval rule;
- P5 which date is the G4 deadline (Sat 5 Dec per FINAL_REQUIREMENTS section 6, Mon 7 Dec per the G1 plan) and its exact time;
- P6 re-read dev and official CI with `gh` on each milestone day and record run ids;
- Risk ratings proposed in PROJECT_PLAN.md: keep Genre / Mechanics at High; Timeline stays Medium; keep the Technology (AI rival) concern; Team stays Medium. No rating was re-scored.

## Requested next action
Commit to review: 8051671855e52d698847c2381a66bb98ed297aff on task/T35 (plus this report's own commit)
What changed: documentation only; task states, milestone table, Saad's PPP, risk and plan notes, README lines.
How to check it: `git diff 577a6bf..task/T35`; check every state, date, run id and PR against `gh pr list`, `gh run list` (both repositories), REVIEW_LOG and DECISIONS-2026-11-26/28; check that every markdown link in TRACKER.md resolves (only `T35-tech-lead.md` is new); check the milestone criteria against #140 word for word and the PPP against #141.
What I am unsure about: the owner roles; whether the Beta "fuller live suite" fits #141's "no additional evaluation runs"; the cause of the cancelled official runs; whether to link T33 gate reports; the PR #11 merge time zone.
Touches the knowledge boundary or AI seat: no (Gate 2 does not apply)

## Student decision required
Approve, edit or reject the Proposed items P1 to P6 and the proposed ratings above, in one response (his instruction of 2026-11-28). The PPP is already his (#141).
