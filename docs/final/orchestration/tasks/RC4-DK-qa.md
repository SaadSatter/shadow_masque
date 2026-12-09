# RC4-DK-qa: Gate 1 on the diagonal dive kick (qa; #289, #290)

Verify `task/RC4-DK-r1` @ e1c061e (base 25f7f06; chain 5740b2c, de95c7c, 14e4f2a, baf6211, d8a4edc, e1c061e).
Read first: `reports/RC4-DK-tech-lead.md` @ 14e4f2a, `reports/RC4-DK-r1-tech-lead.md` @ e1c061e,
#289–#290 verbatim in `PLAYTEST-RC4-2026-12-08.md` @ main. Branch `gate/RC4-DK-qa`.
1. Code matches #290.1: start nearest the visible flip, land +1 not past the flip landing, reach
   max 4 standing / 5 running, hit only the cell beyond landing, no kick from a vertical hop.
2. Independent tests: spikes (landing on spikes fatal; flying over not), gates, walls, guards
   (implementer did not test a guard in the hit cell), downed/protected opponents, room edges and
   world edge, both facings.
3. Existing-test edits: each directly contradicts #290 and nothing is weakened (t44 re-pins,
   pt6 spikes, t41 seed 0→1 with the implementer's evidence that it is not a camera regression —
   reproduce that evidence yourself). Confirm the 3 "environment" failures pass on a clean tree.
4. Observation and wire schema unchanged; TR-2 weights hash 254690a8… and legacy bots untouched.
5. Display: one strip frame per kick tick, no snap back, rotation unwinds; old strip in the
   DIVE_KICK_STRIP slot (new art pending, not your scope).
6. Full suite on a clean tree; report the real line.
Report `reports/RC4-DK-qa.md` on your branch (handoff to Gate 2).
