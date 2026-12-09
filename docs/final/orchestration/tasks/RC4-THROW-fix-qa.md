# RC4-THROW-fix-qa: QA re-check of QA-THROW-1 repair (qa; corrective cycle 1)

Verify `fix/RC4-THROW-c1` @ 461ee94 (code 2913a94; from gate/RC4-THROW-qa 7cc6edf). Read first:
`reports/RC4-THROW-fix.md` @ 461ee94 and your finding QA-THROW-1 in `reports/RC4-THROW-qa.md` @ 7cc6edf.
Branch `gate/RC4-THROW-fix-qa`. Check: engine outcome final once terminal for winner/loser/both drops
during the epilogue; no pause, deadline or forfeit; mid-play disconnects (non-terminal) still pause and
forfeit exactly as before; rematch and reconnect paths after the epilogue; only server/match.py changed;
xfail removal justified; nothing weakened. Full suite on the CLEAN committed tree (implementer ran shards
on a dirty tree only); shards allowed, report every line. Report `reports/RC4-THROW-fix-qa.md`.
