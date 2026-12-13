# RC4-THROW-qa: Gate 1 on throw release 4, drawing fix and post-terminal epilogue (qa; #289, #290)

Verify `task/RC4-THROW-r1` @ bde708a (base 25f7f06; 8c0d253, 876d9a1, 139fe5a = interrupted-run WIP
preserved by the orchestrator, then f9da388, a323cbd, bde708a). Read first: `reports/RC4-THROW-tech-lead.md`
@ 8c0d253, `reports/RC4-THROW-r1-tech-lead.md` @ bde708a, #289–#290 verbatim in `PLAYTEST-RC4-2026-12-08.md` @ main.
Branch `gate/RC4-THROW-qa`. Review the WIP commit 139fe5a as carefully as the rest.
1. THROW_RELEASE = 4 and strip index = engine frame: blade leaves on the forward swing (index 4).
2. Epilogue is display only: outcome, hearts, trace hashes, `observe()` and legal actions unchanged;
   no new key reaches a seat's AI observation or the wire seat_view during play (death_age, epilogue,
   impacts, died_at). Online server: no extra information sent beyond the seat's own view.
3. Visible impact, heart loss, death pose in sync; victory overlay only after the death animation,
   in play.py, web and server. Short and cross-room, fatal and non-fatal; spikes, gates, walls, guards,
   downed opponents; simultaneous deaths; time-up draws.
4. Every changed existing test directly contradicts #289/#290; nothing weakened (pt4 throw ticks,
   end-of-match waits, VERSUS_REPIN). Note: RC4-DK-r1 also edits pop/versus.py; a combined re-pin
   will be needed at integration — flag, do not resolve.
5. TR-2 weights hash 254690a8… and legacy bots unchanged in code; measure (scratch) how release 4
   changes spk1–spk4 and TR-2 throw behaviour (the implementer did not).
6. Full suite on a clean tree, real line(s); sharding allowed if every shard line is reported.
Report `reports/RC4-THROW-qa.md` on your branch (handoff to Gate 2).
