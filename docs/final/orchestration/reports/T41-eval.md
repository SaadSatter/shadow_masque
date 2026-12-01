---
handoff_id: HO-T41-eval
task_id: T41
date: 2026-12-01 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: reports/T41-tech-lead.md@1b3c44d; reports/T41-fix1-tech-lead.md@7361ec3; reports/T41-qa.md@df12c85; tasks/T41.md@86c27a4 (Gate 2 dispatch note)
source_branch: gate/T41-eval
source_commit: the commit that adds this file (tip of gate/T41-eval)
reviewed_commit: df12c85
verdict: ACCEPT WITH NOTES
---

# T41: Evaluation Specialist report (Gate 2)

Status: done. Read-only review: no production code, no training, no H7/validation generation or seal, no H6 run, no paid call, no port use, `agents/rl/weights` untouched.

## Work completed
Branch `gate/T41-eval` from df12c85. Read the three consumed reports, the encoder and policy diff against 328a753, `evaluation/h7_decision.py`, PROTOCOL.md 3.3, `pop/versus.py observe` and `pop/observation.py build`. Ran the T41 and encoder tests (99 passed). I did not rerun the full suite; I rely on QA's `2700 passed, 33 skipped, 6 xfailed` at ac660c1. I measured encoder plus forward-pass latency on real games.

## Paths
Only this report is added. No tests added: QA's `tests/test_t41_qa.py` already covers the history-only property and I found nothing it misses.

## Acceptance criteria -> evidence
| # | Check | Result |
| --- | --- | --- |
| 1 | Encoder diff matches `T28-retrain.md` section 1 (#179) | yes. SIGHT 4, FIG_RANGE 4 (figure `dx/4`), world-column tracks, `view_left/29` and `view_top/5` replace `rooms_seen`/`in_room`, N_FEATURES 251, 9 macro slots. One disclosed deviation: tracks are also keyed on world row (window top + row), the same idea for the vertical scroll; it reads only `obs["view"]`. Accept |
| 2 | Inputs are the seat's own observation only | yes. Position is read only from `obs["view"]["left"]` and `["top"]`; `obs["room"]` is no longer read. `view` is `duel.view(seat).origin()` (`pop/versus.py` observe), the seat's own window origin, not the other rival's. `WORLD_COLS, WORLD_ROWS` are code constants. The module imports `__future__`, `dataclasses`, `agents` only |
| 3 | No hidden information | none found (below) |
| 4 | Frozen H7 rule (#185) sound and implemented exactly | yes, with notes N1, N4, N5 |
| 5 | Completion floor (#186) | sound; code and docs agree (100 updates, 50,000 decisions, 20-update window, 5,100 s) |
| 6 | Ready for the seal (T42) | yes, subject to N1 |

## Leak findings
None found. Probed: (a) every key the encoder reads (QA's spy whitelist pins `/view/left` and `/view/top` and no hidden key; the `HIDDEN_TOP` check in `tests/test_rl_encoder.py` is unchanged); (b) `view` content: only `{"left","top"}` of the seat's own window, which follows the seat's own position, so it carries the scroll position a human sees (R-V42) and nothing of the other rival; (c) `minutes_left`, `outcome`, seed, ids and trap owner are not read (QA's junk-field and stripped-observation tests, real engine, both seats, window origin verified to change); (d) the figure list is already filtered by the engine's rival-sight rule (#155, #157), so `dx/4` carries nothing the screen does not show; (e) tracks live in the encoder instance, are cleared by `reset()` and use only past observations; (f) held-out reachability: no `heldout` or `H6` string in `agents/rl` or `tools/rl`; the only `evaluation` path in `tools/rl` is the tuning distribution file; `evaluation/heldout/*` and `agents/rl/weights/*` are unchanged since 328a753 (H6.json sha256 d013152a..., ppo-run-1.json 80e4a110... equal to `SHIPPED_SHA256`). Not probed: any trained checkpoint on the new encoder (none exists).

## Baseline fairness
Unchanged by T41: no baseline code is in the diff. The H7 reference is baseline-4 (path margin 1) with the same observation and macros as the policy. Not examined further here.

## Reward and training method
Unchanged: the `tools/rl/train.py` change is the T28-prep start-set and final-check work only (QA verified). The last weights are exported and no checkpoint is chosen by evaluation score. The #186 checker (`tools/rl/completion.py`) is read-only and never scores against H6 or H7. The floor measures progress (updates, decisions, first-20 versus last-20 win rate against the baseline on the training distribution), not strength; a run can meet it and still be weak, and H7 decides strength.

## Checkpoint reproducibility
The old `ppo-run-1.json` loads only with its SHA, now with a `UserWarning` and `net.encoder_valid = False` (warn, not refuse; the shape is the same 251, so shape cannot reject it). Accepted: a refusal would break about 20 existing tests and the history rows. `encoder_valid` is only a flag (N3). No new checkpoint exists to check.

## Train / held-out separation
Holds on this commit (probe f). The H6 file is unchanged and still runs once per frozen policy. H7 is not generated; its start rule is `tools/eval/h7_rule.py`, which I did not run.

## Evaluation validity and confounds
- Rule (#185), read against the code: FAIL = any policy error, any aborted game, or Wilson upper bound of the score share < 0.5 (n = 16, score <= 4.0). ACCEPT = not FAIL, policy wins-minus-losses >= baseline-4's on the same 16 games, Wilson lower bound >= 0.25 (score >= 7.5), and wins >= 4. INCONCLUSIVE otherwise. FAIL needs score <= 4.0 and ACCEPT needs >= 7.5, so they cannot overlap. Rows are validated (8 starts x both seats, no duplicates, reference over the same games, else `ProtocolError`), never repaired. Satisfiable: 4W/8D/4L (score 8.0) is ACCEPT if the reference's wins-minus-losses is 0 or less; 0W/16D/0L is INCONCLUSIVE (draw cap). I did not recompute QA's 153-result table; I read the code and constants.
- Reference symmetry (my inference, not measured; no baseline result on H7 may exist before the seal): one controller plays both seats, so the two games of a start should be the same simulation seen from opposite seats, giving a reference wins-minus-losses of about 0. Then the "at least the reference" check reduces to "wins >= losses". That makes the bar easier, not harder, and does not invalidate it.
- Effective n is 8 to 16; the Wilson interval is over 16 and so optimistic. Wording to use: "not collapsing relative to baseline-4 on 8 unseen start configurations of the known map". Never "beats", "stronger than" or "generalises to other maps".
- N3 map memorisation: with `view_left` and `view_top` as inputs the policy can learn the one fixed 30 x 6 map by position. H7 therefore measures unseen start pairs and guard layouts on a known map, as RL_POLICY.md and PROTOCOL.md 3.3 say. Do not claim the policy "reads the screen" or "navigates" in general.
- Confounds for the final report: few start kinds in training (tuning starts plus the ledge set), nearest-figure targeting, no seat-B ledge mirrors (#181, documented as a screening limitation), deterministic controllers, one policy and one training seed.
- Strata: ground and ledge only at 4 or more starts; the ground pool has 3 cells, so ground can never be claimed and the code prints "insufficient sample, no claim". Correct.
- Nothing has been tuned against H7 or validation: they do not exist yet.

## Local inference performance
Measured, Apple silicon Mac (macOS 26.5, arm64), CPython stdlib, shipped (old) weights through the new encoder, 95 decisions over three real arena games (short sample; the games ended early): median 0.26 ms, p99 0.41 ms, max 0.41 ms for encode plus forward pass. Budget is one decision per 6 frames (about 100 ms at 60 fps), a ratio of about 250. Largest absolute feature seen: 1.0, so inputs stay in range. Browser build not measured (no web change here). The final weights have the same network shape, so the figure should carry over (estimated).

## Replay and fallback
Not changed by T41 and not re-run here; QA's full suite includes the existing replay and fallback tests, passing. Under the new rule any policy error or aborted game makes H7 FAIL, so a fallback-heavy run cannot be ACCEPT.

## Tests run
`uv run --frozen --all-extras pytest -q -p no:cacheprovider tests/test_t41_*.py tests/test_rl_encoder.py tests/test_t28prep_encoder_view.py` gave `99 passed`. The latency script ran from the scratchpad and is not committed. The full suite was not rerun by me.

## Findings
No blocker or major finding.
- N1 [note, fix before the seal]. QA asked whether the 4-win minimum must be in the parsed `H7_*` constants block. Yes: add `H7_ACCEPT_MIN_WINS = 4` to the block and have the constants test compare it to `ACCEPT_MIN_WINS`. The numbers freeze at the seal, and the parsed block is the only thing that stops a silent prose or code drift on that number; today a prose edit changing "4" passes every doc test. Code and prose agree now, so this is not a Gate 2 blocker. It is a doc and test edit for the Tech Lead.
- N2 [note]. `test_t28prep_encoder_view.py` has a stale docstring (known).
- N3 [note, for T42/T43]. `net.encoder_valid` is set but nothing yet refuses an `encoder_valid = False` net on the H7 path. Safe today (no CLI evaluates the old weights on H7), but the run CLI should assert it.
- N4 [note, for T42/T43]. `evaluation/h7_decision.decide` is called only from tests. No CLI yet runs the policy and the baseline-4 reference in one call and feeds it, as the brief requires after the seal. The seal (start set and numbers) is not affected, but that CLI must call `decide` unchanged and not re-implement it.
- N5 [note]. The outcome is sensitive to one game: 4W/8D/4L (score 8.0, w-l 0) is ACCEPT against a reference of 0, while 4W/7D/5L (score 7.5, w-l -1) is INCONCLUSIVE. Report raw W/D/L beside the outcome, as `decide` already does.

## Known limitations
Nothing is trained, so no policy strength, WAIT share, replay or fallback behaviour of a new-encoder policy was observed. Full suite not rerun by me. Reference symmetry is inferred, not measured. Browser latency not measured. I did not re-derive QA's 153-case table.

## Unresolved findings
None that block. N1 should be done before T42 seals.

## Training-run readiness
Ready for Saad's approval once N1 and the seal (T42) are done; the training run needs his approval (not given here). On this commit the encoder, the completion checker, the final command and the budget are in place and agree with #183 and #186. Estimated wall time is the 5,100 s cap (about 85 minutes), as in `T28-prep-final.md`; an estimate, not a measurement.

## Requested next action
Orchestrator: Gate 3. Tech Lead before T42: N1; plan N3 and N4 for the H7 CLI.
Touches the knowledge boundary or AI seat: yes (encoder), reviewed above.

## Student decision required
none
