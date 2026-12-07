# PT-6-impl — lethal spikes (engine) + PT-6b spike-aware bots (Tech Lead)

Decisions: #258, #259, #260, #262, #264.1, #264.2, #264.6, #266 D4, #267, #268 (Option C).
Plan: reports/PT-47-INV-tech-lead.md @ fe0a1d9 (PT-6 rows); reports/PT-6b-TR2-impact.md on ml/PT-6b-TR2-impact @ 990af17 (Option C design).
QA input: gate/PT-6-qa @ 0294fd1 (tests/test_pt6_spikes_qa.py).
Base: gate/PT-5-impl-eval @ 254aab7 (PT-5 must precede PT-6; both touch Rival._enter). Branch: task/PT-6-impl. PT-4 is separate (PR #72); do not include it.

Engine (duel only, pop/versus.py; single-player R-C13 and frozen tests untouched):
- Any grounded rival on a spike cell dies (`died:spikes`), by any route (run, step, careful step, climb, landing, push incl. guard hits, regardless of hearts), sprung or not. Airborne passage survives. Guards are immune and spring spikes. A downed (protected) body is not pushed (#259).
- Legal but dangerous moves onto spikes stay legal, executable and lethal for humans and AI alike (#267).
- Spawn legality: no start may place a rival on a spike cell (evaluation/e1_variants.py rules_ok); test it.
- RULE_SOURCE_MAP rows, placeholder ids `R-V-PT6*`.

PT-6b, Option C (#268):
- New files only: spike-aware planner subclasses (e.g. SpikeAwareFieldView / executor) and separately named, versioned spike-aware scripted bots (e.g. `baseline-4-spk1`, weapon/disguise equivalents). Behaviour change limited to the obsolete spike assumption (careful step/climb onto spikes predicted dead). No strategic improvements.
- Weapon bot correction approved in #266 D1b (stop striking a protected downed body) belongs to PT-7, not here.
- Do NOT edit agents/baseline.py, agents/macros.py, agents/versus_baseline.py or anything under agents/rl/** (locked; #268). Historical bots stay byte-identical and keep their names.
- Correct the language-model player's spike instructions (agents/model_player.py:40 region) to the revised rule; record old text in the report. No --live calls.
- Add a TR-2 planner-identity test: for identical inputs, TR-2's FieldView/plan_path outputs equal the historical planner's.
- Register the new bot names where controllers are selected; historical names unchanged.

Tests (each changed assertion documented old→new):
- Bring tests/test_pt6_spikes_qa.py from 0294fd1; un-xfail the impaled test; change the pins that contradict #258/#259 (listed in PT-47-INV §5.3).
- B7 fixtures: skip lethal cells in the enumeration (#266 D4). B1 VERSUS_REPIN re-pin with history (pop/versus.py only). B2/B3 digests regenerated with old values kept; B4 evidence replay skipped as pre-PT; B6 fixture enlargements (#266 D4).
- `test_baseline.py::test_planner_never_runs_onto_spikes`: under Option C the historical planner is unchanged, so leave it as is; add the spike-aware assertions in a new test.
- B5 competence tests of historical bots: do not lower thresholds. Report which still fail and why; they go to Saad (#266 D4).
- Full suite once (`uv run --all-extras pytest -q`); real line.
No retraining, no H7, no --live. Commit reports/PT-6-impl-tech-lead.md with consumed lines; push.
