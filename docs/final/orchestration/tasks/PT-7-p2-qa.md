# PT-7-p2-qa — Gate 1 on guard combat (QA)
Consume: reports/PT-7-p2-impl-tech-lead.md on task/PT-7-p2-impl @ ee01878 (code 569169c). Decisions #254, #264.3/.5, #278, #281.
Verify independently, with your own tests:
- 2 hearts; standing hit: 1 heart, turn, push one cell if free, 12 invulnerable frames; blocked push still costs the heart; last heart downs; knockdown (sweep/kick) also turns; downed guard never hit or pushed again; non-disarmable; rig and loose-floor falls still down; spike immunity and springing unchanged; guard pushes onto spikes kill rivals.
- #281: no repetitive attack loops after recovery (measure across dev starts with spk bots and TR-2); blocked patrol return (adopts current cell; no teleport, no infinite retries); repeated displacement; rear attacks; trap-induced knockdowns.
- Hearts never leak: observations, rendering/frontends, LLM prompt, traces, Guard.snapshot, online server messages.
- Locked pipeline byte-identical to 8babd41.
- Changed assertions: 3 direct contradictions (incl. test_pt4_impl_qa — sign off or reject under #264.6) and 12 D4-kind re-pins with history. The one failure test_no_engine_files_changed_by_r2 is the known INT-76-fix item — confirm that is its only cause.
- Full suite once with uv on a clean tree; counts separated.
Commit reports/PT-7-p2-qa.md on gate/PT-7-p2-qa with consumed line; push.
