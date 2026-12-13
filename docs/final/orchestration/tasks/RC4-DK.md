# RC4-DK: genuine diagonal dive kick from the flip position (tech-lead; decisions #288, #289)

Branch `task/RC4-DK` from experiment/scroll `25f7f06`. Consume `reports/RC4-TRIAGE-tech-lead.md`
@ e831ad4 and decisions #288–#289 @ main, PT-DK reports and decisions #250–#255, #260.
Failing tests first. Do not touch `../sm-play-rc4` or running servers.

1. Rule (R-V10): the dive kick starts from the flip's current position (no snap back to the
   take-off cell) and travels diagonally down and forward; its movement, collision and attack
   hitbox correspond to the drawn kick. Propose the exact path/landing/hitbox numbers in the
   report BEFORE treating them as final; anything beyond what #289 states is Saad's decision.
   Keep: no dive kick from a vertical hop. Rule-map row, failing tests first.
2. Display: smooth transition from the flip pose; every intended frame shown (no skipped indices).
3. Art: new PixelLab strip (orchestrator generates it; credits approved #289). Write the art
   spec in your report: frame count, size, anchor, per-frame pose (leg extended down and
   forward), matching the existing 32 px player style. Until it lands, use the existing strip
   behind a clearly named slot so the art drops in without code change.
4. Tests: spikes, gates, walls, guards, downed opponents (protection rules), edges, cross-room.
   Keep TR-2 weights and legacy bots untouched; scratch-measure the change's effect on them.
5. Update RULE_SOURCE_MAP and docs.
Report `reports/RC4-DK-tech-lead.md` on your branch (handoff to QA; Gate 2 applies).
