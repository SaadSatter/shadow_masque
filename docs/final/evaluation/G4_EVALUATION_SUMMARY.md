# G4 evaluation summary: the shipped AI rival (TR-3)

Consolidated 2026-12-14 from existing records. **No new run was made for this file** and no number here is new; each row names its source. Nothing here changes the TR3-EVAL verdict.

## 1. What the in-game model is

The released rival is **TR-3, a small PPO policy that runs locally**, inside the game process: a 263-64-64-11 tanh MLP in pure Python, greedy argmax over the legal macro-actions. It calls **no external model or API**. The legacy midterm LLM player (Claude Haiku 4.5, `--live`) is not the rival and was not evaluated for G4.

| Item | Value | Source |
| --- | --- | --- |
| Weights | `rival_weights/tr3-run-1.json`, SHA-256 `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`, format `sm-ppo-mlp-1`; loads only with that hash | `CONFIGURATION.md`; `agents/rl/tr3.py` (`load_net_tr3`) |
| Vocabulary | 11 macro slots (TR-2's 9 plus `THROW`, `KICK`); `RIG_TRAP` masked | `CONFIGURATION.md` (#291) |
| Training | one run, seed 0, 1,722 updates, 2,486,210 steps, 5,111.8 s, 0 policy errors, 0 fallbacks | `orchestration/reports/TR3-EVAL.md` section 1 |
| Release | identical weights in `gold` and `gold-controls-panel` (`c19f500`) | `RELEASE_ALIGNMENT.md` |

## 2. Live local model evaluation (actual TR-3 inference)

These games ran the trained TR-3 network itself on each decision. They are not replays and not mocked decisions.

| Item | Value |
| --- | --- |
| Protocol | frozen `evaluation/results/TR3-CRITERIA/PROTOCOL_MANIFEST.json`, SHA-256 `c4a0034ea0b767cf91fc80b95a6ad6f35ed301d42d8b10ee9f9dc3508eb73a76`; engine `888172a`; same protocol as the TR-2 control |
| Conditions and seeds | 64 development conditions; greedy seed 10000; sampled seeds 60000 to 60009 at temperature 1.0 |
| Trials | 8,448 games: 11 gated opponent cells (7,744 games) plus the kicker cell (704); 704 greedy games are gated |
| Opponents | scripted bots, 12 cells: in the training mix b4-spk1, disguise-spk1, weapon-spk4, lurk-spk1; out of the mix weapon-spk3, weapon-spk2, weapon-spk1 and the four historical bots baseline-4, baseline-disguise, baseline-weapon, baseline-lurk; plus the ungated kicker cell |
| Outcomes, greedy (704 games) | 457 wins, 61 losses, 186 time-up draws (TR-2 control 343 / 323 / 38) |
| Behaviour | spike deaths 0 (control 128); out-of-mix wins 311 of 448 (control 227); losses on tuning starts 38 of 352 (control 148) |
| Policy errors, aborted games, fallbacks | 0, 0, 0 in all 8,448 rows |
| Verdict | **REJECT**: 7 of 9 criteria met. **C1 failed** (146 wins of 256, threshold 148) and **C5 failed** (186 time-up draws, cap 71). Thresholds were not changed. TR-3 ships by Saad's documented exception, decision #300; it is never described as passed |
| Reproduce the verdict | `python -m evaluation.tr3_thresholds judge evaluation/results/TR3-CRITERIA/tr2_control_rc4.jsonl evaluation/results/TR3-EVAL/tr3_final.jsonl` |
| Raw rows | `evaluation/results/TR3-EVAL/tr3_final.jsonl` (7,744 rows), `tr3_final_kick.jsonl` (704 rows), `judge.json`, `criteria_values.json` |

Full report: [`../orchestration/reports/TR3-EVAL.md`](../orchestration/reports/TR3-EVAL.md).

## 3. Latency and cost

| Measure | Value | Source and limits |
| --- | --- | --- |
| TR-3, native, batch | mean 6.5 ms, median 5.6 ms, max 68 ms per 6-frame decision interval, **including the engine and the opponent**; 0.95 s per game of mean 1,130 frames | `TR3-EVAL.md`, "Local inference performance": 12 parallel processes, load average about 45, so an upper bound. No isolated forward-pass timing was taken |
| TR-3, native, idle | p99 0.37 ms per decision | recorded in the P02 Gate 2 report via G4-AUDIT-2 section 7; not re-run (`GDD.md`, "Known limitations") |
| Browser (Pyodide), earlier policy TR-2 | 768 decisions: median 0.4 ms, p95 2.8 ms, p99 3.0 ms, max 3.5 ms; 0 errors, 0 fallbacks | `orchestration/reports/INT-I-tech-lead.md` (2026-12-05), measured on TR-2, not TR-3 |
| Browser (Pyodide), TR-3 | **not measured** | |
| External inference API cost | **$0**: the rival makes no provider call | `CONFIGURATION.md` "Spending" |
| Local compute | training 5,111.8 s on 2 workers; evaluation on one 10-core Apple machine; not priced | `TR3-EVAL.md` |

## 4. Other evidence, and what it is not

| Evidence | What it shows | What it is not |
| --- | --- | --- |
| Same-seed replay, 120 games (`replay_check.py`): 0 mismatches; 52 training games replay to their traces | determinism of the TR-3 net and engine | not new strength evidence: it re-plays stored games |
| Evaluation A (`tools/eval/run_default_rival_suite.py`, tuning split, #312 A, #321) | regression and integrity of the shipped default rival | not independent strength evidence (`CONFIGURATION.md`) |
| Deterministic test suite (CI: 4,746 passed, 72 skipped, 49 xfailed on Python 3.11 and 3.12, `c19f500`) | rules, hidden information, fallback path, determinism | not model evaluation; most tests use scripted or stub controllers |
| Forced-fallback tests (`README.md`, seven test ids) | a failed TR-3 decision becomes one labelled `WAIT`, play continues | the fallback was never triggered in the 8,448 evaluation games (0 errors) |

## 5. Comparative human evidence: P04 (qualitative, separate from the automated evaluation)

> **Dated note, 2026-12-17 (G5-REL; the text of this section is unchanged).** P04 ran on 2026-12-14, before the SPK-DEATH
> fix (2026-12-15, dev PR #105). Its scripted opponent was `baseline-4-spk1`, which had no guard-wary correction. On 2026-12-15 Saad
> reported that the playable baseline "dies almost immediately by being pushed into spikes when fighting the guard". The P04
> record does not say whether that happened in P04, so nothing here says it affected P04's results. The playable
> Default is now a different controller (`default`, guard-wary); P04's comparison with `baseline-4-spk1` is not a measurement
> of today's Default. See [`../RELEASE_NOTES_G5.md`](../RELEASE_NOTES_G5.md) section 5.

P04 was one participant in five participant-reported matches. The scripted opponent was the spike-aware `baseline-4-spk1`, which is in Gold and is one of the TR3-EVAL opponents (section 2, `b4-spk1`), but is not Gold's default playable baseline. Per Saad, the session was on 2026-12-14 at about 01:00 ET, on the `gold-controls-panel` build plus one local, unreleased change selecting `baseline-4-spk1`; TR-3 was as released. Against `baseline-4-spk1` the player won 2 of 2; against TR-3 the player won 1 of 3. The player said the baseline could be beaten by sword throws or by running until it fell into a trap, while TR-3 "avoids all traps, and must be chased and fought to win". The player found TR-3 harder to predict and preferred to play it again ([`../orchestration/PLAYTEST-P04-COMPARATIVE.md`](../orchestration/PLAYTEST-P04-COMPARATIVE.md); [`../playtest/LOG.md`](../playtest/LOG.md) section 13).

The trap observation is consistent with TR3-EVAL, where TR-3 had **0 spike deaths in 704 greedy games** (the TR-2 control had 128) against scripted opponents (section 2). That evaluation does not show TR-3 is immune to every trap. Both P04 opponents avoid spikes: the baseline by a scripted planner rule, TR-3 by its learned policy. The player still found the scripted baseline easier to force into a trap, but the session did not record which traps or how. What the player described as distinctive about TR-3 was combat behaviour (approach and retreat, keeping up, having to be chased), not spike avoidance; that behaviour is consistent with TR-3's learned policy, but P04 by itself does not show it was learned. P04 is not part of the automated evaluation and is not statistically significant; its limits are in the record, section 6.

## 6. Not performed or unavailable

- **No held-out (H7) evaluation.** Every evaluation start is a training start; no claim about unseen starts.
- **One training seed and one checkpoint**; C1 missed by 2 wins, which one seed cannot separate from noise.
- **No external LLM evaluation** and no paid model call for G4.
- **TR-3 browser latency and online two-machine latency** not measured.
- External players (P01, P02, P03) are qualitative evidence, not evaluation trials (`playtest/LOG.md`).
