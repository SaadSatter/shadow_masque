# RC4-THROW-fix: QA-THROW-1, outcome decided by the engine survives a disconnect in the epilogue (bug-fix)

Defect: `reports/RC4-THROW-qa.md` @ 7cc6edf (gate/RC4-THROW-qa), finding QA-THROW-1, reviewed commit bde708a.
Reproduce: `uv run --all-extras pytest -q tests/test_rc4_throw_qa.py --runxfail -k winner_dropping`.
Expected: once the engine is terminal, the recorded outcome is the engine's (`m.forfeit is None`; won:A stays
won:A) even if either seat disconnects during the display-only epilogue; a disconnect then must not pause
the match or start forfeit. The epilogue stays display only (#289). Branch `fix/RC4-THROW-c1` from
`gate/RC4-THROW-qa` 7cc6edf. Targeted repair in server/match.py (and only what it needs); remove the strict
xfail marker only because the test now passes; add regression for both seats dropping and the loser dropping.
Do not weaken tests. Full suite (shards allowed, report every line). Report `reports/RC4-THROW-fix.md` (to QA).
