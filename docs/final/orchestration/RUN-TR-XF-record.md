# TR-XF run record (orchestrator, session cb3e2471, 2026-12-04; authorised #210)

- Code: eval/TR-XF 5ad4b04, clean detached worktree ../sm-xf-5ad4b04. Checkpoint SHA-256 a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45 (re-hashed on file, checked at load). Output (outside git): ../sm-xp-runs/TR-XF-5ad4b04; driver log ../sm-xp-runs/TR-XF-5ad4b04.driver.log; driver <scratchpad>/trxf_drive.sh (gate, fresh slice, then run+verify under one 600 s process-group deadline).
- Start 2026-12-04T19:58:13Z (load 4.7). Gate passed; slice projection 387 s (wall) / 325 s. run+verify exit 0, elapsed 432 s, end 20:06:18Z. Cap not hit. No retry.
- Replay: passed, 849 of 3,000 rows replayed (verify wall 287 s), macOS-26.5.2-arm64, Python 3.13.5 only. F3: "Outcomes of non-replayed rows were not independently re-derived; only replay-set rows had result, reason, status and fallback counts checked."
- Hashes: rows.jsonl c6763584…1784; report.json 69f328e3…58c4; replay-full.json 97164b74…179d.
- Aborts 0 in every arm (E1 readings coincide).
- Criterion (a), post-hoc, seat-equal: p04f G 1.0 / S1 0.859 / S05 1.0; p11l 1.0 / 0.594 / 0.875; V7-1 0.5 / 0.203 (pass) / 0.297; V7-5 0.5 / 0.078 (pass) / 0.359. Starts passing S1 2, S05 0; need 3 of 4: NOT MET for both arms (S1 primary).
- Criterion (b): S1 newly failing p07f, p08l, p10l of 35; S05 V7-3, p07f of 35.
- Cost: collateral win rate greedy 0.986, S1 0.959, S05 0.970. Sampled losses: all starts 38 (S1) and 25 (S05); collateral only 30 and 19 (QA d757a3d). V7-6 excluded from (b): greedy lost its single seat-B game (E5).
- Interpretation review (QA recompute, Evaluation Specialist) not yet run.
