# PT-7-p1-prep — PT-7 part 1 implementation brief + affected-test inventory (Tech Lead, planning only)
Decisions #248, #250, #251, #254, #259, #264.1/.4/.6, #266 D1b, #267, #268, #270–#272.
Part 1 scope (from PT-47-INV §1): (a) no damage/push/re-knockdown on a downed body incl. lunge, thrown sword, guard hits; (b) uniform 25% disarm roll `rng.randrange(4)==0` per applied kick/sweep knockdown of a drawn rival, order cancel → roll → drop_sword → counter (replaces R-V10 guaranteed dive-kick disarm); (d) counter-disarm fix; (e) protection window documented as 9 contact frames; plus #266 D1b weapon-bot correction as a new versioned spike-aware bot (historical weapon bot unchanged, #268). Guards (part 2) excluded.
Base: int/PT-6-on-scroll @ 706c125, read-only. No engine edits. Scratch variants only, uncommitted.
Produce: final brief text for implementation, files/rows, new tests, affected-test inventory on this base (direct contradictions vs D4-kind vs competence; per #270 historical-bot tests become history skips), ML/eval implications, effort, remaining decisions for Saad.
Commit reports/PT-7-p1-prep-tech-lead.md on task/PT-7-p1-prep with consumed line; push.
