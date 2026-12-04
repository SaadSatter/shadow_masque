---
handoff_id: HO-TR-2-P-qa
task_id: TR-2-P
date: 2026-12-04 ET
from: qa
to: evaluation-specialist
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR-2-P-qa.md@8cae1f6; docs/final/orchestration/reports/TR-2-P-ml-agent.md@9dfa68c
source_branch: gate/TR-2-P-qa
source_commit: 9dfa68cc2e9ba9a5f6bbf4859a47a152aef590be
reviewed_commit: 9dfa68cc2e9ba9a5f6bbf4859a47a152aef590be
verdict: ACCEPT WITH NOTES
---

# TR-2-P: qa report (Gate 1, read-only proposal)

Status: done

## Work completed
Read the ML Agent's report, the proposal and the two scripts at 9dfa68c. Re-ran both read-only scripts in a scratch copy (harness `sd1_replay.py@ef65746`, only its ROOT line changed to my worktree at 9dfa68c; checkpoint SHA-256 `a6fac3c8...eb45` verified on the file). Traced the cited numbers to their sources at the cited shas, read the code the proposed changes would touch, and checked scope. No tests added (a documentation-only change has nothing in `tests/` to pin); no production file touched.

## Paths
- This report. Scratch copies of the harness are outside the repo.

## Acceptance criteria → evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Every number traces to a file@sha or reproduces | yes, with notes | "Traces" below; N2 (timing projection), N3 (wording) |
| 2 | `lurk_check.py` and `lurk_sampled.py` re-run; W/D/L tables confirmed | yes | Both re-run; every W/D/L, 40-of-40, 17-of-40, 34-of-80 and median figure identical to `lurk_checks.out` |
| 3 | Three #210 interventions evaluated separately | yes | 4.1 first-sight reward, 4.2 roaming opponent (baseline-4 preserved), 4.3 entropy floor; each has target, exact change, farming, weakness, verdict. Not bundled (section 1) |
| 4 | Four #210 investigation questions answered, evidence vs hypothesis labelled | partly verifiable | The pasted directive is not in the repo; #210's row only summarises it. Section 5 answers four questions (must the learner initiate; reinforces reactive combat; farmable; entropy harm) and 4.1 adds "raises initiation, not just movement". Section 2 labels demonstrated / observed / hypothesis. I could not confirm these are the directive's four (N1) |
| 5 | All 14 #210 readiness items present | partly verifiable | The list of 14 is not in the repo (#210 says "readiness contents listed in the directive"). Against the #198 readiness list plus #210 text, present: command, seed, workers, cap, output folder (5.2), mix, freeze commit (5.2, marked "not yet created"), init choice, code needed (5.1), storage and runtime (5.2), validation criteria with units (6), matched comparison and selection rule (6.5), replay condition (6.4), provenance (5.2), floor (6.5). Not found: a rollback strategy. QA and Gate 2 verdicts are pending by design (N1) |
| 6 | Criteria consistent with #210 units and thresholds, labelled post-hoc | yes | Section 6 intro: start is the independent unit, seats and opponent types conditions, seeds replicates, "post-hoc criteria informed by Option 1 ... must be frozen before the run". 6.1: both seats equally weighted, "more than half" rule (100% to below 50%, 50% to below 25%), at least 20 sampled games per seat condition, p11l included, all four starts fixed, at least 3 of 4, fresh seeds (excludes 30000-30015, 40000-40031, 50000, 50001). 6.3: 10 percentage points on combined draw+loss, not on one game, draws and losses reported separately. All match the #210 quotes |
| 7 | No code outside reports/tr2p, no training, no H7 | yes | `git diff --name-only 8e35b97 9dfa68c`: proposals/TR-2-intervention.md, reports/TR-2-P-ml-agent.md, reports/tr2p/{lurk_check.py, lurk_checks.out, lurk_sampled.py}. Nothing under pop/, render/, agents/, server/, web/, tools/rl/, tests/, `.github/`, `ci/`. Neither script reads H7 or held-out files (dev conditions: 64 training combos + 16 V7) or takes an optimiser step |

## Tests run
```
uv run --frozen --extra play --extra train python <scratch>/lurk_check.py
ckpt W/D/L 2 78 0 n 80   starts with a draw: 40 of 40   win frames median 693
b4   W/D/L 16 30 34 n 80   starts with a draw: 17 of 40   win frames median 567
runtime s 44.4   (load average 10.2 at start, 6.5 at end; ML Agent: 64.8 s)

uv run --frozen --extra play --extra train python <scratch>/lurk_sampled.py
sampled T=1 vs lurker W/D/L 47 111 2 n 160
conditions with at least one decisive replicate: 34 of 80   win frames median 1047
runtime s 62.3   (load average about 7; ML Agent: 48.3 s)
```
Both match `reports/tr2p/lurk_checks.out` exactly (deterministic: seeds 10000, 50000, 50001). The full pytest suite was not run: no production or test file differs from 8e35b97.

## Traces (sources read at the cited shas)
Match: 32 of 26,098 no-figure SEARCH argmax (0.12%), mean probabilities WAIT 0.412 / BLEND 0.394 / SEARCH 0.181; 166 of 179 wins, medians 5 vs 22, 6 learner and 7 equal; WAIT-only seat draws 6 of 6; 500 picks, 1 input vector; 976 of 2,604 snapshot games timed out, 744 after sight, window share 7.4% to 74% (SD-1 report, TR-1 consolidated report); entropy 1.40 to 0.33, last-window win rate 0.917, 324 updates, 5,133.9 s (TR-1 report); 60/4/0 and 13/2/1, mean win length 1,035 (SD-1); T4 14 and 13 of 16 draws, V7-5 A 1 of 16, V7-1 B 8 of 16 against greedy 16 (TR-XP results); 0.42 MB per update, about 700 bytes per game, replay tool `--n 10 --only-snapshot` (ML-SD1-6 report); reward 0.1 per heart, 0.05 disguise, gamma 0.995, ent 0.01 with no CLI flag (`tools/rl/env.py`, `tools/rl/train.py`). The CLI flags in the proposed command all exist. The mix sums to 100 and equals TR-1's 25/15/10/50 with 20 points moved off snapshot. The draw list p04f, p11l, V7-1, V7-5 is consistent with 4 training + 2 V7 baseline-4 draws.

## Findings
No blocker or major finding. Notes, all documentation-level, none a reproduced failure:

- **N1 [minor] unverifiable against the directive.** The "four investigation questions" and "14 readiness items" come from Saad's pasted #210 directive, which is not in the repo. I could not count 14 or confirm the four questions. The orchestrator should compare against the directive. One gap against the #198 list: no explicit rollback strategy (5.2 and 6.5 say nothing is written to `agents/rl/weights/**`, which implies one, but it is not stated).
- **N2 [minor] evaluation-cost projection is below the ML Agent's own measurement.** Proposal 6.5 projects sampled arms at "about 0.1 to 0.3 s per game" and a total of "roughly 10 to 15 minutes". The scripts measured 48.3 s / 160 games = 0.30 s (ML Agent) and 62.3 s / 160 = 0.39 s (here, under load). At 0.3 to 0.4 s, 3,360 sampled games take 17 to 22 minutes before the greedy sets. It is labelled a projection and already flagged as over the 10-minute rule, so the conclusion (needs Saad's approval and a timed slice first) stands, but restate the figure before quoting it.
- **N3 [minor] wording overstates the lurker's passivity.** Section 1 says it "never walks toward the learner" and section 5 says "wins from the lurker's approach are impossible". `agents/versus_baseline.py` lines 146 to 189 keep `FOLLOW` of tracked maybes, the `STRIKE` chase of a last-seen rival and `CLIMB` toward an off-floor rival; only the final fallback (line 195) is replaced. After any sighting the lurker can approach. The accurate statement is the next bullet in section 5 ("reacts once it sees the learner"): the learner initiates first contact, not all movement. The Evaluation Specialist should read the design that way.
- **N4 [cosmetic]** The 78 of 80 greedy draws use the scratch class in the script, not the repo class TR-2-I would add (the report says so). The override only intercepts the tuple form `("SEARCH", ...)`; baseline-4 has a single SEARCH return (line 195), so it is complete today.
- Not defects, already labelled by the author: the lurker's effect on the greedy argmax is a hypothesis; the self-play share confound (50% to 30%); one training seed. The 6.2 lurker-stratum gate (win share at least 50%, decisive on 30 of 40 starts) is not a #210 number; it is stated as a proposal and is in-distribution for TR-2.

## Known limitations / Not checked
- The #210 directive text (N1).
- I did not re-derive SD-1 per-start tables or TR-XP S1/S05 tables beyond the figures above, and ran no full suite, training or evaluation.
- Runtime and update-count estimates (270 to 330 updates, 125 to 140 MB) are projections and were not tested.
- Reruns used the TR-1 weights file at `sm-run-03ead03/tools/rl/logs/scroll-run-2/weights.json` (hash verified), outside this checkout.

## Unresolved findings
N1 to N3 for the orchestrator and the Evaluation Specialist. None for the Bug Fix Agent.

## Requested next action
Evaluation Specialist: review the thresholds, the confounds (6.5, 7) and N3. Orchestrator: check the 14 items and four questions against the directive (N1), then take the recommendation to Saad.

## Student decision required
None from this gate. The proposal's decisions (section 9) stay with Saad.
