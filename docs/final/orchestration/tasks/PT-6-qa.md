# PT-6-impl-qa — Gate 1 on PT-6 integrated candidate (QA)
Candidate: int/PT-6-on-scroll @ 706c125 (code d00e271; merge f6d20e6). Consume: reports/INT-PT6-merge-tech-lead.md @ 706c125 and reports/PT-6-impl-tech-lead.md @ 83e8821 (incl. r2). Decisions #258–#260, #264.1, #266 D4, #267, #268, #270, #271.
Verify independently:
- Spike rule: grounded rival on spike dies by every route (run, step, careful step, climb, landing, push incl. guard hit, any hearts), sprung or not; airborne survives; guards immune and spring spikes; downed body not pushed; legal-but-lethal moves stay executable for human and TR-2 seats; spawn legality.
- PT-4 and PT-5 behaviour survive (run their QA/eval files).
- Byte-identity of agents/baseline.py, agents/macros.py, agents/versus_baseline.py, agents/rl/**, TR-2 weights vs 9b551c8 — check yourself (#271 "independently verify").
- The 26 history skips: assertions/bars byte-unchanged; reasons present; run tests/run_pre_pt6_history.py. 26 pending counterparts are xfail, never counted as passes.
- Bot resolution: unknown names fail; *-spk1 instantiates the spike-aware class; identity in artifacts; spk1 bots differ from historical only in the spike assumption (review the diff of agents/spike_aware.py).
- Every changed existing assertion is D4-kind or a direct contradiction; documented.
- Hidden info: no new observation key, legal-action change or leak.
- One full suite on clean tree; report passed/skipped/xfailed/excluded/failed separately.
Commit reports/PT-6-impl-qa.md on gate/PT-6-impl-qa with consumed line; push.
