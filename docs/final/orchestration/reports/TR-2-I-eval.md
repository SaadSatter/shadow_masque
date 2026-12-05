---
handoff_id: HO-TR-2-I-eval
task_id: TR-2-I
date: 2026-12-04 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/TR-2-I-qa.md@5db3d28; docs/final/orchestration/tasks/TR-2-I-eval.md@origin/main; reports/TR-2-I-ml-agent.md@d046f33; proposals/TR-2-intervention.md@d046f33 (r2)
source_branch: gate/TR-2-I-eval
source_commit: 5db3d28 (code identical to frozen 88e9978; the two later commits change documents only, checked by diff)
reviewed_commit: d046f33 (code 88e9978), with QA's tests at 5db3d28
verdict: ACCEPT WITH NOTES
scope: Gate 2 on the lurker, WAIT-only seat, criteria tool and proposal r2
next_action: orchestrator puts proposal section 9 and the conditions C1 to C5 below to Saad; no run is authorised by this report
student_decision_required: yes
---

# TR-2-I: evaluation-specialist report (Gate 2)

Status: done. No training, no H7, no held-out file, no paid call, no code or test edit. I read the proposal text, `agents/lurk_baseline.py`, `evaluation/tr2_eval.py`, the committed control rows and QA's report. I re-derived the binomial figures below with a stdlib script. I did not re-run games: QA reproduced 232 with 0 differences, and my brief forbids long runs.

## Work completed
Judged each point of the brief against code and numbers. Verified `git diff 88e9978 d046f33` touches only the proposal and the ML report, so 88e9978 is the code under review.

## Paths
Only this report.

## Acceptance criteria to evidence
| # | Brief item | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Lurker and WAIT-only fidelity, baseline-4 preserved | Met | `LurkBaseline.choose` calls `super().choose` and only maps a `("SEARCH", ...)` result to `"WAIT"`, so baseline-4's bookkeeping, FOLLOW, STRIKE chase and CLIMB are unchanged. `versus_baseline.py` is identical to 8e35b97; golden hashes and the non-vacuous differential test pass (QA: 3448 passed). `WaitOnly` returns only WAIT; it is a probe, not a baseline, and is disclosed in `MACROS.md` |
| 2 | r2 measures discovery, decisive outcomes, combat, not SEARCH frequency | Met with a caveat | No criterion counts SEARCH. D1 and D2 are sight- and distance-based; draws and combat are outcome-based. Caveat in E2 |
| 3 | Thresholds: 1 to 2 failing starts, V7-1 headroom, D1 27 of 36 | Partly | E3. Type I error is small everywhere; power is low for the draw rule (V7-1) and unknown for D1 |
| 4 | Replay gate for `tr2_eval.py` vs matched reruns | Decided | Matched reruns suffice, with condition C3 (E4) |
| 5 | Matched protocol, counts, runtime | Met with a correction | 4,656 games and 887 s remaining are right (QA recomputed); "about 22 min whole" is wrong, it is about 24 min (C1) |
| 6 | Scratch vs TR-1 init | Justified | E6 |
| 7 | Command, freeze, cap, storage | Met | 5.2 names 88e9978, 5,100 s (TR-1's cap), 2 workers, about 125 to 140 MB of 1 GB needed |
| 8 | Hidden information and H7 isolation | Met | Leak findings below |
| 9 | Ready for Saad's approval | Yes, with conditions | Training-run readiness below |

Leak findings: none found. Probed: `_Probe` hands the net only the seat's own observation and legal list; first sight is read from that same observation (`kind == "rival"`); engine snapshots (positions, hearts) feed only the tool's row fields and never return to the policy; the lurker and WAIT-only seat read one seat's observation like baseline-4; no encoder, trainer-reward, observation or runner file changed (`agents/rl/` and `pop/` diff is empty; `tools/rl` gained one tuple entry and 4 lines for a new kind); `tools/rl` imports nothing from `evaluation` (the three boundary tests that forced the tool into `evaluation/` pass); the tool does not import `evaluation.manifest`, requires the weights SHA and refuses run-1 weights. H7 isolation: `refuse_h7_path` guards `--weights` and `--out`, not the `report` read dirs (QA N3, minor; the tool globs only `*.jsonl` there, so no held-out file can be opened). The only held-out-like data used is V7, a development set the proposal says was seen.

Baseline fairness: baseline-4 is unchanged and keeps the same observation and macro affordances. The lurker is a deliberately handicapped opponent (it never searches), disclosed in `MACROS.md`, training and evaluation only, not shipped, never offered as a strength baseline. The WAIT-only seat is labelled a probe. Fair.

Reward and training method: no reward, encoder, vocabulary or hyperparameter change. The only change is one opponent kind and a mix (lurker 20, snapshot 50 to 30). The confound (self-play share falls) is stated in 5.2 and 11. Last weights only; no checkpoint chosen by score.

Checkpoint reproducibility: the tool loads only with the SHA (`a6fac3c8...89eb45` for TR-1; QA verified). One training seed and a wall-time cap, so the update count is not reproducible, as in TR-1; disclosed.

Train / held-out separation: unchanged. Tuning and training starts only; V7 is development; H7 untouched. Thresholds were set from the TR-1 control before any TR-2 row exists (control rows are committed at d046f33), the right order, but they are post-hoc with respect to V7, as the proposal says.

Evaluation validity and confounds: see the next section.

Local inference performance: not re-measured; no inference code changed. The only new timings are the ML report's per-game wall seconds (0.14 to 0.87 s), measured at load 4 to 22, so not a quiet-machine number (QA F2 stays open).

Replay and fallback: no change to the runner or fallback path. Tool rows carry `policy_errors`, `fallbacks` and `result: aborted`, so aborted games are reported, not dropped. Replay decision under E4.

## Evaluation validity and confounds
**E1. Lurker fidelity.** Sound (criterion 1). After first sight the lurker chases, so a game against it measures learner-initiated first contact, not a stationary target. The proposal says so; D1 uses the WAIT-only probe for the stationary question.

**E2. Discovery, not SEARCH frequency?** Mostly. No gate counts macro frequency. D1 is movement-sensitive: any policy that wanders the arena sights a never-moving rival, so passing D1 shows the learner moves, not that it chooses well. The proposal already says D1 alone is not a pass of the discovery claim; D2 (learner-initiated share on sighted games against the approaching baseline-4) is the stronger test. Two weaknesses. (a) D1 is scored on greedy, deterministic games, 2 per start, so "improves" means 0 to 1 or 1 to 2 sights, which is quantised; V7-1 and V7-6 each already have one sight in TR-1, so they count only by reaching 2 of 2, and 6 of the 8 V7 starts are required. (b) D2 is computed on sighted games, which selects on the outcome; the never-sighted count is shown beside it (good). The 38.5% floor was set from 448 of the 1,600 control games; once the full TR-1 control exists the floor may sit a few points off "TR-1 + 10", but the non-overlap rule uses the full control, so the criterion stays well defined (a note, not a defect).

**E3. Threshold soundness** (my binomial arithmetic, n = 40 per start).
- Failing starts, 1 to 2: P(2 or more by chance over 35 starts at 2.5% each) is 22%, P(3 or more) about 6%, matching the proposal. Raising the allowance to 2 is a reasonable false-fail control, set from chance arithmetic before data. It costs sensitivity to a real regression confined to 1 or 2 starts, which the per-start tables still list. Acceptable; Saad's call.
- Draw rule. Type I error is tiny: with no change, V7-1 passes at 3.6% (P(4 or fewer of 40 | 0.225)), p11l at about 3e-5, p04f at about 5e-15. So luck cannot pass it. Power is low. If true rates sit exactly at the half-rate cuts, a start passes with about 0.53 (V7-1 at 0.1125), 0.58 (p11l at 0.30) and 0.32 (p04f at 0.50), so all three pass about 10% of the time. With a clearly strong effect (p04f 0.40, p11l 0.20, V7-1 0.075) all three pass 0.79 x 0.96 x 0.82 = 62% of the time. Reading: a pass is strong evidence of an effect; a fail is weak evidence of none. V7-1 is the marginal start (9 of 40, all in seat B; pass needs 4 or fewer of 40). Put to Saad as is; I do not change success criteria. One option for him, pre-run: label a V7-1-only miss "inconclusive, marginal" in advance.
- D1 27 of 36: reachability unknown. TR-1 sights the WAIT-only seat in 2 of 80 games, so 27 starts needs a large behavioural change; 75% is the ML Agent's judgement, not derived from variance. Greedy is deterministic, so a pass is not noise; a fail may still mean the policy waits by design (proposal risk 1: greedy argmax may not follow a mixture). The proposal pre-states "sampled behaviour changed, greedy argmax did not". Acceptable as pre-registered.
- Paired comparisons use identical seeds, but TR-1 and TR-2 trajectories diverge after the first differing action, so the pairing is nominal. The hearts and length rules are pooled with margins (0.15 hearts, 5 points, 1.25x) above the stated noise. Acceptable.

**E4. Replay gate for `tr2_eval.py`?** Not needed as a separate gate. Every row carries the final-snapshot SHA-256; TR-1's rows are committed; QA reproduced 232 games exactly (result, frames, hash, first sight, class, hearts). The tool trains nothing and writes no weights, so there is no shipped artefact to replay. Matched reruns suffice if C3 is done. The training-run replay condition in 6.5 (`tools.rl.replay`, 10 games including snapshot games) is separate and correct.

**E5. Matched protocol.** Same tool, harness, seeds and conditions for both checkpoints; last weights only; control rows measured with the same code (89a8e6c vs 88e9978 differ only in the tool's location; 232 games re-run at 88e9978 match). 4,656 games, 887 s remaining, about 24 min whole (C1). It exceeds the 10-minute cap (#208) and needs Saad's quoted approval; the quote should be the remaining about 887 s (14.8 min), not 22 minutes.

**E6. Scratch vs TR-1 init.** Scratch is justified: it keeps the run matched to TR-1's command, avoids a new init path in the trainer (new untested training code, not mine to add), and a fine-tune would start from TR-1's collapsed entropy and WAIT habit. The cost is that TR-2 vs TR-1 mixes the lurker, the self-play cut and seed luck. The proposal states this (11). The optional self-play-only control (about 95 min) would separate the first two; Saad decides.

**E7. Confounds to name in any result.** One training seed; the time cap changes the update count; provenance logging is on in TR-2 and off in TR-1 (claimed RNG-neutral, not re-verified by QA or me); V7 was seen; 20 replicates per start at n 40 (Wilson half-width 10 to 15 points near the ends); the lurker still chases after first sight.

## Tests run
```
git diff --stat 88e9978 d046f33                                   -> 2 document files only
git diff --stat 8e35b97 d046f33 -- agents/versus_baseline.py       -> empty
QA's full run at d046f33: 3448 passed, 33 skipped, 7 xfailed in 1014.81s (QA's line, not re-run by me)
```
I ran no tests and no games. The binomial figures come from a throwaway stdlib script outside the repo.

## Findings
- [minor] C1 Proposal 6.6 and the ML report say the whole protocol takes about 22 min; their own figures give about 24 min (558 s + 887 s = 1,445 s). The approval quote must use 887 s. (QA N1.)
- [minor] C2 `report` does not call `refuse_h7_path` on `--control` and `--candidate`. No leak path (globs `*.jsonl`); a one-line guard would complete the refusal. Not applied: I do not edit the tool. (QA N3.)
- [minor] C3 No replay gate. Condition: before reading any TR-2 result, in the same session rerun TR-1 greedy-b4 (80 games, about 15 s) and require 0 rows differing from the committed rows, and run TR-2 greedy-b4 twice and require identical rows. If either differs, stop and report.
- [minor] C4 The draw rule has low power (about 10% to pass all three at exactly the cuts, 62% for a clearly strong effect) and V7-1 is a coin flip near its cut. Say so before the run; no threshold change after data. (QA N2, quantified.)
- [minor] C5 D1 needs 2 of 2 sights for V7-1 and V7-6 to count, and 6 of 8 V7 starts; reachability unknown. Pre-stated reading of a D1 fail: "does not move to find a stationary rival under greedy argmax".
- Unverified: provenance logging neutrality (claimed, ML-SD1-6); quiet-machine timing (QA F2 open); the TR-1 blocks sampled-collateral (1,152 games still to run), sampled-lurk, greedy-spec and greedy-lurk were not re-run by QA or me.

No Gate 2 defect for the Bug Fix Agent: no criterion fails, so no defect handoff is written.

## Known limitations
No games run by me; judgement rests on the committed rows, the code read and QA's reproduction. Design merit of the thresholds is Saad's.

## Unresolved findings
C1 to C5 (all minor). QA F2 (quiet machine) and the missing #210 directive text remain open.

## Requested next action
Orchestrator: put proposal section 9 to Saad with C1 to C5 attached, and the four edited existing tests (QA). If Saad approves the evaluation run, the quoted approval is the remaining about 887 s (about 15 min). Training is a separate approval. Nothing is authorised by this report.

Training-run readiness: ready for Saad's approval, with C1 to C5. Estimated wall time: training 5,100 s (about 85 min, 2 workers; estimate from TR-1); evaluation remaining about 887 s (about 15 min; measured per-game times at load 4 to 22, not a quiet machine); whole matched protocol about 24 min; optional self-play-only control about 95 min.

## Student decision required
For Saad: lever, mix, scratch vs init, thresholds (including whether to pre-label a V7-1-only miss as marginal), the four existing-test edits, the evaluation approval (quote 887 s), the training approval, and the optional control. None is recorded here.
