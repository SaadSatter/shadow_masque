---
handoff_id: HO-G4-LIVE-PLAN-evaluation-specialist
task_id: G4-LIVE-PLAN
date: 2026-12-12 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: tasks/G4-LIVE-PLAN.md@c60ab15; DECISIONS #8, #146, #192, #297-#300, #311
source_branch: eval/G4-LIVE-PLAN
source_commit: c60ab15
reviewed_commit: n/a
verdict: n/a (plan only; nothing was run)
scope: options for a "fuller live evaluation" for G4, with config, trials, duration, cost and source
next_action: orchestrator folds the recommendation into the consolidated approval packet; Saad decides
student_decision_required: yes (which option; B needs a go and a key; C needs separate approval)
---

# G4-LIVE-PLAN: evaluation plan, no execution

Status: done. No `--live` call, no training, no H7, no game was run. No held-out file was read.

## 1. What "fuller live suite" can mean here

- The shipped rival is a local PPO policy (#3). It has no provider path, tokens or cost. Its "live" evaluation is a local run.
- The only paid path is the legacy single-player LLM runner (`evaluate.py`, `agents/model_player.py`, `agents/providers.py`, default `claude-haiku-4-5`). It plays the midterm Level 1 situations S1 to S3. It never touches the duel, the PPO rival, hidden information or the fallback of the shipped build.
- #146 already fixed the reading: "fuller live suite" = local deterministic + PPO suite; any paid smoke stays under $1 total and needs Saad's go (#8).
- Two recorded facts shape every option. (1) In T09 the controllers were deterministic, so the 3 trials of each cell were identical (RESULTS-T09.md, "Counting rule"); repeating trials adds no information unless a controller samples. (2) TR-3 failed 2 of 9 development criteria and is shipped by Saad's documented exception (#300); no run below can change that or be described as a pass.

## 2. Option A: local repeated suite on the integrated RC

- Config: `tools/eval/run_versus_suite.py --split tuning --configs MvS,SvM --trials 3 --seed-key-file <outside repo>` on the integrated RC (clean tree, TR-3 as default weights, hash checked at load), plus `--replay` on every row. Scenarios D1 (6 starts, 1800 frames), B2 (6, 1200), I3 (6, 1200), F5 (5, 1800): 23 starts (`evaluation/scenarios/tuning.json`). Fresh controllers per trial, secret `seed_key` (#24), aborted rows reported.
- Trials: 23 starts x 2 configs x 3 trials = 138 rows, 205,200 simulated frames. If the TR-3 policy is deterministic at inference, trials collapse to 46 distinct games; state that in the result, as T09 did.
- Same run with TR-2 and baseline selected (they stay selectable, #311) for a three-way comparison: 3 x 138 rows.
- Duration (estimate, not a measurement of this suite): TR-XF recorded 0.18 to 1.1 CPU s per game of up to 3600 frames (`evaluation/xf_plan/slice.json`, 600 games, 8 workers, 10-core Mac16,12) and a full 3,000-game run plus partial replay in 432 s elapsed (`RUN-TR-XF-record.md`). Scaled by frames, 138 rows is about 1 to 3 CPU minutes, plus replay of the same size; allow 10 minutes for three arms with replay. That is under the 10-minute line; the first action of the run is one timed 1-trial slice, and any projection above 10 minutes stops for Saad (brief rule). Inference latency was 0.27 ms mean per decision in T09 (measured, scripted-era PPO); re-measure TR-3.
- Cost: $0. No provider call (rows carry `provider: N/A`).
- What it proves for G4: the integrated RC, with TR-3 default and the real fallback path, still plays the tuning scenarios without aborts, fallbacks, leaks or replay mismatches; a fresh, dated record on the release commit. It does not prove strength: these are the development scenarios TR-3 was selected on (#300 disclosure), so it is a regression and integrity check, not unseen evidence.
- Risks: reads as evidence of strength if misreported (label "development set, selection-informed"); machine load stretches wall time (TR-XF saw load 5 to 21); a dirty tree is refused by the runner.

## 3. Option B: paid LLM smoke within $1

- Config: `uv run python evaluate.py --suite tuning --players model-history --situations S1,S2,S3 --seeds 0 --live` (provider anthropic, `claude-haiku-4-5`). Limits already in code: 40 actions, 40 calls, 20 s call timeout, 5 consecutive invalid. SDK retries are off, so there are no retries: a failed call is one counted call and a `WAIT` fallback labelled `source: fallback`. `check_credentials` stops the run before any episode if the key is missing (the 2026-10-26 failure, 40 failed calls, $0).
- Trials: 3 episodes (S1 to S3, seed 0). Two seeds x 3 situations = 6 is the largest set that fits.
- Recorded tokens per call (traces/live, 2026-10-26 trial 2): 4 calls, 4,485 in / 940 out, i.e. about 1,121 in and 235 out per call (trial 1: 956 out). The history variant adds up to 8 prior steps, so later calls are larger; no recorded trace covers more than 4 calls, so any figure for a 40-call episode is an extrapolation.
- Price: the repo's own record only, `PRICES = {"claude-haiku-4-5": (1.00, 5.00)}` USD per million tokens, `PRICE_DATE 2026-10-26`, source URL in `agents/providers.py`. It must be re-verified before a live day (the file says so); I have not re-verified it. A model missing from the table prints cost `None`, never $0.
- Estimated cost, from those two sources: recorded rate $0.0092 per 4 calls = $0.0023 per call. Flat extrapolation: 40-call episode about $0.092; 3 episodes about $0.28; 6 episodes about $0.55. If call size grows 1.5x with history, 6 episodes about $0.83. All stay under $1 only if no episode is run twice; both recorded successful trials died by spikes after 4 actions (about $0.009 each), so the likely spend is under $0.10. Treat $0.55 as the planning figure and the $1 cap as a hard stop after each episode (add up `cost_usd` from `results.json`).
- Duration: measured 3.0 s mean, 3.8 s max per call. 40 calls is about 2 minutes; 3 episodes at most about 6 minutes, 6 about 12 minutes (estimate; the two recorded successes lasted about 12 s each).
- Failure and unavailable accounting: every episode row already reports `model_calls`, `failed_calls`, `failed_call_kinds`, `fallbacks`, `late_replies`, tokens and cost. Report all rows, including a run that fails on auth, rate limit (429) or overload (529); an unavailable provider is reported as "not evaluated", not as a model result.
- What it proves for G4: only that the legacy provider path, key handling, cost recording and fallback labelling still work on this commit. It says nothing about the shipped PPO rival or the duel.
- Risks: needs Saad's explicit go and a key set in his shell; the price table may be stale; a smoke result is easily mistaken for strength (it is not); the same path was already demonstrated on 2026-10-26, so the marginal evidence is small.

## 4. Option C: H7 held-out, once

- Config: `run_h7` exactly as sealed at `aa2c0dd` (H7 hash 63c61cd6...), one frozen candidate, one run (#192). I did not open it and did not read H7 data.
- What it would prove: the only unseen-start evidence for the shipped policy; it would fill the gap #300 requires to be disclosed ("absence of unseen-start evidence"). It cannot turn the 7-of-9 development result into a pass, and the thresholds are not changed.
- Cost: $0. Duration: not recorded for H7. The one comparable run, H6 (T09, 16 duels, 48 rows of up to 3600 frames), has no recorded wall time; on the rates above it should be minutes, but that is an estimate.
- Risks: irreversible (the ledger records the one run per weights-and-commit pair); the candidate must be frozen first, and the integrated RC is not frozen yet; if TR-3 is later changed, the H7 result no longer describes the shipped build; an unfavourable result must be reported as it is, and it lands the day of G4. H7 execution is not authorised in #297 to #311 and needs its own approval.

## 5. Recommendation

Run Option A on the integrated RC, after QA and before Saad's approval packet, as the "fuller live suite" in the sense of #146. It is free, short, uses the release commit and the real fallback path, and reports honestly as a regression and integrity check. Do not run B unless Saad wants the legacy provider path re-demonstrated; if he does, cap it at S1 to S3 seed 0 (about $0.28 planning figure, under $0.10 likely), after re-verifying the price. Hold C until the RC and TR-3 weights are frozen and Saad approves it separately; do not describe A or B as strength evidence in the G4 materials.

## 6. Findings and requests
- None blocking. Request for the orchestrator: pin the integrated RC commit and TR-3 weights hash before A, and state whether TR-3 inference is deterministic, which sets the real number of distinct games.
- Unchecked by me: the current `PRICES` value against the vendor page (no network use), and whether H7 needs a candidate hash recorded first.

## Tests run
None. No command was executed beyond reading files and git.
