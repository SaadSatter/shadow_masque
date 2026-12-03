# H7-INC2: H7 containment count (requirements-auditor, read-only; #203 item 1)

Authorised by Saad (#203), restricted to this exact audit purpose. Consume `reports/H7-INC-audit.md@fb8675a` (branch `audit/H7-INC`). Branch `audit/H7-INC2` from fb8675a.
1. **Write the script first and commit it** (`docs/final/orchestration/reports/h7inc2/contain.py`) before running it. It loads H7 start identifiers in memory only and prints only aggregates: per target file, the number of matches of each identifier *kind* (cell, pair, seed, digest prefix), never values.
2. Targets: `proposals/E1-revised.md@f05a7ab`, `reports/E1-P-eval.md@f05a7ab`, every file in `docs/final/orchestration/tasks/` on main, every ML/Tech Lead/Bug Fix report, proposal and backlog on main, `experiment/scroll`, and the worker branches named in STATUS.md since 2026-12-02 (E1-I, M3-F, M4-T, D1-cP, M2, M3, M4).
3. Distinguish meaningful matches (a full identifier in an identifier context) from incidental numeric coincidences (small integers, line numbers), by rule stated in the script, and report counts in both classes.
4. Never print, quote or commit any H7 configuration, coordinate, seed or digest. No games, no `run_h7`, no edit to H7, its manifest, ledger or seal `aa2c0dd`.
Verdict: CONFINED (retain H7; draft the incident-and-resolution record) or CONTAMINATION (list files and counts only; stop). Report `reports/H7-INC2-audit.md` (v2 header).
