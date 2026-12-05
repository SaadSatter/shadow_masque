---
handoff_id: HO-TR-2-V-ml-agent
task_id: TR-2-V
date: 2026-12-05 ET
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR-2-V.md@47fe817; reports/TR-2-consolidated.md@ad47780 (ml/TR-2-R); reports/TR-2-R-evaluation-specialist.md@1bb3089; reports/TR-2-R-qa.md@e2019b7; reports/INT-P-eval.md@f1826a7 (E1, E2, E6, E8); proposals/INT-final-candidate.md@cea49cb (sections 6.3, 7); RUN-scroll-run-3-record.md, RUN-TR-XF-record.md, RUN-TR-XP-record.md, INCIDENT-H7-2026-12-03.md and DECISIONS-2026-11-28.md rows 206-216 @47fe817
source_branch: ml/TR-2-V
source_commit: ad47780 (base; the commit that holds this file is the head of ml/TR-2-V, recorded by the receiver)
reviewed_commit: n/a
verdict: n/a
---

# TR-2-V: ml-agent report

Status: done. No training, no learning step of any kind, no game played, no replay run, no H7/H6/held-out file read (`evaluation/heldout/**` untouched; `H7.frozen_commit` is cited from the INT-P Gate 2 report, not opened), no weights written, no threshold changed, no merge, no paid call. All figures below come from files that already existed (run folder, comparison rows) read-only, or from committed reports. Run folders were hashed before and after; nothing changed.

## Work completed
1. Re-derived the six #212 criteria from the stored rows (the committed `reports/tr2r/cmp_an.py` re-run this session reproduces `reports/tr2r/cmp_an.out.txt` byte for byte) and tabulated them with evidence (section 1).
2. Wrote `tools/rl/analysis/tr2v_figures.py` (pure functions over rows; no engine) and ran it on `TR2-cmp` and on `games.jsonl` to get draws, WAIT locks and regressions per start and seat (section 2). Outputs: `reports/tr2v/cmp_figures.json`, `reports/tr2v/train_figures.json`.
3. Wrote the H7 freeze plan (section 3; same text in `proposals/H7-freeze-TR-2.md`).
4. Re-verified every artifact hash and every one of the 3,018 compressed snapshots against the manifest; built the preservation inventory with the local-only flags (section 4).

## Paths
- `docs/final/orchestration/reports/TR-2-V-ml-agent.md` (this file)
- `docs/final/orchestration/proposals/H7-freeze-TR-2.md`
- `docs/final/orchestration/reports/tr2v/cmp_figures.json`, `train_figures.json` (script output, regenerate with the commands under Tests run)
- `tools/rl/analysis/__init__.py`, `tools/rl/analysis/tr2v_figures.py`
- `tests/test_tr2v_figures.py` (4 tests, synthetic rows), `tests/test_tr2v_freeze_facts.py` (3 tests, code constants only)

## Acceptance criteria to evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Final consolidated section: what was trained, six criteria one row each, approved claim only | yes | section 1 |
| 2 | Self-play, stalemate, regression analysis with counts and file@line; plain statement on "significant weakness" under INT-P 6.3 (still proposals) | yes | section 2, 2.5 |
| 3 | H7 freeze plan: candidate commit, files to hash, E1 amendment, clean worktree, single claim, greedy only, incident, runtime, Saad's elements | yes, with one fact stated plainly: **no candidate commit C exists yet** | section 3 |
| 4 | Evidence inventory with SHA-256 (original and compressed), location, pushed or not, local-only flags | yes | section 4 |
| 5 | No training, no held-out, no new games beyond replay verification | yes | nothing run beyond hashing, decompress-and-hash of snapshots, and reading rows |

## 1. Final consolidated TR-2 section

### 1.1 What was trained
One run, authorised by #212: from scratch, seed 0, two workers, 16 episodes per update, lr 5e-4, gamma 0.995, lambda 0.95, clip 0.2, 4 epochs, minibatch 256, entropy coefficient 0.01, shaping on, snapshot every 5 updates (pool 6). Opponent mix baseline-4 25%, baseline-disguise 15%, baseline-weapon 10%, baseline-lurk 20%, self-play snapshot 30% (played: 25.1 / 15.0 / 9.7 / 20.2 / 30.0%). Code `88e997892c84c115f67f1aa3f7e8a492e594d3c9`. Stopped on the 5,100 s `time_cap` (trainer 5,107.9 s); **3,018 updates, 48,288 episodes, 2,082,275 macro decisions**; 0 policy errors, 0 fallbacks, 0 aborts; `checkpoint_chosen_by_score` false (last weights are the candidate). Weights `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab` (format `sm-ppo-mlp-1`, 251-64-64-9 tanh MLP, 428,208 bytes). `RIG_TRAP` stayed masked (chosen 0 times, #191). TR-1 comparator: 324 updates, 5,184 episodes, 342,733 decisions, weights `a6fac3c8...eb45`. Source: `reports/TR-2-consolidated.md@ad47780` sections 2, 3, 4, 13; run record `RUN-scroll-run-3-record.md@47fe817`. Hashes re-checked this session (section 4).

### 1.2 The six #212 criteria (matched TR-1 vs TR-2, same tool, harness, seeds, last weights, 40 development starts: 32 training, 8 V7)
Thresholds are the pre-registered ones (`evaluation/tr2_eval.py` at 88e9978; proposal r2 section 6; approved #212) and were not changed. Measured values equal `reports/TR-2-consolidated.md@ad47780` section 8, the committed script output `reports/tr2r/cmp_an.out.txt@ad47780` (re-run this session: identical), the tool's `TR2-cmp/report.json` (SHA-256 `d37835b8b0da14ded5d788cdadd45e8e8b8647d1bf15da857dd25a8e957e0475`, all six `pass`), and QA's independent recomputation `reports/tr2r-qa/qa_recompute.out.txt@e2019b7` (6 of 6 equal).

| # | Criterion | Threshold | Measured | Verdict | Evidence |
| --- | --- | --- | --- | --- | --- |
| 1 | D1: WAIT-only discovery, testable starts improved | >= 27 of 36 testable starts and >= 6 of 8 V7 | 33 of 36 (train 26 of 28, V7 7 of 8); 0 worsened. Games with a rival sighting 2 of 80 (TR-1) to 63 of 80 (TR-2) | pass | `TR2-cmp/{tr1,tr2}/greedy-wait.jsonl` (SHA-256 `b9fc68ad...`, `40f8bcf7...`); consolidated s8, s9.3 |
| 2 | D2: learner-initiated share of sighted sampled baseline-4 games | >= 38.5% and Wilson lower bound above TR-1's upper bound (32.0%) | 48.3% (764 of 1,582; Wilson 45.8 to 50.8) vs TR-1 29.6% (427 of 1,442; 27.3 to 32.0) | pass (pooled point estimate; clustered lower bound 36.3%, see 1.3) | `TR2-cmp/*/sampled-collateral.jsonl`, `sampled-problem.jsonl`; consolidated s8, s9.5 |
| 3 | Draw reduction at problem starts p04f, p11l, V7-1 | each below half the control rate (cuts 0.4625 / 0.3125 / 0.1125), including V7-1 | p04f 0.925 to 0.000; p11l 0.625 to 0.000; V7-1 0.225 to 0.000 (0 of 40 each; Wilson upper 0.088 < 0.1125) | pass | `sampled-problem.jsonl`; consolidated s8, s9.2 |
| 4 | Greedy losses | train <= 1 of 64, V7 <= 2 of 16 | train 0 of 64, V7 1 of 16 (V7-4 seat A) | pass | `greedy-b4.jsonl`; my `cmp_figures.json` regressions list (V7-4 A) |
| 5 | Previously successful starts (35) | at most 2 starts with draw+loss up by >= 10 points | 1 failing start: p02f 2 to 9 of 40 (+17.5 points); next largest +5.0 | pass | `sampled-collateral.jsonl`; consolidated s8, s9.7 |
| 6 | Hearts and length on paired wins | hearts +<0.15; share losing >= 2 hearts +<5 points; length <= 1.25x | sampled (n 1,433): hearts 0.529 to 0.537 (+0.008), share 7.9% to 8.5% (+0.6), length ratio 0.681. Greedy (n 72): 0.458 to 0.444; 4.2% to 5.6%; 0.688 | pass | `greedy-b4.jsonl`, `sampled-*.jsonl`; consolidated s8, s9.6 |

**Overall (#212: PASS = all six pass): PASS on the pre-registered pooled point estimates**, on development starts. Gate 2 (`reports/TR-2-R-evaluation-specialist.md@1bb3089`) confirmed it; PASS stands.

### 1.3 Required qualifiers (Gate 2 wording N2, #213 disclosure; to be quoted wherever PASS is quoted)
- Descriptive start-clustered intervals (starts resampled, 10,000 draws) are weaker: the TR-2 learner-initiated share has a clustered lower bound of 36.3% (QA 36.5%), below the 38.5% threshold, although the improvement over TR-1 stays positive (+9.3 to +28.2 points conditional; +11.1 to +31.4 on all games). The sampled combat upper bounds are 0.144 to 0.148 hearts (limit 0.15) and 4.6 to 4.7 points (limit 5), just inside the limits.
- **The TR-2 run completed 3,018 updates against 324 for TR-1 (9.3 times as many; 6.1 times the macro decisions), so every comparison with TR-1 is confounded with about nine times more training.** Other open confounds: one seed per arm; self-play fell from 50% to 30% and the lurker took 20 points in the same change; replay logging on in TR-2 only; development starts only (V7 seen by the analysis); criterion 1 and D2 use probes (WAIT-only, baseline-4) that TR-2 partly trained against (the lurker), so the discovery gain is partly in-distribution by design. The optional matched-budget control run was not authorised (#212) and was not run.
- **PASS does not authorise deployment, replacing the shipped policy, or running H7.** Those need Saad's separate approval (#212, #213).

### 1.4 The approved claim wording (#213), and nothing stronger
"The TR-2 training configuration produced a substantially improved candidate in this single-seed experiment." Every improvement is associated with the TR-2 opponent distribution in a single training run; this report makes no causal claim, no human-play claim, no held-out claim and no claim that the policy is better in general.

## 2. Self-play, stalemate and regression analysis (existing logs only)

Sources: `games.jsonl` (48,288 training games, SHA-256 `058e43f6...53ae`) via `tools/rl/analysis/tr2v_figures.py train`, output `reports/tr2v/train_figures.json`; comparison rows `TR2-cmp/{tr1,tr2}` via `... cmp`, output `reports/tr2v/cmp_figures.json`; replay-based findings from `reports/tr2r/eval_stalemates.json@ad47780` (45 of 45 replayed to logged hashes by the ML Agent, TR-2-R) and `reports/tr2r/standoff_replays.json@ad47780` (27 of 27); QA's 31 of 31 replays (`reports/TR-2-R-qa.md@e2019b7`). I replayed nothing new. Learner W/D/L is from the learner's seat (`outcome` against `learner_seat`). A "start" in training is the logged `pair_id` (16 pairs, each played in both seat orders), not an evaluation start id. No head-to-head game between TR-2 and TR-1 exists in the evidence: both are compared against baseline-4, the specialists and the probes, never against each other.

### 2.1 Training: draws by opponent, seat and start pair (`train_figures.json`)
| Opponent | Games | W | D (time-up) | L | Draw share | Seat A draw share | Seat B draw share |
| --- | --- | --- | --- | --- | --- | --- | --- |
| baseline-4 | 12,125 | 11,509 | 82 | 534 | 0.7% | 0.76% (46 of 6,069) | 0.59% (36 of 6,056) |
| baseline-disguise | 7,257 | 6,931 | 59 | 267 | 0.8% | 0.72% | 0.90% |
| baseline-weapon | 4,678 | 4,452 | 42 | 184 | 0.9% | 0.91% | 0.88% |
| baseline-lurk | 9,752 | 8,928 | 364 | 460 | 3.7% | 3.99% | 3.47% |
| self-play snapshot | 14,476 | 4,442 | 5,471 | 4,563 | **37.8%** | 38.19% (2,780 of 7,279) | 37.39% (2,691 of 7,197) |

- No seat asymmetry: self-play draw shares differ by 0.8 points between seats.
- Self-play draw share by 500 updates: 24.3% (1-500), 36.8% (501-1000), 37.7%, 38.2%, 42.1%, 46.5% (2501-3000), 61.0% (3001-3018, 77 games). Rising through the run. TR-1's self-play draw share was 37.5% (976 of 2,604; `TR-1-CONSOLIDATED-REPORT.md`), so it is **not lower**. 5,416 of the 5,471 self-play time-ups (99.0%) followed a sighting (consolidated s10).
- Across the 32 self-play cells (16 start pairs x 2 seats) the draw share ranges from 28.4% (tr-GL2, learner seat A) to 63.8%; **one pair stands out: tr-LL4 draws 63.5% and 63.8% in the two seats (381 of 600, 379 of 594)**, the next highest cell being 44.1% (tr-GG2/A). tr-LL4 seat A also has the lowest loss rate against baseline-4 of any cell (5 of 484, 1.0%; seat B 12 of 475, 2.5%; 0 draws in either). Cause not investigated (a start-specific mirror duel is a hypothesis).
- Draws against baseline-4 are concentrated: highest cells tr-GL4/A 12 of 499 (2.4%), tr-GG7/A 9 of 254 (3.5%), tr-GG7/B 7 of 221 (3.2%), tr-GL4/B 7 of 523 (1.3%); 14 of 32 cells have at most 1 draw.
- Late self-play standoffs (12 replayed, updates 2,800-3,000, 3,600 frames): adjacent standing duels (mean distance 1.0-1.02 cells, 1-2 positions, 0 or 2 heart changes in the last 1,200 frames; learner about half STRIKE). The 4 early ones (updates 7-59) were wandering, never in contact (`standoff_replays.json`; consolidated s11.2). Whether any human or scripted opponent induces such a standoff is not measured (scripted draw share is 1.6%).

### 2.2 Matched evaluation: draws, TR-1 vs TR-2, greedy and sampled (`cmp_figures.json`; 1 game per greedy condition, 20 replicates per sampled condition)
| Block | TR-1 W/D/L | TR-2 W/D/L | TR-1 draws never / after sighting | TR-2 draws never / after sighting |
| --- | --- | --- | --- | --- |
| greedy baseline-4 (80) | 73 / 6 / 1 | 79 / 0 / 1 | 6 / 0 | 0 / 0 |
| greedy disguise (64) | 60 / 4 / 0 | 64 / 0 / 0 | 4 / 0 | 0 / 0 |
| greedy weapon (64) | 60 / 4 / 0 | 64 / 0 / 0 | 4 / 0 | 0 / 0 |
| greedy WAIT-only (80) | 10 / 70 / 0 | 61 / 19 / 0 | 70 / 0 | 9 / 10 |
| greedy lurker (80, diagnostic) | 2 / 78 / 0 | 68 / 10 / 2 | 78 / 0 | 9 / 1 |
| sampled baseline-4 (1,600: collateral 1,440 + problem 160) | 1,464 / 98 / 38 | 1,563 / 2 / 35 | 68 / 30 | 0 / 2 |
| sampled lurker (160, diagnostic) | 53 / 104 / 3 | 148 / 7 / 5 | 81 / 23 | 0 / 7 |

Greedy baseline-4 draws, TR-1 (6, none sighted): V7-1 B, V7-5 A, p04f A and B, p11l A and B; specialists 8 (p04f and p11l, both seats, both opponents). TR-2: 0 and 0. Sampled baseline-4 draws, TR-2: 2 of 1,600, both after a sighting (collateral).

### 2.3 WAIT locks and no-discovery conditions (TR-2, greedy; per start and seat)
- **WAIT-only, 19 draws.** (a) **Never sighted, 9 conditions**: V7-1 A, V7-3 B, V7-5 B, V7-7 A, V7-8 A, p04l A and B, p11f A and B. (b) **Sighted, 10 conditions**: six are a **WAIT lock after finding the rival** (p08f, p10l, p15f, both seats each: stands at one position at distance 4 to 5 from the passive rival for 3,300 to 3,550 frames after the sight, 0 heart changes); V7-6 B stands adjacent (distance 1) for 3,576 frames without a hit; V7-2 A, V7-4 B, V7-7 B sight late (frames 426, 396, 1,602) and never close. Replay evidence: `eval_stalemates.json@ad47780`, entries `train/p08f/{A,B}/wait/G/10000`, `train/p10l/...`, `train/p15f/...`, 45 of 45 verified.
- **The same 9 conditions in (a) are the 9 never-sighted draws against the lurker** (greedy); the 10th lurker draw, V7-7 B, is sighted late. Two starts, p04l and p11f, never sight a passive rival in either seat against either probe. Against the active baseline-4 the same conditions are all wins (TR-2 greedy baseline-4: 79 / 0 / 1).
- No WAIT-only condition got worse than TR-1: TR-1 drew 70 of 80 (2 sighted games, both won), TR-2 61 wins. WAIT locks are therefore a remaining weakness, not a regression.
- WAIT lock rate: 6 of 80 WAIT-only conditions (7.5%), 3 starts, both seats; greedy only (sampling breaks the lock, #211, but is not deployable).

### 2.4 Regressions vs TR-1 (`cmp_figures.json`, key `regressions`: 28 conditions with more draws or more losses; full list there)
Condition = (block, start, seat, opponent). Counts by block: greedy baseline-4 1, greedy lurker 2, sampled collateral 14, sampled lurker 5, sampled problem 6 (V7-1 B x3 opponents, V7-5 A x3 opponents). No greedy WAIT-only, disguise or weapon condition regressed.
- **Greedy**: V7-4 A baseline-4 win to loss (the only TR-2 greedy loss; criterion 4 V7 count 1 of 16). Lurker (diagnostic): V7-3 A draw to loss; V7-6 A win to loss.
- **Sampled baseline-4, collateral starts (36 starts, 1,440 games; losses 35 to 31, draws 24 to 2)**: 14 conditions have more losses and/or draws. Loss increases of 2 or more in a condition (of 20): p02f A 1 to 5 and p02f B 1 to 4 (the one failing start, all the same 224-frame game, consolidated s9.7), V7-3 A 0 to 2, V7-7 B 0 to 2, V7-8 B 1 to 3, p00f A 0 to 2, p14f B 0 to 2. Others are +1 (p03f A: one draw; V7-6 A: one draw and one loss; p03l A, p10l B, p12l B: one loss each; p08l A and V7-8 A: one loss while TR-1's draws there, 2 and 1, went to 0). Seats: 8 of the 14 are seat A, 6 are seat B.
- **Sampled problem starts**: V7-1 B draws 9 to 0, but losses 0 to 1 (baseline-4), 0 to 1 (disguise), 0 to 3 (weapon); wins 11 to 19, 11 to 19, 11 to 17. **V7-5 A draws 3 to 0 and losses 0 to 3 with wins unchanged (17 to 17)** for baseline-4, disguise and weapon (identical counts across the three opponents; whether they are the same three game trajectories was not checked): there the draw reduction became losses, not wins.
- **By opponent (sampled problem starts, n 160 each)**: baseline-4 losses 3 to 4; disguise 3 to 4; weapon 4 to 9 (small n; no test applied). Sampled lurker (diagnostic, n 160): losses 3 to 5.
- Net: sampled baseline-4 losses did not fall as draws did (38 to 35 of 1,600, consolidated s12.6). Draws fell by 96 of 98; losses fell by 3.

### 2.5 Is any finding a "significant weakness" by the INT-P 6.3 thresholds?
**These thresholds are still proposals** (`proposals/INT-final-candidate.md@cea49cb` section 6.3, "proposed thresholds for Saad to accept, change or reject before the first session"; Gate 2 E8 asks for two amendments). Saad has not accepted them. Read as written:
- **Technical failure** (any policy error, rival fallback, crash, aborted duel or failed weights check in any session): not met in the logs: 0 policy errors, 0 fallbacks, 0 aborts across 48,288 training games and 4,896 comparison rows; final check 128/0/0. (The trigger is written for playtest sessions; no human session on TR-2 exists.)
- **Stalemate or non-engagement** (in at least two different players, a round ending `draw:time_up` or no exchange for 60 s with the rival seen, plus "rival did nothing" on the observation sheet): **cannot be evaluated: it is defined on human players and no human has played TR-2** (the only logged external session is P01 on ppo-run-1, one-room line). The log analogues exist and are reported above (WAIT lock vs a passive seat, 6 of 80 conditions; post-contact self-play standoffs, 37.8% of self-play games). They are of the kind the proposal calls "already seen in TR-2 (WAIT lock)" and says to report to Saad with the traces; they do not fire the trigger as defined.
- **Experience** (half the players and at least three with fairness R4 at 3 or below and a complaint about repeated disarm or attack, or half stopping early): cannot be evaluated; no human data.
- **My reading, labelled as such:** by the proposed thresholds as written, **no finding is a "significant weakness"** (one trigger not met, two not evaluable). That is not evidence that no weakness is significant. The demonstrated weaknesses (self-play standoffs; WAIT lock after sighting on 3 starts; no discovery on p04l and p11f against passive probes; p02f; losses not falling) are bounded, are not regressions against TR-1 except p02f and the loss increases in 2.4, and none was tested on humans. Whether any "warrants" a further iteration (#213) is Saad's call, after playtesting; I do not recommend training, and the schedule note (about 1.5 hours of training plus gates, G4 recording 2026-12-14 per #215) is a fact, not a recommendation.

## 3. H7 freeze plan (same content as `proposals/H7-freeze-TR-2.md`, whose sections 1 to 7 are 3.1 to 3.7 here; a proposal, not an authorisation)

### 3.1 What exists and what does not

| Item | State on 2026-12-05 |
| --- | --- |
| Candidate weights | `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab` (428,208 bytes, last weights of scroll-run-3, run commit `88e997892c84c115f67f1aa3f7e8a492e594d3c9`). Re-hashed this session on the run folder: equal. |
| **Exact candidate commit C** | **Does not exist yet.** It is the commit that will hold the integrated candidate. Today: PR #46 (`ml/TR-2-I` d046f33) is unmerged; `task/INT-I` is at `77fc8e9` (failing tests only, red); `origin/experiment/scroll` is `8e35b97` and does not contain `88e9978`. No SHA can be stated honestly. C is fixed when INT-I has passed Gates 1 to 3 and Saad has merged it into `experiment/scroll`. |
| Freeze commit F | does not exist; defined in 3.3 |
| Sealed H7 | seal commit `aa2c0dd`, frozen pointer names `58b6115` (per INT-P Gate 2). No H7 claim exists in the ledger (INT-P proposal 7.1). |
| Post-seal changes to the run script | `tools/eval/run_h7.py` differs from the `58b6115` blob (SHA-256 `a517b506...db934`): six commits, +203 -15 lines (E2). At `ad47780` its SHA-256 is `ca5e9e836a79c84bc6c28e5d37ef34fc91cf2bc06eede77f9bb1ee0e607e2c8f`. |

### 3.2 Files to hash and record in the authorisation (E2)

Computed at `ad47780`; **recompute at F** and quote the F values. The two sealed code files are byte-identical to the seal `aa2c0dd`.

| File | SHA-256 at ad47780 | Equal to the seal aa2c0dd? |
| --- | --- | --- |
| `tools/eval/run_h7.py` | `ca5e9e836a79c84bc6c28e5d37ef34fc91cf2bc06eede77f9bb1ee0e607e2c8f` | no: changed after the seal (disclose, E2) |
| `evaluation/h7_decision.py` | `a02144ae433abdf494429ac8b606304bd387282e7460cc35e4e46fdd497d52b1` | yes |
| `evaluation/stats.py` | `9ac0fb371449e8b4c2f42ed46dcced86157855769920b58fad3d8dd744be66d0` | yes |
| the weights file at C | must equal `254690a8...6ebab` | n/a (new file) |
| `H7.json`, `H7.manifest.json`, `PROTOCOL.md` | the Evaluation Specialist records their git blob ids equal `aa2c0dd` (existing blob test); this plan does not open them | verified by test only |

### 3.3 Sequence (adopts INT-P 7.2; E1 and E6 applied)

1. PR #46 merged; INT-I merged into `experiment/scroll`; INT-I Gates 1 to 3 closed. **That commit is C.**
2. **The E1 test amendment goes into C, not F.** `run_h7.check_frozen` refuses any path changed between the frozen commit and HEAD outside `allowed_after_seal()` (`H7.json`, `H7.manifest.json`, `evaluation/scenarios/validation_b.json`, `tests/test_t28prep_h7_rule.py`, `tests/test_t41_fix3.py`, the four ledger files, `evaluation/heldout/H7.frozen_commit`). `tests/test_e1_i_docs.py` is not in the set. Pinned today by `tests/test_tr2v_freeze_facts.py` (passes on this branch).
   - The amendment (needs Saad's approval; it changes an existing test): in `test_every_h7_artifact_and_the_old_protocol_are_byte_identical_to_the_seal`, skip exactly the path `evaluation/heldout/H7.frozen_commit` and still compare every other `H7*` blob, `PROTOCOL.md` and the ledger names to `aa2c0dd`. Nothing else in that file changes; `test_the_sealed_decision_code_is_byte_identical_to_the_seal` stays as is.
   - The weakening is real and narrow: after it the test no longer detects a rewritten pointer. The pointer is detected instead by the `git diff --name-only C F` step below and by `check_frozen`.
3. **F = C plus one commit that changes only `evaluation/heldout/H7.frozen_commit`** to C's full 40-hex SHA. Verify `git diff --name-only C F` prints exactly that one path. F is made only on Saad's written instruction; the ML Agent makes no re-freeze commit.
4. Evaluation Specialist, before F: reads `check_frozen` and `allowed_after_seal` against the real `C..F` file list and records the result; confirms the sealed blobs equal `aa2c0dd`; confirms the symmetry reading (E2 a): under the reference baseline-4-against-itself, wins minus losses is 0 by construction (`SYMMETRY_TEXT` in `run_h7.py`), so the rule "wins minus losses at least baseline-4's own" means "at least 0". I did not verify `h7_decision.decide` arithmetic.
5. Seed key: `python3 tools/eval/run_versus_suite.py --make-seed-key PATH` with PATH **outside the checkout**, mode 0600, never overwritten; its id recorded. (An untracked file under `evaluation/` or `tools/eval/` makes the tree dirty, decision #64; `evaluation/runs/` is git-ignored but the key should not live in the repository at all.)
6. **Clean worktree at exactly F**, used for nothing else: `git status --porcelain --untracked-files=all` empty. Any commit after F that changes a path outside the allowed set (documents included) makes the run refuse (E6), so G4 packaging and other work continue on other branches and worktrees. `H7.second_claim_authorisation.json` must not exist (no second-claim token is authorised, #203). Machine load recorded; no training or full suite running (#190).
7. One command, no other flag (`--seed` stays 0; default `--h7`, `--manifest`, `--ledger`; default `--out`):
   `python3 tools/eval/run_h7.py --weights <weights path at F> --sha256 254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab --seed-key-file <key path>`
   (weights path to be named by INT-I; not known today).

What the script does, read from `tools/eval/run_h7.py` at `ad47780`: refuses an `encoder_valid = False` net (TR-2 passes; ppo-run-1 would be refused), refuses a second claim for the same sealed file unless a strict token exists, refuses an unclean tree or a commit that differs from the frozen pointer beyond the allowed set, **writes the claim line to the ledger before the first game** (so a crash or abort consumes the claim), and plays 16 games for the policy (8 starts, both seats) and 16 reference games (baseline-4 against itself). It plays baseline-4 only, greedy only (no sampling option exists in the script), and hands the rows unchanged to `h7_decision.decide`.

### 3.4 The single claim, and the only sentence allowed

One H7 claim for one final frozen candidate across all weights files (E1-D6, #202, #203). Greedy only, baseline-4 only. If ACCEPT, the only sentence that may be said is the sealed one: the policy is "not collapsing relative to baseline-4 on 8 unseen start configurations of the known map". Never "beats", "navigates", "reads the screen", or any claim about other maps. H7 does not authorise deployment or replacing the shipped policy by itself (#212, #213). The H7 report must carry: the TR-2 confounds (one seed; self-play 50 to 30 percent and the lurker changed together; 9.3 times TR-1's updates; replay logging on only in TR-2; development starts only; discovery probes partly trained against), the post-seal changes to `run_h7.py` (E2), and the incident record below.

### 3.5 Incident constraints (`INCIDENT-H7-2026-12-03.md`, #203)

- Disclose the incident and its containment verdict (CONFINED: 0 meaningful seed, cell or pair matches; no games; no H7 data returned to any worker) in the H7 report when H7 is read.
- Print the H7 stalemate reference from H7's own reference games only; the 62 percent figure was measured on V7 and must not be reused.
- Nothing from a development-start result may be presented as H7 evidence; PASS on development starts is not an H7 result.
- No worker other than the one Saad names may open H7 files; this proposal's author did not.

### 3.6 Expected runtime (estimate, not measured on H7)

The harness plays 32 duels. On the matched comparison (`TR2-cmp/tr2`, 368 greedy rows) the mean wall time per game was 0.071 s (maximum 0.42 s, total 26.0 s); the whole 4,896-row comparison took 288 s. Estimate for H7: a few seconds to about one minute of play plus start-up. A cap of 10 minutes is more than enough; Saad sets it. This cannot be confirmed without running H7, which is not requested.

### 3.7 Elements Saad must state in the authorisation (his words; nothing here is his wording)

1. The full 40-hex candidate commit C and freeze commit F, and that `git diff --name-only C F` is the one path `evaluation/heldout/H7.frozen_commit`.
2. The weights path at F and its SHA-256 `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab`; that the file at C hashes to it.
3. The sealed H7 file's SHA-256 (recorded by the orchestrator in `REVIEW_LOG.md`).
4. Approval (or rejection) of the narrow E1 amendment to `tests/test_e1_i_docs.py` (the `H7.frozen_commit` exemption), as an existing-test edit.
5. The SHA-256 of `tools/eval/run_h7.py`, `evaluation/h7_decision.py` and `evaluation/stats.py` at F, and acknowledgement that `run_h7.py` changed after the seal (E2) and that this is disclosed with the incident.
6. The symmetry reading of the reference rule ("wins minus losses at least 0").
7. One claim, one run: a crash, interruption or abort consumes it; no retry, no rerun, no second-claim token, no choosing another candidate on H7's results.
8. Greedy only, baseline-4 only, default paths, the exact command above, seed 0, no other flag.
9. Who runs it, in which clean worktree at F, with the seed key outside the checkout, the runtime cap, and where the output goes; that Saad reads the result himself.
10. The decision rule is the sealed one, unchanged, and the sentence allowed on ACCEPT (3.4).
11. The incident disclosure and the confound disclosure (3.4 and 3.5) in the H7 report.
12. What the result does and does not authorise (no deployment or policy replacement by itself).
13. Whether the single claim is spent before the first human playtests (Gate 2 E8): hold H7 until Saad has seen the first rounds, or accept in writing that H7 judges candidate C only. A further training run after H7 would make this candidate no longer final.
14. The freeze after F: nothing that touches the run changes between F and the run; ordinary work continues elsewhere.

## 4. Evidence preservation inventory

Base directory for local paths: `/Users/saadsatter/Classes/AI_Pract_Building_Games/` (call it `$B`). "Pushed" means the file is on an `origin` branch. **None of the run folders, row files or logs below is in git** (they are outside the repository by design: `tools/rl/logs/` and `sm-xp-runs/` are not tracked). Hashes were re-computed this session on the files on disk (62 files, full values in `reports/tr2v/hashes.txt`, paths relative to `$B`); each equals the value in the run record or consolidated report.

### 4.1 Training and comparison run folders

| Item | Location | Contents and SHA-256 | Pushed? |
| --- | --- | --- | --- |
| **TR-2 weights (the candidate)** | `$B/sm-run-88e9978/tools/rl/logs/scroll-run-3/weights.json` | `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab` (428,208 bytes) | **No. Local disk only.** Not under `agents/rl/weights/**` (INT-I has not committed it). |
| scroll-run-3 (TR-2) run folder, 638 MB | `$B/sm-run-88e9978/tools/rl/logs/scroll-run-3/` | config `da228b33319d18559b8e1ae402c361f322d053d5afb8796aaa7a76cae6fec2bd`; games.jsonl `058e43f63a8ab1a2e6bf4d2fb500f72a62259c3f16c336f93151e710109b53ae`; log.jsonl `47be3f9436b77354582e625dd70ceb2bbf23ca4cc0f43cd7406b104c485c51ab`; provenance `e89c82ee28033d0d0cd93f384d1d5e33b67fcebcc84933e141c20b63ec82d261`; snapshots.jsonl `33fa7452fc0d25b078f2eb6438d4f9c1320eb06427b5b072ad8f568ebd8321ed`; summary `03252b81280f69b5f07e21b9b5484c2558868780e62c53fe4efdef24f07fed32` | No |
| scroll-run-3 stdout / driver logs | `$B/sm-run-88e9978/tools/rl/logs/scroll-run-3.stdout.log`, `.driver.log` | stdout `65a8e5bf31b7df63054862d95022b7185d27d850fc7561bb7e4bdebaea688da3`; driver `0e30419cfc34b174f3850ac222ec7c1661e77c98df9dd34b5e61f2d8f73bd15a` | No |
| scroll-run-3 snapshots, 3,018 files (original size 1,295,942,116 bytes; compressed 581,953,166 bytes) | `.../scroll-run-3/snapshots/<sha>.json.gz` | per-file original and compressed SHA-256 and bytes in the manifest below | No |
| Snapshot manifest (per file: original SHA-256 and bytes, gzip SHA-256 and bytes) | `$B/sm-xp-runs/scroll-run-3-snapshots-manifest.tsv` | `ee4eb32ecf1de682b2c1dc2622cf80a1a241045119047a369c84bc7f3dc1be75` (632 KB) | **No. Local only; it is the only record that lets the compressed snapshots be verified.** |
| Compression log | `$B/sm-xp-runs/scroll-run-3-compress.log` | `d89988d3bbb67949699d31845724d9179a55258bd2fa640b1012c38f7e324ec1` | No |
| TR-1 (scroll-run-2) run folder, 4.1 MB | `$B/sm-run-03ead03/tools/rl/logs/scroll-run-2/` | weights `a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45`; config `3fd486698bcc733b094ad056f6187a7da96ac9aad334bf01164c784ed3ee2800`; log.jsonl `e9962095a5939879f56145efeaccc765084201a6904204ac4eace30d0662429b`; summary `059157b08287c2cc51c584e227decb2485fc7cbe8ebd8c83ccd029390288b692`; sibling `scroll-run-2.stdout.log` `512c86cbcdcc0fdcdef36e04a7f196506ced775a4977ff05a4a830efc72c63a5`, `scroll-run-2.start` `371484123b134db15684ceca057fc5423b827cf6a22f1a3b266d70de433c43e9` | **No. Local only.** It has **no games.jsonl and no snapshots** (replay logging was off in TR-1), so TR-1 training games cannot be replayed from the folder. |
| TR2-cmp matched comparison, 2.2 MB | `$B/sm-xp-runs/TR2-cmp/{tr1,tr2,tr1-repro,tr2-det}/*.jsonl`, `report.json`; driver log `$B/sm-xp-runs/TR2-cmp.driver.log` | report.json `d37835b8b0da14ded5d788cdadd45e8e8b8647d1bf15da857dd25a8e957e0475`; all 16 row files: full SHA-256 values in `reports/tr2v/hashes.txt` (computed this session, committed with this report); driver log `ba9ecbbe6072ec17d66cde7abb0ffb58d2c0f9df303290a1f27b0dfe72298754` | **No. Local only.** Every figure in the consolidated report, QA's recomputation and section 2 here derives from these rows. |
| TR-XF outputs (code `5ad4b04`), 3.5 MB | `$B/sm-xp-runs/TR-XF-5ad4b04/` | rows.jsonl `c6763584db63af199c0a813b626efc99d5b1eeea56e3ecf9bcd3d69d9e6e1784`; report.json `69f328e3863e335dab2f157a27ddb54de129eb46757e201af1f7ccbbb21558c4`; replay-full.json `97164b740ccbb7eee2613c002985a39345b5189763c45c2e94479a62b637179d`; driver log `2d2afe1d23cbe60c109be05bcc34d55b8b1cca56338ad5d6f01b5a8798926a9b` | No (code commit 5ad4b04 is on `origin/eval/TR-XF`) |
| TR-XP outputs (code `d0c6b86`), 1.4 MB | `$B/sm-xp-runs/TR-XP-d0c6b86/` | rows-tuning `559ce41713a353b43f953049a4e391b8cc4f4f737f1a87ef66d29b12dfb491e4`; rows-validation `cf46c017bfe9a0682bdbfd83b74dfcc410736cdbd52b710f3b882e0083bc34d1`; replay-full `e13d93086406bcab2e165f53ddd4b3236c416acefa781f0b9e30e7ab59e8e006`; report.json `cb764b819c62a80890da2de8ae372add4ea20c10113b10d58c29db487870cc91` | No (code on `origin/eval/TR-XP`, `origin/experiment/scroll`) |
| Frozen code worktrees | `$B/sm-run-03ead03` (TR-1, 03ead03), `$B/sm-run-88e9978` (TR-2, 88e9978) | n/a | Commits 03ead03 and 88e9978 are on `origin/ml/TR-2-I` and `origin/ml/TR-2-R` (88e9978 is not on `origin/experiment/scroll`); the worktree directories themselves are local |
| Orchestrator's run drivers (scratchpad) | `/private/tmp/claude-501/-Users-saadsatter-Classes-AI-Pract-Building-Games-princeofpersia-reconstruction/cb3e2471-03af-4c1e-a5de-658b7376571d/scratchpad/` | `tr2_train.sh` `515f224d906b5ce2e7e9022f631bab4c7affb76bb2b31fd4c9c18f84903febd6`; `tr2_cmp.sh` `f73640495ef9180e58b575ab14dbe7aef90f567b7c3a8b41c626bc04567c2cec`; `tr2_cmp_cap.sh` `5d6c894d70e8650468c88909f03fa43de721782776107001665339520a626c09`; `compress.sh` `98db05367231608047c0f29884b74b971ea4a2b94a553659be7c91caedb6d26d`; `rowcmp.py` `bb29038d890eeddab358700ae7c685ac58c6fff7e5aef08819b1e1d7f91e4bbe` | **No. A temporary directory** (`/private/tmp`), cleared by a reboot or routine cleanup. The run record cites these scripts by name only. |

**Snapshot verification done this session (read-only):** for all 3,018 snapshot files I recomputed the SHA-256 and size of the compressed file and of its decompressed bytes and compared with the manifest: **3,018 of 3,018 equal, 0 mismatches, 0 missing; the file name equals the original SHA-256** (the decompressed content hashes to its own file name). The manifest's own hash equals the run record's `ee4eb32e...be75`. Run-folder files were not modified (hashes above equal the run record).

### 4.2 Reports, proposals, code and branches (all on `origin`; heads from `git ls-remote`)

| Item | Branch @ head | Pushed |
| --- | --- | --- |
| TR-2 consolidated report, ML report, analysis scripts and outputs `reports/tr2r/` | `ml/TR-2-R` @ `ad477809ab53cfc57f4ecd23c4de667256224ea5` | yes |
| TR-2 QA report and recompute script `reports/tr2r-qa/` | `gate/TR-2-R-qa` @ `e2019b7d26c73acd4e53a99d1223eac6d1792261` | yes |
| TR-2 Gate 2 report | `gate/TR-2-R-eval` @ `1bb3089194c60c0f94f15552b5fa388fd7d974a7` | yes |
| TR-2 proposal, readiness and gates | `ml/TR-2-P` @ `c4c2a34b`, `ml/TR-2-I` @ `d046f33aa1dbfe64241c2dd787b3868b049539f1`, `gate/TR-2-P-qa`, `gate/TR-2-P-eval`, `gate/TR-2-P-r1-qa`, `gate/TR-2-P-r1-eval`, `gate/TR-2-I-qa` @ `5db3d28c`, `gate/TR-2-I-eval` @ `ebb5c3bf` | yes |
| TR-1 and TR-1A | `ml/TR-1` @ `f970bfed`, `ml/TR-1A` @ `d007e7ca`, `gate/TR-1-eval`, `gate/TR-1A-qa`, `gate/TR-1A-eval` | yes |
| TR-X experiment runner, TR-XF, TR-XP and their gates | `eval/TR-X` @ `769e06c4`, `eval/TR-XF` @ `5ad4b04d`, `eval/TR-XP` @ `2088faf6`, `task/TR-XR`, `fix/TR-XR-c1`, `fix/TR-XR-c2`, `gate/TR-X*` | yes |
| INT-P proposal and gates | `task/INT-P`, `gate/INT-P-qa`, `gate/INT-P-eval` @ `f1826a7` | yes |
| H7 incident audits | `audit/H7-INC`, `audit/H7-INC2` | yes |
| Orchestration records (run records, decisions, incident) | `main` (the brief's base `47fe817`) | yes |
| This task | `ml/TR-2-V` | pushed with the report commit |
| **Local-only branches in this clone** (not on origin) | `task/INT-I` (head `77fc8e9`, failing tests only), `gate/INTEG-check`, `audit/G4-PKG`, `sd1-r1-work`, `experiment/gcp-ppo-cpu`, and many `worktree-agent-*` branches | **not pushed**; none holds TR-2 evidence, but `task/INT-I` is the planned home of the candidate integration |

### 4.3 Flags (things that exist only on local disk)
1. **The candidate weights file exists only in the run folder on this machine.** No pushed branch contains it. If the folder is lost, the candidate cannot be recovered or re-hashed; recovery would need a retrain (not authorised). INT-I will place a copy in `agents/rl/weights/` on its own branch; until that is pushed, there is one copy. Recommended for Saad: a second copy of `weights.json` and its hash, and the manifest, outside this laptop (a decision for him; I copied and moved nothing).
2. **The whole comparison row set `TR2-cmp` (2.2 MB) is local only**, yet all PASS evidence and every Gate 1 and Gate 2 recomputation depend on it. It is small; committing it, or archiving it with its SHA-256 list, would make the evidence reproducible from a clone. Not done: it is outside my write set.
3. **The snapshot manifest and compression log are local only** and are the only record binding the 3,018 compressed snapshots to their original hashes (needed by `tools.rl.replay` after `gunzip -k`).
4. **TR-1 has no replayable games** (no `games.jsonl`, no snapshots): TR-1 training behaviour rests on `log.jsonl`, the summary and the TR-1 report only.
5. The run drivers sit in a `/private/tmp` scratchpad.
6. 1.3 GB to 638 MB: the run folder is above the 500 MB N-2 budget under the one-time exception (#213, #214); not a new finding.
7. Hashes in this inventory are of files on disk now. Whether any backup of `$B/sm-xp-runs` or `$B/sm-run-*` exists (Time Machine, cloud) is not known to me.

## Tests run
```
uv run --frozen --all-extras pytest -q tests/test_tr2v_figures.py tests/test_tr2v_freeze_facts.py
7 passed in 0.15s
python3 -m tools.rl.analysis.tr2v_figures cmp   $B/sm-xp-runs/TR2-cmp                 > docs/final/orchestration/reports/tr2v/cmp_figures.json
python3 -m tools.rl.analysis.tr2v_figures train $B/sm-run-88e9978/tools/rl/logs/scroll-run-3/games.jsonl > docs/final/orchestration/reports/tr2v/train_figures.json
python3 docs/final/orchestration/reports/tr2r/cmp_an.py   -> identical to reports/tr2r/cmp_an.out.txt (diff: no output)
```
The full suite was not run here (another worker runs it, per the dispatch). The 7 tests need no run folder and no network.

## Findings
- [minor] No candidate commit C exists; section 3 cannot name one and says so. It will exist only after INT-I and PR #46 are merged.
- [minor] E1/E2/E6 from INT-P Gate 2 are incorporated; `tests/test_tr2v_freeze_facts.py` pins the facts that `tests/test_e1_i_docs.py` cannot ride in F and that the run script and sealed decision files may not change after C. I did not verify the `h7_decision.decide` arithmetic under the symmetry reference (E2 a); that is for the Evaluation Specialist before F.
- [minor] Section 2.4: V7-5 A (draws 3 to 0, losses 0 to 3, wins unchanged) and p02f show that part of the draw reduction at specific starts became losses. Reported, no threshold affected.
- [minor] Evidence inventory flags 1 to 5 (section 4.3).
- No unreported failure, no leak, no held-out access.

## Known limitations
- Section 2 uses existing logs only: nothing was replayed or re-run. WAIT-lock and standoff mechanics rest on the TR-2-R replays (45 and 27, plus QA's 31); the guard probe was not repeated. The per-pair self-play outlier (tr-LL4) is a count, not an explained mechanism. Sampled replicates repeat games when the policy is nearly deterministic (26% of training games repeat a trace), so counts overstate effective n; no significance test is applied to any regression count.
- Section 2.5 applies proposed thresholds that Saad has not accepted, to logs, not to human sessions; its conclusion is "not evaluable or not met", not "no weakness".
- Runtime in section 3 is an estimate from development-start games, not a measurement on H7.
- I did not verify that any backup exists (4.3 item 7).

## Unresolved findings
None of mine. Open for others: the Evaluation Specialist's pre-F reading of `check_frozen` and `decide`; INT-I (C does not exist); Saad's approvals listed in section 3.

## Requested next action
QA (Gate 1): recompute section 1.2 (already recomputed by QA at e2019b7; re-run `tools/rl/analysis/tr2v_figures.py` and compare with `reports/tr2v/*.json`), check the section 2 numbers against `games.jsonl` and `TR2-cmp`, verify the section 4 hashes and the 3,018-file snapshot check, run `tests/test_tr2v_*.py`. Then the Evaluation Specialist (Gate 2) on sections 2.5 and 3 (E2 a, E6). Read this file at the head of `ml/TR-2-V`.

## Student decision required
none from this report. Saad's open decisions are listed in section 3 (the authorisation elements, the E1 test-amendment approval, whether H7's single claim is spent before the first playtests, whether to keep a second copy of the weights and the evidence).
