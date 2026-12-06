---
handoff_id: HO-PT-1R-eval
task_id: PT-1R
date: 2026-12-06
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/PT-1R-qa.md@b718f6a (gate/PT-1R-qa)
source_branch: gate/PT-1R-eval
source_commit: b718f6a (tests and this report are on the branch head)
reviewed_commit: b718f6a (code under review: f97ef3b)
verdict: ACCEPT WITH NOTES
scope: Gate 2 for the 11x3 display-only human viewport (#240-#244): AI path isolation, display-path leakage, disguise signal classification, clamping asymmetry, disclosure
next_action: orchestrator Gate 3; Saad to read the notes (clamping one-way pairs, 2 px edge sliver, human-vs-AI 5 vs 4 columns)
student_decision_required: no
---

# PT-1R: evaluation-specialist report (Gate 2)

Status: done. Verdict: ACCEPT WITH NOTES. No leak reproduced, the held-out set is untouched and unreachable from training, the AI path is byte-identical. Targeted tests only. I did not open `evaluation/heldout/**`.

## Work completed
Read the QA report, `pop/display_view.py`, the play and web wiring diff and the RL_POLICY disclosure. Wrote `tests/test_eval_pt1r_gate.py` (9 tests) and probed the display path with seeded random play and scripted baselines. Reconciled the clamping counts by recomputing both populations.

## Paths
`tests/test_eval_pt1r_gate.py` (new) and this report. Scratch probes are outside git.

## Acceptance criteria to evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | AI observation, encoder, legal actions byte-identical with the human view on/off | yes | `test_ai_path_is_byte_identical_with_the_human_view_on_or_off` (seeds 1-3, two scripted baselines, 420 frames, both seats): per decision the sha of `observe()`, the legal tuple, `Encoder.encode` features, `macro_mask` and the chosen action, plus frames, are equal. `test_display_never_changes_what_the_rng_or_duel_does`: RNG state and observation equal after 300 frames. `git diff --name-only b3f84ac b718f6a` touches nothing under `agents/`, `tools/rl/`, `evaluation/`, or `pop/` `versus.py`, `window.py`, `observation.py`, `seats.py`, `runner.py`, `interface.py`. |
| 2 | H7 unaffected (no human seat) | yes | No AI-side module imports `pop.display_view` or `render` (`test_no_ai_side_module_imports_the_human_display_or_the_renderer`); the only users are `web/bridge.py`, `play.py`, `render/`. H7 has no human seat so the display function is never called. Held-out files and the seal are not in the diff. |
| 3 | Display path leaks nothing beyond 11x3, no disguise identity, trap ownership or seed | yes | "Leak findings" below. |
| 4 | Every disguise-related signal classified | yes | Table below. |
| 5 | Clamping counts reconciled, authoritative figure | yes | Below. |
| 6 | RL_POLICY disclosure confirmed | yes, one suggestion | Below. |
| 7 | Held-out never opened | yes | Not read. `test_training_code_never_names_the_heldout_set` scans `tools/rl` (only prose "H7" in a docstring, `completion.py:17`; no path or import). |

## Tests run
```
uv run --extra play --extra online --extra train pytest -q -p no:cacheprovider tests/test_eval_pt1r_gate.py tests/test_pt1r_viewport.py tests/test_qa_pt1r_gate.py
74 passed in 1.77s
```
Nine of these are mine. The full suite was not run (targeted only). QA's 153-passed, 2-xfailed line is theirs.

Leak findings: none found. Probed:
(a) AI path isolation, as above.
(b) For every figure in the AI observation there is a display record at the same world cell with identical kind, posture, stance, armed, facing, motion effect and frames. 7,709 comparisons over 6 seeds in a scratch probe (0 differences), and the committed test repeats it over 3 seeds x 900 frames. The display therefore masks exactly as the audited `observe()`.
(c) The display figure key set is exactly the eight `FIGURE_KEYS`; no `disguised` or identity field; `kind` is `guard` for a disguised rival.
(d) The other seat's rigs never appear in `my_traps` (display reads `seat in kinds`; QA tested too).
(e) The display dict carries only `me.disguised`, own suspicion and own traps; QA showed the wire sends the clipped draw list and the AI-shaped `seat_view` only.
(f) Inclusion is the same rule for a guard and a disguised rival (`test_a_guard_and_a_disguised_rival_are_included_by_the_same_rule`: shown at 4 and 5 columns, not 6, disguised or not).
(g) Wire draw list for a fabricated figure at col -2, 11 and 12: empty; at col -1: a 2 px sliver (finding 2).

## Disguise-signal classification (#244)
| # | Signal | Class | Basis |
| --- | --- | --- | --- |
| 1 | Idle disguised rival vs idle guard: identical record | no signal | key sets and values equal |
| 2 | Guards patrol and engage; a still disguised rival does not | legitimate clue | observable behaviour; now readable one column further (5 vs 4) |
| 3 | Unmasked moves of a disguised rival: jump, hop, climb, run (suspicious by rule R-V19/R-V24), and `hanging` / `falling` postures, drawn with rival clips on guard strips | legitimate clue, pre-existing | Same record in `observe()` (0 differences); a guard never does these; by design they raise suspicion. Not new in PT-1R |
| 4 | Non-suspicious moves outside the guard repertoire (dive_kick, kneel, bump) masked to `motion: None` | masked by rule R-V18/R-V25 | Display reuses `GUARD_MOTIONS` and `suspicious_rise`. Seen in random play |
| 5 | Masked move starting one column off screen and ending on screen (18 of about 9,300 sampled frames): figure is included because its true `to` is in the viewport, but the record has `motion None` | clue, minor, reported | Inclusion reads the unmasked `to` (`display_view.py`, `_on_screen(view, r.kid.cell, m["to"])` before the mask). The figure is drawn at its off-screen start and clipped; at col -1 this leaves a 2 px sliver at the left edge (`src [30,0,2,32]`, x 0, w 2), at col 11 and beyond nothing. A guard stepping in is included the same way, so presence is no disguise tell; the difference is that the disguised rival then appears at its end cell without a pose |
| 6 | Arc drawn along the whole path from an off-screen start (unmasked moves) | legitimate | Picture edge clips it; replaces the removed PT-1 extrapolation |
| 7 | `knocked_down` / `dead` postures | no signal | same strings as guards, or duel over |
| 8 | Human sees 11 columns and figures to 5 columns; the AI sees 10 and 4 | disclosed asymmetry, not leakage | RL_POLICY, R-V48; human-vs-AI is not pooled |

Unintended information leakage: none reproduced.

## Clamping asymmetry (#244): reconciliation
Both counts are correct for different populations. I recomputed each (`test_clamping_counts_reconcile_the_two_published_figures`).
| Population | Cells | A sees B (ordered) | One-way (A sees B, B not A) | Either sees (ordered) |
| --- | --- | --- | --- | --- |
| All grid cells incl. walls (QA) | 180 | 5,760 | 1,140 | 6,900 |
| Non-wall cells (Tech Lead) | 168 | 5,196 | 916 | 6,112 |

QA's 6,900 is "either sees", a union count, and the TL's 5,196 is "A sees B"; they also differ by the 12 wall cells. The one-way figure is the same quantity on both populations (1,140 incl. walls, 916 excl.).

**Authoritative figure for gameplay: 916 one-way of 5,196 ordered A-sees-B pairs (17.6%) on the 30 x 6 arena, non-wall cells**, since a rival cannot stand in a wall. Away from the clamp (both gx 5..24, same row) there is no asymmetry (QA's test). Nothing was redesigned (#244). Remaining asymmetry: near world edges and across rows one rival can see the other and not the reverse. It is a property of a camera that follows the own rival, nothing beyond the 11x3 viewport is shown, and no information about disguise or traps is involved. 744 of QA's 1,140 involve an edge cell; I did not recompute that split.

## Baseline, training, checkpoint, held-out, validity, performance
Baseline fairness: unaffected. Scripted baseline decisions are identical with the view on or off; the human view is not an input to it. Human-versus-baseline games are asymmetric (5 vs 4 columns), like human-versus-TR-2.
Reward and training method: not in scope; no file under `tools/rl/` or `agents/` changed.
Checkpoint reproducibility: not in scope; weights and `summary.json` unchanged.
Train / held-out separation: unchanged. `tools/rl` names no held-out path and imports no `evaluation` module (new source-scan test); held-out files are not in the diff and I never opened them.
Evaluation validity and confounds: no comparative run made. New confound to record: any human-vs-AI session now has the human seeing one column more than the policy, and figures one column farther (5 vs 4). Such sessions are playtest evidence only, not strength evidence.
Local inference performance: not measured and not affected (inference path and 6-frame cadence untouched; the display view is built per frame on the human path in render/web code only). Estimated, not measured.
Replay and fallback: no change. `display_observation` does not touch the duel or RNG (tested), so replays are unaffected and fallback labelling is untouched. Not re-run end to end.
Training-run readiness: not affected by PT-1R (no AI-path change); this is not a training task.

## RL_POLICY disclosure
`docs/final/RL_POLICY.md` line 65 is accurate against the code: window 10 x 3, figures within `RIVAL_SIGHT_COLS, RIVAL_SIGHT_ROWS = 4, 1`; human 11 x 3; not pooled with mutual-sight or H7 results. Suggestion, not required: state "figures one column farther (5 vs 4)" and add one sentence that human-versus-human viewports are clamped at world edges (R-V48 O1, 916 of 5,196). `docs/final/**` is outside my write path, so I changed nothing.

## Findings
1. [minor, reported] 916 one-way ordered pairs from edge and row clamping. No change.
2. [minor] Masked off-screen-start move: inclusion tests the unmasked `to`, and a 2 px sliver can show at col -1. Request to the Tech Lead only if Saad wants it removed: apply the mask before the inclusion test.
3. [note] Human-vs-AI is asymmetric (5 vs 4 columns); documented, not pooled.
4. [note] Not verified: entry and exit flights in a real browser (QA's gap). I tested at the draw-list level only.

## Known limitations
Targeted tests only. The brief's "masked disguised-jump": a disguised jump is not masked (it raises suspicion by rule); the masked cases are non-suspicious moves such as dive_kick and bump. I did not enumerate every masked move.

## Unresolved findings
Findings 1 and 2.

## Requested next action
Orchestrator: Gate 3 on this branch (code f97ef3b, QA b718f6a); show Saad findings 1 to 3.

## Student decision required
None.
