# RC4-THROW-r1: throw release 4 with drawing fix, post-terminal display (tech-lead; #289, #290)

Continue `task/RC4-THROW` from 8c0d253. Consume `reports/RC4-THROW-tech-lead.md` @ 8c0d253, the RC4-THROW brief, and #289–#290 @ main.
1. Rule (R-V08): THROW_RELEASE 3 → 4. Drawing fix: throw strip index = engine frame, so the
   blade leaves on the forward swing (index 4). Show the drawn sequence per tick as evidence.
2. Post-terminal render (start 8 ticks, long enough for flight, impact and full death animation);
   gameplay frozen; no change to outcome, hearts, trace hashes or what seats observe during play.
3. Arm swing, release, visible impact, heart loss and death pose synchronised; victory overlay
   only after the death animation completes. Online and local play.py.
4. Tests: short and cross-room, fatal and non-fatal; spikes, gates, walls, guards, downed opponents.
   Failing tests first; rule-map row and docs. Do not weaken tests; list each existing test changed
   and the approved rule it contradicts. Preserve TR-2 weights and legacy bots.
5. Clean full suite (real line). Do not touch the dive kick (RC4-DK) or ../sm-play-rc4.
Report `reports/RC4-THROW-r1-tech-lead.md` on the branch.
