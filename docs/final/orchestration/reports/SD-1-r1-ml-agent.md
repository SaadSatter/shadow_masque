---
handoff_id: HO-SD-1-r1-ml-agent
task_id: SD-1-r1
date: 2026-12-03 ET
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/SD-1-r1.md@origin/main (86db823 or later); reports/SD-1-eval.md@70e60de (gate/SD-1-eval); reports/SD-1-qa.md@ac00797 (gate/SD-1-qa)
source_branch: ml/SD-1
source_commit: 1105c8440200c4b8f3b7a8b97e650f0a22314f40
reviewed_commit: n/a
verdict: n/a
scope: documentation-only revision of reports/SD-1-ml-agent.md and backlog/ML_BACKLOG.md applying Evaluation Specialist E1 to E7 and QA N1
next_action: orchestrator check of the wording and thresholds, then carry the priority list to Saad
student_decision_required: no (the priority order is a recommendation pending Saad)
---

# SD-1-r1: documentation revision (ml-agent)

Status: done. No code, no games, no training, no H7, no paid call, no held-out file read. The full suite was not run (docs only).

## Work completed

Applied E1 to E7 and QA N1 to the two documents. Every number in the revised text comes from the consumed reports (QA recount, Evaluation Specialist spot checks); nothing was re-measured. The proposed thresholds are mine and are labelled "proposed, to be fixed before a run is briefed"; none is approved.

## Edits

`reports/SD-1-ml-agent.md`
- E1: finding 2 now reads "Greedy almost never selects SEARCH", with the note that this is not "does not move" (BLEND is 29 % of no-figure picks); the 4.1 caveat text says "almost never selects SEARCH (32 of 26,098)".
- E7: the "one pick in five" arithmetic in 4.1 now carries its four caveats (mean not per-state; macro held 4 decisions; about 9 % at T = 0.5; noise where near-deterministic).
- E2: 4.4 states that the WAIT-only control is the learner exactly only on the three WAIT-lock draws, with the three equal state hashes (`b46d4e03b95a9866`, `24c4424ffa87f1ee`, `81c4b772036cd711`, Evaluation Specialist check); for the BLEND-loop draws it is an analogy. `V7-5` seat A baseline-vs-baseline time-up marked unverified, and "all draws are never-sighted" qualified for that start.
- E3: finding 5 and the 4.5 heading renamed to long mutual-sweep duels that end decisively; the note that no combat time-up draw occurred is in both.
- E4: the draw unit is stated as about 4 of 40 starts, with 80 and 14 not sample sizes (finding 1); the disguise counts (76 of 84) are marked as game counts over shared trajectories (finding 7).
- N1: 4.10 now says one loss in 208 scripted-opponent games, with the 2 self-play seat-A "losses" explained.

`backlog/ML_BACKLOG.md`
- Header: a revision paragraph (SD-1-r1) with the start-level unit and "thresholds are proposals".
- E1/E3: ML-SD1-1 and ML-SD1-5 titles, table rows and demonstrated-weakness text reworded; ML-SD1-5 relabelled a pattern, not a weakness, low value.
- E7: ML-SD1-1 intervention (a) carries the caveats.
- E5: every validation line of ML-SD1-1 to 6 now has proposed numeric thresholds and a minimum n (ML-SD1-1: at least 20 sampled games per draw start per arm, draw rate below 50 % of greedy, 4 draw starts down to at most 1; ML-SD1-2: 0 all-WAIT last-600-frame games on the 3 lock starts, at least 2 input vectors per 100 picks; ML-SD1-3: BLEND timeouts down at least 50 % from 1,645, 3 BLEND-loop draws to 0; ML-SD1-4: at least 5 of 6 control games decisive, 0 changed hashes on the 36 other starts; ML-SD1-5: 28 of 73 down to at most half; ML-SD1-6: 10 of 10 logged games replay to the same trace hash).
- E5 (ML-SD1-3 fix): the "no change to the 80 outcome hashes" criterion is removed as unachievable; replaced by a stated set of games whose hashes may move (every game with a BLEND decision) and identical hashes for the rest, after a read-only diagnosis of why the BLEND leg is blocked.
- E2: ML-SD1-4 carries the control's limits and the `V7-5` seat A unverified item.
- E6/N1/E4: ML-SD1-7 to 9 moved under a "Watch list" heading, no longer ranked, with "1 in 208" and the shared-trajectory caveat on the disguise counts.
- Gate 2 priority order added as "Recommended priority (Evaluation Specialist, Gate 2 at 70e60de; pending Saad)": 1 ML-SD1-1 (a) via Option 1; 2 ML-SD1-6; 3 ML-SD1-4 as disclosure first; 4 ML-SD1-2; 5 ML-SD1-3 diagnosis first; 6 ML-SD1-5; 7 to 9 watch list.

## Paths

`docs/final/orchestration/reports/SD-1-ml-agent.md`, `docs/final/orchestration/backlog/ML_BACKLOG.md`, `docs/final/orchestration/reports/SD-1-r1-ml-agent.md` (this report).

## Acceptance criteria → evidence

| # | Criterion (from the brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Wording: "almost never selects SEARCH"; mutual-sweep duels; about 4 independent starts; 1 in 208 | yes | edits above |
| 2 | Numeric thresholds and minimum n for ML-SD1-1 to 6; fix ML-SD1-3 | yes | backlog validation lines |
| 3 | ML-SD1-7 to 9 to a watch list | yes | backlog heading "Watch list" |
| 4 | Gate 2 priority order, "recommended, pending Saad" | yes | backlog "Recommended priority" |
| 5 | Documentation only | yes | `git diff --stat` shows only the two named files plus this report |

## Tests run

None (documentation only). No full suite run; none was asked.

## Findings

None new. Note for the orchestrator: I did not change the data files under `reports/sd1/` or `sd1_summary.json`; a few older phrases (for example "stalemate" in the TR-1A context) remain where the text is about draws and not about the sweep duels. The thresholds are my proposals and need a decision before any run is briefed.

## Known limitations

The branch `ml/SD-1` is checked out in another worktree, so I committed on a local branch `sd1-r1-work` created at 1105c84 and pushed it to `origin/ml/SD-1` as a fast-forward.

## Student decision required

None.
