Throwaway read-only analysis scripts for TR3-FT-PROPOSAL (no engine, no game played, no training).

- a2.py: per-opponent training diagnostics from `log.jsonl` of tr3-run-1 (`by_opponent`), early and late windows.
- a6.py: the same for baseline-lurk-spk1 in blocks of 172 updates, plus the critic value loss over the first updates.
- a3.py: TR-3 and TR-2 evaluation rows (`tr3_final.jsonl` from gate/TR3-EVAL f511ea5; `tr2_control_rc4.jsonl`): time-ups, sighted flag, lurk cells.
- a4.py: TR-3's own KICK attempts and knockdowns per opponent cell.

Inputs were copied to a scratch folder (`tr3.jsonl`, `tr2.jsonl`); edit the `S` and `R` paths to rerun.
