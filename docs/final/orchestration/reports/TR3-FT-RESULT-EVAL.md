---
handoff_id: HO-TR3-FT-RESULT-EVAL-evaluation-specialist
task_id: TR3-FT-RESULT-EVAL
date: 2026-12-10 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR3-FT-RESULT-EVAL.md@fb4c7aa (main); docs/final/orchestration/reports/TR3-EVAL.md@f511ea5 (gate/TR3-EVAL); docs/final/orchestration/reports/TR3-FT-eval.md@41f1374 (gate/TR3-FT-eval, conditions C-2, C-3); run output tools/rl/logs/tr3-ft-run-1/ from ../sm-tr3ft-run @ 4db0153 (read-only); decisions #297, #298, #299
source_branch: gate/TR3-FT-RESULT-EVAL
source_commit: 4db0153 (code base; run commit; evaluation files and this report added on top, no code changed)
reviewed_commit: 4db0153 (code c10be4a); weights sha256 4ce94660f60c86cd59cefd2138a3e81377de2bb3a026265ef3a0714b342176af
verdict: REJECT (TR-3-FT fails frozen criteria C1 and C5, exactly the two TR-3 failed; C2, C3, C4, C6, C7, C8, C9 pass; the evaluation is valid and found no defect)
---

# TR3-FT-RESULT-EVAL: evaluation-specialist report (Gate 2)

Status: done. No training, no H7, no `evaluation/heldout/**`, no V7 starts, no `--live`, no stash, no code, threshold, seed or manifest change. No retry: each cell was played once (the wall-budget loop only resumes a cell that stopped on the time cap; no row was replayed or replaced). The run folder was only read; the copy used here has the same weights sha256 (verified below). No promotion is made or implied.

Base note: the brief says "from main", but `main` carries only orchestration records and no `agents/rl`, `tools/rl` or `evaluation/tr3_*` code. The branch is therefore based on `4db0153` (the run commit, a descendant of the TR3-FINAL code), with the TR3-EVAL rows and report (`f511ea5`) and the brief (`fb4c7aa`) checked out into it. `git diff 7996dc5 4db0153 -- agents tools/rl pop evaluation` is empty, so the code that scored TR-3 scores TR-3-FT.

## Work completed

- Verified identities before any game: weights `4ce94660...176af` recomputed equal to `summary.json`, `weights_sha256` in `training_record.json`, and the brief; differs from TR-3 `7723bcee...`. Manifest `PROTOCOL_MANIFEST.json` sha256 `c4a0034ea0b767cf91fc80b95a6ad6f35ed301d42d8b10ee9f9dc3508eb73a76`; RC4 control `tr2_control_rc4.jsonl` sha256 `846b67a4945d6def8ea5b1ccbccfb2b57a41c9a2e60efb02e79e0ece8c61f3cb`; run commit in `summary.json` is 4db0153. Every one of the 8,448 evaluation rows carries weights sha `4ce94660`, label `tr3-ft`, engine 888172a.
- Played the locked protocol on TR-3-FT exactly as TR3-EVAL played TR-3: 64 development conditions, greedy seed 10000, sampled seeds 60000..60009 at T = 1.0, 11 gated cells = 7,744 games, plus the ungated kicker cell = 704 games (8,448 games; 0 aborted, 0 policy errors, 0 fallbacks). Per cell: `python -m evaluation.tr3_criteria run --weights tools/rl/logs/tr3-ft-run-1/weights.json --sha 4ce94660... --label tr3-ft --vocab tr3 --opps <key> --out <part>`, 12 parallel processes, merged afterwards. Verdicts from the unmodified `python -m evaluation.tr3_thresholds judge tr2_control_rc4.jsonl tr3_ft.jsonl`.
- C7 with `mix_check(log, mix=dict(FT_MIX))` (C-2), the extra warm-start checks, C8 (replay, probe, source scan and tests), the side-by-side of TR-2 / TR-3 / TR-3-FT from the committed rows, and a read-only macro-share replay (finding F1 of the Gate 2 report).

## Paths

Under `evaluation/results/TR3-FT-EVAL/` on `gate/TR3-FT-RESULT-EVAL`:

| File | Content |
| --- | --- |
| `tr3_ft.jsonl` | 7,744 rows, sha256 `f5d05b34cac3a6a2742ded3789e02d531d5b0bd1a626486febbaf7d3614d9439` |
| `tr3_ft_kick.jsonl` | 704 rows, sha256 `a50255ccaa4d5d8d079c8b567763a6248e98f49c4858284a2bb337b777b2a4d3` |
| `judge.json`, `criteria_values.py/.json`, `report_tr3_ft.txt` | mechanical verdicts, observed values, per-cell tables |
| `side_by_side.py/.json` | TR-2 / TR-3 / TR-3-FT per cell, both arms |
| `macro_share.py`, `macro_share_tr2/tr3/tr3_ft.json` | macro shares by replay, state-hash matched |
| `training_record.py/.json`, `ft_checks.py/.json` | C7 with `FT_MIX`, warm-start checks, time-up fractions |
| `replay_check.py`, `c8_replay.out`, `c8_probe*.out`, `training_replay_late.out` | C8 evidence |
| `run_copy/` | `weights.json` (sha above), `summary.json`, `provenance.json`, `config.json`, `ft_events.jsonl` (the full logs stay in the untracked run folder) |

## 1. Training record (from the log; C7)

| Item | Value |
| --- | --- |
| Updates / episodes / steps / wall | 423 / 6,768 (16 per update in every update) / 787,301 / 1,206.5 s, `time_cap`, seed 1, 2 workers; 21.1 updates/min, 5.6 episodes/s, 655 steps/s |
| policy_errors / fallbacks | 0 / 0 (train and eval); no `weights.failed.json`; `checkpoint_chosen_by_score` false; `snapshots_rejected` 0 (consecutive 0) |
| Snapshots | 84 registered (every 5 updates, from 5), 83 unique, 0 missing files, 0 hash mismatches, pool reached 6. The one duplicate is expected: the registered snapshots at updates 5 and 10 are TR-3-final itself (actor frozen during the 10 critic-only calls; confirmed in `ft_checks.json`, first two snapshot shas equal `7723bcee...`). |
| Redistribution | `opponent_redistributed` 80 in updates 1-5 only, 0 after; `opponent_invalid_fallback` 0; `opponent_substituted` empty in every update |
| Warm-up and penalty (C-2 extras) | exported sha differs from TR-3's; `ft_events.jsonl` has 423 rows, 10 `critic_only: true` then `false`; `penalty_total` = 0.25 x `time_up_penalised` in every row; `time_up_penalised` equals the genuine `draw:time_up` count in `games.jsonl` in every update (3,117 of 6,768 episodes, total penalised 3,117) |

Realised mix against `FT_MIX` (approved in #298; a substitution of the approved numbers into `mix_check`, not a relaxation of the 4 SD rule):

| Phase | lurk-spk1 | b4-spk1 | disguise-spk1 | weapon-spk4 | kick-v1 | snapshot |
| --- | --- | --- | --- | --- | --- | --- |
| updates 1-5 (80 episodes), expected 30.8 / 14.4 / 10.3 / 14.4 / 10.3 / 0 | 31 | 15 | 12 | 15 | 7 | 0 |
| updates 6-423 (6,688 episodes), expected 30 / 14 / 10 / 14 / 10 / 22 percent | 2,034 (30.4%) | 980 (14.7%) | 654 (9.8%) | 932 (13.9%) | 659 (9.9%) | 1,429 (21.4%) |

**C7 passes**: `mix_check` ok, no problems, no stray kind (largest deviation 1.5 SD, b4-spk1 in the large phase); every other clause above holds. Completion verdict: `time_cap`; the floor (100 updates, 50,000 steps) is met. The `summary.json` final check (122 of 128 against baseline-4 on tuning starts, pure Python) is a trainer sanity check, not an evaluation result.

Training-time behaviour (stochastic training games, from `games.jsonl`; context, not scored):

| Opponent | games | time-ups | win rate by third of the run (updates 1-172 / 173-344 / 345-423) |
| --- | --- | --- | --- |
| lurk-spk1 | 2,065 | 1,794 (86.9%) | 0.052 / 0.072 / 0.079 |
| snapshot (self-play) | 1,429 | 1,073 (75.1%) | 0.113 / 0.126 / 0.138 |
| b4-spk1 | 995 | 146 (14.7%) | 0.73 / 0.75 / 0.71 |
| disguise-spk1 | 666 | 66 | 0.80 / 0.82 / 0.87 |
| weapon-spk4 | 947 | 35 | 0.87 / 0.88 / 0.86 |
| kick-v1 | 666 | 3 | 0.97 / 0.91 / 0.97 |

The time-up fraction over all training games was 0.454 in the first 100 updates and 0.475 in the last 100 (lurk-spk1 alone 0.878 and 0.855). The 0.25 time-up penalty, with the lurker at 30 percent of the games, did not reduce time-ups in training. This is the same picture the evaluation shows below.

## 2. Evaluation on the frozen protocol (C1 to C9, individually)

TR-3-FT against the RC4 TR-2 control (same protocol sha, same rows as TR3-EVAL). Greedy arm gated; sampled arm reported, not gated.

| # | Criterion | Threshold | TR-3-FT | TR-3 | TR-2 control | Result |
| --- | --- | --- | --- | --- | --- | --- |
| C1 | in-sample strength, greedy, wins of 256 | >= 148 | **146** (0.570, Wilson 0.509 to 0.629) | 146 | 116 | **FAIL** (2 short, the same count as TR-3) |
| C2 | out-of-mix non-regression, greedy, wins of 448 | >= 205 | 314 (0.701, 0.657 to 0.741) | 311 | 227 | PASS |
| C3 | spike deaths, greedy, of 704 | <= 64 | 0 | 0 | 128 | PASS |
| C4 | weapon class, wins of 64 vs spk4 / spk2 | >= 20 / >= 18 | 48 / 42 | 54 / 42 | 27 / 25 | PASS |
| C5 | time-up draws, greedy, of 704 (aborted must be 0) | <= 71 | **180** (aborted 0) | 186 | 36 | **FAIL** (cap 71) |
| C6 | losses on tuning starts, of 352 | <= 148 | 40 | 38 | 148 | PASS |
| C7 | training integrity (with `FT_MIX`, C-2) | section 1 | all conditions met | pass | n/a | PASS |
| C8 | determinism, hidden information | 0 mismatches | section 3 | pass | not re-run | PASS |
| C9 | guard-sweep loop games (learner-attributed), greedy 704 / sampled 7,040 | <= 12 / <= 124 | 4 / 36 | 4 / 26 | 12 / 124 | PASS (both) |

Failures, stated plainly.

- **C1 fails by 2 wins, 146 against 148** (Wilson lower 0.509 does not exceed the control's upper 0.514). Per opponent, greedy W/L/D of 64: b4-spk1 43/5/16, disguise-spk1 51/5/8, weapon-spk4 48/10/6, lurk-spk1 4/0/60. The shortfall is the lurk cell again: 60 of 64 games are time-ups. Against TR-3 (40, 49, 54, 3) the total is identical by coincidence; the rows are different (different weights sha, different per-cell counts, and all 11 gated cells differ).
- **C5 fails: 180 time-up draws against a cap of 71** (TR-3 had 186; the control 36). The two lurk cells contribute 114 (54 baseline-lurk, 60 lurk-spk1), the same 114 as TR-3. The other nine cells add 66 (TR-3 72), which alone is below the cap, so the failure is entirely the lurk cells plus a spk1-family tail (b4-spk1 16, weapon-spk2 12, spk3 12, spk1 12, disguise-spk1 8, weapon-spk4 6). Every one is a draw at the 3,600-frame limit, not an abort and not a fallback.
- The thresholds, including the C5 slack derived from the control's own 36 plus 35 (TR3-FINAL-ml section 9), are applied as frozen. No threshold change is proposed.

Further observed values (reported, not gated).

- All 704 greedy games: 460 wins, 64 losses, 180 draws (TR-3 457/61/186; TR-2 343/323/38). Sampled arm, 7,040 games: 4,938 wins, 621 losses, 1,481 time-ups, 98 spike deaths (TR-3 4,817 / 699 / 1,524 / 178; TR-2 3,765 / 3,030 / 235 / 1,530). Sampled in-sample wins 1,592 of 2,560 (TR-3 1,541), out-of-mix 3,346 of 4,480 (TR-3 3,276).
- Per-cell greedy win rates (W/L/D of 64) for the cells not above: weapon-spk3 42/10/12, spk2 42/10/12, spk1 40/12/12, baseline-4 61/3/0, baseline-disguise 59/5/0, baseline-weapon 60/4/0, baseline-lurk 10/0/54. Tables in `report_tr3_ft.txt`.
- Greedy losses rise slightly in the weapon cells (spk4 10 against 6, spk3 10 against 6) and fall in b4-spk1 (5 against 8); these are single-game-per-condition counts and the differences are within noise.
- C9 detail: greedy loop games 4 (both lurk cells), sampled 36 (all in the two lurk cells; TR-3 26). Any-cause counts: 12 greedy, 120 sampled, as for TR-3 (the weapon spk2 and spk3 guard-knockdown loops are attributed to the opponent, not gated).
- TR-3-FT's own KICK macro: 3 attempts in the kicker cell, 0 knockdowns (TR-3 never used it there).

## 3. C8: determinism, hidden information, source scan

| Check | Result |
| --- | --- |
| Same-seed replay of the TR-3-FT net | `replay_check.py`: 120 games (12 cells x 5 greedy + 5 sampled), state hash, result and reason equal to the stored rows: **0 mismatches** |
| Macro-share replay | 192 greedy games per policy (lurk-spk1, baseline-lurk and kicker cells x 64) replayed with a counting subclass; every one equals its stored row on state hash, result and reason (0 mismatches for TR-2, TR-3, TR-3-FT), which shows the counter changes nothing |
| Training-game replay | `python -m tools.rl.replay tools/rl/logs/tr3-ft-run-1`: 10 of 10 at update 1, 10 of 10 at update 150 (includes snapshot opponents), 10 of 10 at update 400, 10 of 10 with `--only-snapshot` (first at update 8). Total 40 of 40 to the logged `trace_sha256` and final snapshot hash |
| Legal vocabulary and key paths | `pt7_p1_probe` (wpns3 and wpns2, 80 conditions each): vocabulary digest `ac6fcbba70946296`, key-path digest `2519888cc77e08c8` (73 paths), final-state digests `37e5a446a75d9c5e` and `f067a0970312c66b`, 0 non-deterministic pairs, 0 aborted: byte-identical to the TR3-EVAL probe output (the PT-7 76-path explanation in TR3-EVAL section 3 applies unchanged) |
| Code unchanged | `git diff 7996dc5 4db0153 -- agents tools/rl pop evaluation` empty; the encoder, observation, interface, seats, runner and macros are those C8 checked for TR-3; the penalty and warm-up wrappers live only in `tools/rl_ft/` and exist only at training time |
| Tests | `pytest -q` on the ten leak, encoder, policy, vocabulary, manifest, threshold, criteria and FT files: **144 passed, 1 failed**. The failure is `tests/test_TR3_FT.py::test_the_report_command_parses_to_the_default_configuration`, which asserts `not Path("tools/rl/logs/tr3-ft-run-1").exists()` (the pre-run state of the approved command). It fails here only because I copied the finished run folder into this worktree to evaluate it. It is an artefact of the test's pre-run assumption, not of the code; I did not edit the test and did not re-run it with the folder moved away. |

## 4. Side by side: TR-2 / TR-3 / TR-3-FT

Greedy arm, per cell, W/L/D of 64 (time-ups equal the draws in every cell except where noted). Sources: TR-2 `tr2_control_rc4.jsonl` and `TR3-WIRE-eval/tr2_control_rc4_kick.jsonl` (pinned), TR-3 `TR3-EVAL/tr3_final*.jsonl`, TR-3-FT this branch.

| Cell | TR-2 | TR-3 | TR-3-FT |
| --- | --- | --- | --- |
| b4-spk1 (in) | 35/27/2 | 40/8/16 | 43/5/16 |
| disguise-spk1 (in) | 34/26/4 | 49/7/8 | 51/5/8 |
| weapon-spk4 (in) | 27/37/0 | 54/6/4 | 48/10/6 |
| lurk-spk1 (in) | 20/34/10 | 3/1/60 | 4/0/60 |
| weapon-spk3 (out) | 27/35/2 | 46/6/12 | 42/10/12 |
| weapon-spk2 (out) | 25/35/4 | 42/6/16 | 42/10/12 |
| weapon-spk1 (out) | 29/35/0 | 38/12/14 | 40/12/12 |
| baseline-4 (out) | 46/16/2 | 59/5/0 | 61/3/0 |
| baseline-disguise (out) | 44/16/4 | 59/3/2 | 59/5/0 |
| baseline-weapon (out) | 38/26/0 | 58/6/0 | 60/4/0 |
| baseline-lurk (out) | 18/36/10 | 9/1/54 | 10/0/54 |
| kick-v1 (train-only, not gated) | 36/28/0 | 62/2/0 | 60/4/0 |

Aggregates, greedy (704 gated games) and sampled (7,040):

| Measure | TR-2 | TR-3 | TR-3-FT |
| --- | --- | --- | --- |
| Greedy W / L / D | 343 / 323 / 38 | 457 / 61 / 186 | 460 / 64 / 180 |
| Greedy time-ups: total / the two lurk cells | 36 / 20 | 186 / 114 | 180 / 114 |
| Greedy spike deaths | 128 | 0 | 0 |
| Greedy guard loops (learner-attributed / any cause) | 12 / 16 | 4 / 12 | 4 / 12 |
| Greedy lurk cells W / L / D (128 games) | 38 / 70 / 20 | 12 / 2 / 114 | 14 / 0 / 114 |
| Sampled W / L / time-ups | 3,765 / 3,030 / 235 | 4,817 / 699 / 1,524 | 4,938 / 621 / 1,481 |
| Sampled time-ups, the two lurk cells (of 1,280) | 132 | 1,014 | 1,002 |
| Sampled spike deaths | 1,530 | 178 | 98 |
| Sampled guard loops (learner-attributed / any cause) | 124 / 150 | 26 / 112 | 36 / 120 |

Lurker sighting rate (share of games in which the policy's own observation ever held the rival; read from the `sighted` field of every row) and what the time-ups look like:

| Measure | TR-2 | TR-3 | TR-3-FT |
| --- | --- | --- | --- |
| Sighted, greedy, all gated cells | 0.653 | 0.247 | 0.281 |
| Sighted, greedy, the two lurk cells (128 games) | 0.703 | 0.094 | 0.125 |
| Sighted, sampled, the two lurk cells (1,280) | 0.645 | 0.188 | 0.241 |
| Greedy lurk-cell time-ups that were sighted / total | 4 / 20 | 4 / 114 | 8 / 114 |
| Sampled lurk-cell time-ups sighted / total | 60 / 132 | 66 / 1,014 | 102 / 1,002 |

Search and wait share (policy macro picks, greedy replay of the 64 games per cell, match-checked; shares of decisions at which the policy chose):

| Cell | Policy | SEARCH | WAIT | BLEND | STRIKE | CLIMB |
| --- | --- | --- | --- | --- | --- | --- |
| lurk-spk1 | TR-2 | 14.4% | 0.1% | 11.2% | 47.9% | 13.7% |
| lurk-spk1 | TR-3 | 0.5% | 0.9% | 80.9% | 3.4% | 14.1% |
| lurk-spk1 | TR-3-FT | 0.3% | **41.2%** | 43.4% | 10.4% | 4.6% |
| baseline-lurk | TR-2 | 14.3% | 0.1% | 11.1% | 47.9% | 13.8% |
| baseline-lurk | TR-3 | 0.6% | 1.0% | 79.5% | 3.8% | 15.0% |
| baseline-lurk | TR-3-FT | 0.3% | **43.6%** | 40.2% | 11.2% | 4.5% |
| kick-v1 | TR-2 | 29.1% | 0.3% | 13.2% | 33.8% | 9.0% |
| kick-v1 | TR-3 | 5.8% | 3.7% | 63.9% | 4.6% | 19.3% |
| kick-v1 | TR-3-FT | 4.8% | 25.0% | 50.5% | 3.5% | 12.9% |

The decision counts per game also differ: against lurk-spk1 TR-2 made 3,044 picks in 64 games, TR-3 11,214 and TR-3-FT 16,010 (the number of picks falls as macros run longer, so more picks means more short macros, here mainly WAIT and BLEND).

What the table says about the fine-tune, within what was measured: the penalty and the 30 percent lurker share did not make the policy look for the lurker. SEARCH stays at about 0.3 percent (TR-2 14 percent), the sighting rate against the lurkers only moves from 0.094 to 0.125, and the policy trades a BLEND-dominated passivity (TR-3) for a WAIT-dominated one (41 to 44 percent of decisions against the lurkers, 25 percent against the kicker). This is a description of behaviour on development conditions; I do not attribute a cause to the penalty.

Kicker cell (twelfth cell, ungated, in-sample):

| Measure | TR-2 | TR-3 | TR-3-FT |
| --- | --- | --- | --- |
| Wins / 704 | 425 (0.604) | 672 (0.955) | 660 (0.9375, Wilson 0.917 to 0.953) |
| Greedy arm W/L/D | 36/28/0 | 62/2/0 | 60/4/0 |
| Policy knocked down by kicks (kicks / games) | 157 / 124 | 68 / 62 | 99 / 76 |
| Kicker attempts | 656 | 819 | 848 |

TR-3-FT is slightly weaker than TR-3 against the kicker (30 against 44 losses of 704) and is knocked down more often, although the kicker was 10 percent of its training games. The sampling noise of 704 games is of the order of 20 games, so the difference is small and I do not call it a regression.

## 5. What is and is not claimed (strata)

All 64 evaluation starts are training starts (the 8 tuning pairs and the other 8 training pairs; 16 pairs). **No claim about unseen starts.** V7 and H7 starts were not played.

| Stratum | Cells | What the evidence supports |
| --- | --- | --- |
| In the TR-3-FT training mix, on training starts (training-start performance) | b4-spk1, disguise-spk1, weapon-spk4, lurk-spk1 (C1); kick-v1 (twelfth cell, train-only) | In-sample strength. Wins 146 of 256 (0.570), losses 15 of 256, but 60 of 64 lurk-spk1 games time out. TR-3-FT beats the in-mix opponents it is not passive against and does not beat the lurker. |
| Opponents not in training, on training starts (unseen-opponent generalisation, C2 "out") | weapon-spk3, -spk2, -spk1, baseline-4, -disguise, -weapon, -lurk | 314 of 448 wins (0.701) against the control's 227 and a floor of 205: the policy does not regress on bots that were not in its mix, and it gains wins. The opponents are unseen, the starts are not, so this is not an unseen-start claim. baseline-lurk is the weakest of these cells (10/0/54) and shows the same time-out pattern. The historical bots were in the TR-2 training mix, not in TR-3's or TR-3-FT's. |
| Unseen starts | none | No claim. |

Conditions common to every claim: one training seed (seed 1 for the fine-tune, from a seed-0 TR-3 start), the last checkpoint (not chosen by score), greedy arm gated and sampled arm reported, C5 slack equal to the control's own count, C9 sampled noise about 20 games.

## 6. Disclosure text (draft for Saad; he edits and decides)

"TR-3 failed two of nine pre-registered criteria on the development conditions: 146 wins of 256 in-sample games against a threshold of 148, and 186 time-up draws of 704 against a cap of 71, mostly against the scripted lurker. After seeing those results, a follow-up was designed from them: a 20-minute warm-start fine-tune of the TR-3 weights, with the lurker raised from 14 to 30 percent of training games and a reward penalty of 0.25 for a time-up draw. Because the design was informed by TR-3's failed evaluation on the same development conditions that now judge it, a pass would not have been independent confirmation. It did not pass. TR-3-FT scored 146 of 256 and 180 time-ups of 704, failing the same two criteria by about the same margins, and its time-ups were again concentrated in the two lurker cells (114 of 180), which it rarely sighted (sighting rate 0.125 in those cells). Separately, two things should not be mixed. Performance on opponents and starts it was trained on (the C1 cells, the kicker) is in-sample. Performance on opponents it never trained against (the seven C2 out-of-mix bots, 314 of 448 won) is generalisation to unseen opponents, on the same training starts; nothing is claimed about unseen starts, and the single authorised held-out run (H7) has not been used. The fine-tune is one training seed. TR-2 remains the fallback rival under decision #298."

## Acceptance criteria to evidence

| # | Criterion (TR3-FT-RESULT-EVAL brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 0 | Weights, manifest and control shas verified before evaluating | Yes | Work completed |
| 1 | Locked protocol C1 to C9 on TR-3-FT, FT_MIX for C7, no protocol, threshold or code change | Yes (delivered; C1 and C5 fail) | sections 1 to 3 |
| 2 | Side by side TR-2 / TR-3 / TR-3-FT: 12 cells W/L/D, kicker not gated, time-ups total and lurk, spike deaths, guard loops, lurker sighting, search share | Yes | section 4 |
| 3 | Rejections and errors are the result, no retries (C-3) | Yes (none occurred: 0 rejected, 0 policy errors, 0 aborted) | sections 1 and 2 |
| 4 | Disclosure separates training-start performance from unseen-opponent generalisation; no unseen-start claim | Yes | sections 5 and 6 |
| 5 | No `evaluation/heldout/**`, H7, `--live`, training | Yes | header |
| 6 | Per-criterion verdict and recommendation among TR-2 / TR-3 / TR-3-FT | Yes | verdict, Recommendation |

## Tests run

```
uv run --frozen --all-extras pytest -q -p no:cacheprovider tests/test_TR3_FT.py tests/test_TR3_D6_wiring.py tests/test_leakage.py tests/test_t28_leaks.py tests/test_rl_encoder.py tests/test_rl_policy.py tests/test_TR3_ACT_vocab.py tests/test_TR3_FINAL.py tests/test_tr3_thresholds.py tests/test_tr3_criteria.py
1 failed, 144 passed in 5.58s   (the failure is the pre-run-state assertion described in section 3)
python -m evaluation.tr3_thresholds judge tr2_control_rc4.jsonl tr3_ft.jsonl : C1 False, C2 True, C3 True, C4 True, C5 False, C6 True, C9_greedy True, C9_sampled True
replay_check.py: replayed 120 games, mismatches 0
tools.rl.replay: 10 of 10 (update 1), 10 of 10 (150), 10 of 10 (400), 10 of 10 (--only-snapshot)
pt7_p1_probe wpns3 / wpns2: digests equal to TR3-EVAL's output
```

I did not run the full suite (QA's).

## Findings

No defect, leak or process finding. Reproduced outcomes, not defects:

- [result] C1: 146 wins of 256, threshold 148. Reproduce: `python -m evaluation.tr3_thresholds judge evaluation/results/TR3-CRITERIA/tr2_control_rc4.jsonl evaluation/results/TR3-FT-EVAL/tr3_ft.jsonl`.
- [result] C5: 180 time-up draws of 704, cap 71 (114 in the two lurk cells; the other nine cells add 66).
- [note] Training-time evidence agrees with the evaluation: time-up fraction 0.454 (first 100 updates) to 0.475 (last 100), lurk-spk1 time-ups 1,794 of 2,065 (86.9%), training win rate against the lurker 0.052 to 0.079.
- [note] The `test_TR3_FT.py` report-command test fails when the run folder exists in the worktree (section 3). Suggest the Tech Lead make it skip when `tools/rl/logs/tr3-ft-run-1` exists; not edited here.
- [note] The brief said to branch from `main`, which has no code; I based on `4db0153` (section "Base note").
- [note] Policy latency is not separately measured; see below.

Leak findings: none found. Probed: legal-vocabulary and key-path digests equal TR3-EVAL's (73 paths, no new key), `git diff` of agents, tools/rl, pop and evaluation between the TR-3 and run commits empty, hidden-information source scan and encoder and leak tests in the 144 passed, the penalty wrapper reaching only `tools/rl_ft/` (not imported by `evaluation/`, `agents/` or `pop/`), 120-game replay and 192-game macro-count replay with 0 mismatches.
Baseline fairness: not re-audited (no change since TR3-FINAL). lurk-spk1 remains the opponent neither learned policy beats; the weakness is in the policy, not a deliberately weak bot (TR-2 reaches it in 0.70 of lurk-cell games, TR-3-FT in 0.125).
Reward and training method: as in the Gate 2 plan and decision #298: warm start from TR-3-final, 10 critic-only calls, FT_MIX, -0.25 on a time-up, lr 2e-4, seed 1, 1,200 s cap; the last weights exported, `checkpoint_chosen_by_score` false; the terminal reward still dominates (win > draw > loss holds with the penalty). The penalty is applied to training copies only (`mean_terminal` and the games log are unpenalised).
Checkpoint reproducibility: weights sha256 recomputed and equal to `summary.json`; every evaluation row carries it; `load_net_tr3` loads only with the sha; 40 of 40 logged training games replay to their `trace_sha256` and final snapshot hash. A same-seed retrain was not run (training not permitted), and a wall-clock-capped run is not bit-reproducible by seed alone (Gate 2 note F4); the update count (423) is recorded.
Train / held-out separation: no held-out, V7 or designated test opponent touched; `FT_MIX` contains no C2 out cell (Gate 2 section 1); the manifest `c4a0034e...` is unchanged. Monitoring games against baseline-4 on training starts occur in the trainer as for TR-3 (Gate 2 F2) and entered no batch; disclose.
Evaluation validity and confounds: protocol, engine and conditions pinned to the control; development (training) starts only; one training seed; the greedy arm is one game per condition, so C1, C2 and C5 swing by a few games and the C1 miss is within that; the fine-tune was designed after seeing TR-3's results on these same conditions, so choosing among the three policies on these rows is itself a selection on development data, and only the one authorised H7 run is independent. The macro-share replay is on greedy games only.
Local inference performance: measured, upper bound only: mean 0.73 s wall per greedy-or-sampled game of mean 1,141 frames, i.e. 3.8 ms per 6-frame decision interval including the engine and the opponent (median game 0.27 s, maximum 10.8 s), 12 parallel processes on a 10-core Apple machine. Not an isolated forward-pass timing and not a browser timing; the architecture (263-64-64-11) and inference code are unchanged from TR-3.
Replay and fallback: replay as in section 3; fallbacks 0 and policy_errors 0 in all 8,448 evaluation rows and all 423 training updates. The labelled `WAIT` fallback path was not exercised because no inference error occurred; it is covered by existing tests, not by this run. Note that the policy's own `WAIT` macro (41 percent of its decisions against the lurkers) is a chosen action, not a fallback.
Training-run readiness: not applicable (post-training evaluation). Nothing here supports a promotion on the frozen criteria; any further run or change of criteria is Saad's decision, and I do not propose changing thresholds to fit the result.

## Known limitations

- One training seed, one checkpoint. The two failed criteria are failed by 2 wins (C1) and by 109 time-ups (C5); C1 is within single-game noise, C5 is not.
- All starts are training starts; nothing supports a claim about unseen starts, V7 or H7.
- The comparison TR-2 / TR-3 / TR-3-FT is on development data that informed the TR-3-FT design.
- Macro shares are a replay of greedy games; sampled-arm shares were not measured.
- No isolated inference timing, no browser timing.
- `evaluation/results/TR3-FT-EVAL/*.jsonl` total about 12 MB (the rows re-derive every number).

## Unresolved findings

None that are defects. C1 and C5 are failed criteria (results). One test fails only because the finished run folder is present (note above).

## Requested next action

Orchestrator: Gate 3 on this report, `evaluation/results/TR3-FT-EVAL/judge.json` and `side_by_side.json` at the sha of `gate/TR3-FT-RESULT-EVAL`, then bring the result to Saad.

## Recommendation (Saad decides; evidence only)

- Against the frozen criteria, neither TR-3 nor TR-3-FT passes (both fail C1 by 2 wins and C5 by more than 100 time-ups). The pre-registered rule is therefore the #298 fallback: **TR-2 stays the shipped rival**. TR-2 is the control the thresholds were derived from; by the same arithmetic it would fail C1 (116 of 256) and C3 (128 spike deaths against a cap of 64) and passes the rest, which I note as arithmetic on the control's values and not as a judge run.
- TR-3-FT versus TR-3: no evidence-based preference. Greedy W/L/D is 460/64/180 against 457/61/186 and C5 is 180 against 186, differences inside single-game noise; the fine-tune left the lurker problem unchanged (114 lurk-cell time-ups in both), raised sampled lurk-cell sightings, but made the policy wait on 41 to 44 percent of its decisions against the lurkers and was slightly weaker against the kicker. I see no basis in these rows to prefer the fine-tune.
- If Saad wants to weigh product judgement over the frozen rule: TR-3 and TR-3-FT win about 65 percent of greedy games and lose about 9 percent (TR-2: 49 percent wins, 46 percent losses, 128 spike deaths), but about one game in four ends in a time-up draw, almost all against the lurker. That is a design choice for Saad, not an evaluation result, and any such choice should be disclosed with the two failed criteria and with the fact that the design of TR-3-FT used the development results.

## Student decision required

Yes, Saad's: which policy ships, and whether any further training line is opened. I make no decision and write no Student text beyond the draft disclosure above, which Saad may discard.
