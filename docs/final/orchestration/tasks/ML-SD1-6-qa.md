# ML-SD1-6 Gate 1 (qa; #208 item 5)

Consume `reports/ML-SD1-6-ml-agent.md@a3a9dc0` (branch `ml/ML-SD1-6`, PR #45). Branch `gate/ML-SD1-6-qa` from a3a9dc0. Verify independently:
1. Equivalence: with provenance on vs off, identical RNG streams/draw order, opponent sampling, log rows, updates and `weights.json` bytes; sealed default behaviour unchanged; no existing test edited (diff vs d0c6b86).
2. The two design points: `play_episode` now always returns `trace_sha256` and `seat_decisions` (any consumer affected? eval/E1/M3 paths?); `provenance` as a plain class attribute on `TrainConfig` (default on? toggled per instance? surprising for a frozen config?).
3. Replayability (#208): with your own bounded non-learning harness (different seed and settings from the worker's), ≥10 of 10 logged games, including snapshot games, replay to the logged trace hash via `python -m tools.rl.replay`; tamper probes (edited snapshot, edited games row, missing snapshot) are detected.
4. Overhead and storage figures reproduce roughly; state the projected storage for a 5,100 s run.
No training, no H7. Targeted tests; the worker's full suite line is its report. Report `reports/ML-SD1-6-qa.md` (v2 header).
