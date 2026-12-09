# RC4-THROW-fix2-qa: QA re-check of QA-THROW-FIX-1 repair (qa; corrective cycle 2)

Verify `fix/RC4-THROW-c2` @ 98274fd (code ecc2b2a; from f5be954). Read first `reports/RC4-THROW-fix2.md`
@ 98274fd and QA-THROW-FIX-1 in `reports/RC4-THROW-fix-qa.md` @ f5be954. Branch `gate/RC4-THROW-fix2-qa`.
Check: codeless lobby usable after a double drop in the epilogue; engine result recorded once and unchanged;
the lazy reset in join() cannot discard a live or reconnectable match (one seat connected, reconnect with a
held token, rematch pending, coded rooms, room reaper); QA-THROW-1 behaviour kept; only server/match.py changed;
nothing weakened. Full suite on the clean committed tree, every shard line. Second and final QA–Bug Fix cycle on
this line: if REJECT, the orchestrator escalates to Saad. Report `reports/RC4-THROW-fix2-qa.md`.
