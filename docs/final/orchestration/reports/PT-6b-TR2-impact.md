---
handoff_id: HO-PT-6b-TR2-impact-ml-agent
task_id: PT-6b-TR2-impact
date: 2026-12-07 ET
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-6b-TR2-impact.md@631b235; reports/PT-47-INV-tech-lead.md@fe0a1d9 (section 4 finding 1, section 7 D1)
source_branch: ml/PT-6b-TR2-impact
source_commit: 254aab7 (base; read-only analysis, no production or test change)
reviewed_commit: n/a
verdict: n/a
scope: how a shared planner fix (careful step onto spikes predicted dead) would change TR-2 action selection, legal mask and execution; design options under #267
next_action: orchestrator takes sections 3 and 4 to Saad before any PT-6b implementation
student_decision_required: yes (choice of option A/B/C/D in section 3; recommendation in section 4)
---

# PT-6b-TR2-impact: ml-agent report

Status: done. Read-only. Nothing run beyond reading code (no tests, no training, no H7, no `--live`, `evaluation/heldout/**` not opened). Line numbers are at 254aab7. Nothing here is measured; statements about behaviour come from reading the code.

## 1. Where TR-2's chosen action flows through FieldView/_enter

Chain: `agents/modes.py:122` builds `MacroController(PolicyMacro, ...)`. The controller owns a `MacroExecutor` (`agents/macros.py:782`). Each decision, `MacroExecutor.step` -> `_context` builds `FieldView(obs, ...)` (`macros.py:352`) -> `_expand` -> `_go` (`macros.py:507-512`) -> `plan_path` (`macros.py:102`; `view.predict` at 117; a result of `"dead"` is skipped at 119) -> `FieldView._enter` (`macros.py:189`) -> `RoomView._enter` (`agents/baseline.py:162-168`). The spike line is `baseline.py:164`: `if t == SPIKES and how in ("run", "jump"): return DEAD, 0`. A careful step (`how == "step"`, `baseline.py:143-145`) and a climb (`baseline.py:105`) are predicted safe.

(a) Policy action selection: **not affected.** `PolicyMacro.choose` (`agents/rl/policy.py:134-144`) encodes features with `Encoder.features` and picks a macro slot with `net.act(x, mask)`. The encoder imports only `MACROS, RESERVED` from `agents.macros` (`agents/rl/encoder.py:24`); it never builds a `RoomView`/`FieldView` or calls `predict`. TR-2 has no primitive-input output: it chooses one of 9 macro slots (WAIT, SEARCH, BLEND, CLIMB, FOLLOW, STRIKE, FLEE, DISGUISE, RIG_TRAP). One indirect channel: the encoder reads the last macro's status (`last_running/last_done/last_failed`, `encoder.py:60`), so a macro that now fails `unreachable` would change an input feature on later decisions.

(b) Legal-action list / mask: **not affected.** The seat's legal list is posture based (`pop/versus.py:741-760`, `LEGAL_BY_POSTURE`, stance and sword state); it reads no tile or planner. The policy mask `macro_mask` (`encoder.py:212-226`) depends only on `legal` being non-empty, live figures, `me["disguised"]` and downed figures; no tile, spike or planner input.

(c) Expansion of a chosen macro into per-frame inputs: **affected.** This is the only point. Macros that call `_go` (`macros.py:546, 563, 573, 595, 628, 633, 637, 684, 732`: DISGUISE, FOLLOW, STRIKE, FLEE, CLIMB, SEARCH/BLEND fallbacks) pick their next primitive from `plan_path` over `FieldView.predict`. `_valid` (`macros.py:332-349`) only re-checks the primitive against the seat's legal list. BLEND's main walk does not use the planner (`macros.py:744-750`): it steps only if the cell ahead is in `WALKABLE = "_tPr"` (`macros.py:48`), which already excludes spikes.

The same `FieldView`/`MacroExecutor` also serves every scripted baseline (`versus_baseline.py:220`, `disguise_baseline.py:42,131`, `weapon_baseline.py:61,201`, `lurk_baseline.py:46`) and the training environment (`tools/rl/env.py:158, 267`), so TR-2 and its training opponents share the planner. `RoomView` is also used directly, without `FieldView`, by the original `BaselinePlayer` (`baseline.py:269`).

## 2. If careful-step-onto-spikes is predicted `dead`

Historical fact: the planner already treats a run or jump onto spikes as dead (`baseline.py:164`, and `baseline.py:122-123` for the run-up of a run-jump), so TR-2's expansion already never plans those. A careful step is the one move that today is planned as safe. Also: with the PT-6 engine rule and the unchanged planner, TR-2 would plan a careful step onto spikes and die. That follows from the engine change, not from the planner fix.

| Layer | Change for TR-2 under the shared fix |
| --- | --- |
| (a) selection | None. No planner input to the encoder or the net. Indirect only: the `last_failed` feature after a macro that now fails. |
| (b) legal list / mask | None. Neither reads tiles or the planner. No macro is removed or masked; all slots stay as `macro_mask` gives them. |
| (c) expansion | `plan_path` no longer returns any path whose step or climb lands on a spike cell. If an alternative route exists the chosen path changes (usually longer: different primitives and frame timing, so different trajectories). If the only route crosses spikes by careful step, `_go` returns `None` and the macro fails (`unreachable` for DISGUISE/FOLLOW/STRIKE at `macros.py:548,564,597`; `cornered` for FLEE at 638; `no_climb` for CLIMB at 687), where today it would step across. |

Would any legal movement onto spikes become un-executable for TR-2? In the engine and the legal list: no. STEP_LEFT/STEP_RIGHT stay in `legal_actions`, and the engine still executes and kills. In the macro layer: yes. The executor would never emit a step or climb onto a spike cell chosen by `_go`, the same way it never emits a run or jump onto one today. TR-2 cannot request that primitive itself (it chooses macros), so the effect is one more refusal inside expansion. Whether that counts as the "hardcoded spike avoidance / AI-specific movement restriction" that #264.2 and #267 forbid for TR-2 is Saad's reading; my reading is that it would, for step and climb, because it restricts TR-2's execution even though it is not in the policy or the mask. No macro is removed from the options in any case.

Also material: the weights were trained against this expansion layer. Any change to expansion changes the environment the policy was trained in, so TR-2's behaviour changes without retraining (PT-47-INV D1 option (b)).

## 3. Design options that satisfy #267

Common requirement: baselines and the LLM prompt (`agents/model_player.py:39-48`, which says a careful step never triggers spikes) are updated; TR-2 gets no restriction; spike moves stay executable and lethal.

Byte pins (`tests/test_t44_baseline_weapon.py:40-45`, `test_t43_baseline_disguise.py:38`, `test_t44_qa.py:25`, `test_t44c1_qa.py:30`): `agents/baseline.py`, `agents/macros.py`, `agents/versus_baseline.py`, `agents/disguise_baseline.py` are hash-pinned; `pop/versus.py`, `agents/macros.py`, `agents/baseline.py` are also git-compared against base commits. Any edit to those files trips the pins by design. (`pop/versus.py` changes anyway for PT-5/6/7.)

| Option | What | Files touched | Byte-pin impact | TR-2 behaviour change |
| --- | --- | --- | --- | --- |
| A. Edit the predictor in place | Change `baseline.py:164` to include `step` and `climb` | `agents/baseline.py` | Trips the `baseline.py` pins (hash and git base) and the baseline trace pins; changes the historical baselines | **Yes**: TR-2 expansion changes (section 2c). Conflicts with #264.2/#267. |
| B. Planner flag in the shared classes, default historical | A class attribute (for example `spike_step_lethal = False`) read in `RoomView._enter`; `FieldView`/`MacroExecutor` pass it on; new revised baseline names set it True; TR-2 (`modes.py:122`, `policy.py`) and the old baselines keep False | `agents/baseline.py`, `agents/macros.py`, the factories of the new baseline names, `agents/model_player.py` prompt | Trips the `baseline.py` and `macros.py` pins (a small edit); re-pin needed. Old baseline traces unchanged while the default stays False | **None** with the default off (checkable by a TR-2 trace-equality test). |
| C. Subclass in new files, pinned files untouched | New module (for example `agents/spike_aware.py`): `SpikeAwareFieldView(FieldView)` overriding `_enter` (step and climb onto spikes dead), `SpikeAwareExecutor(MacroExecutor)` overriding `_context` to build it; new revised baseline classes and factories use that executor; `model_player.py` prompt edited (not pinned, not TR-2) | new files, `model_player.py`, registration of the revised baseline names (`agents/modes.py` or the factory list) | **None** on the four pinned agent files. The `pop/versus.py` pin is a separate PT-5/6/7 matter. | **None**: TR-2 and the historical baselines keep importing the untouched classes. |
| D. Do not update baselines | Leave the planner | none | none | None, but the scripted opponent keeps stepping onto spikes and dying (PT-47-INV reports 240 of 480 games on its scratch variant; that figure is the Tech Lead's, not mine); contradicts the request in #262/#267 to update the baselines. |

Common to B and C: old names keep the historical planner so "preserve the historical baselines" (#262) holds. Whether the existing baseline mode ids keep the historical planner (new ids added) or switch to the revised planner is a visible decision for Saad. TR-2's weights and the encoder are untouched by every option. If revised baselines later become training opponents, that is a separate methodology question (opponent mix), outside this task.

## 4. Recommendation

Option C: subclass in new modules, no edit to any pinned file, the revised planner used only by new named scripted baselines, the LLM prompt corrected. TR-2 expansion stays byte-identical, provable by the existing trace pins plus one new test that runs TR-2 on fixed seeds and compares input traces. Spike moves stay legal, executable and lethal in the engine for every seat. No historical hash is re-pinned. It meets #262, #264.2 and #267 without any TR-2 restriction. B is the fallback if Saad prefers a single flag, at the cost of re-pinning `baseline.py` and `macros.py` (the PT-47-INV D1(a) recommendation). A is incompatible with #267.

Whichever option: TR-2's outcomes will still change under the PT-6 engine rule, because its unchanged expansion will plan careful steps onto spikes and die. That is the intended effect to re-measure under the same bar (#262) and needs no code change. If Saad instead wants TR-2 to stop planning those steps, that is a TR-2 expansion change (A, or B with the flag on for TR-2). I would implement it only after his explicit approval, stating that the weights then face a different expansion than they were trained on.

Implementation was not started. Before any of it: failing tests first (the revised planner never plans a step or climb onto spikes; the default planner is unchanged; TR-2 trace equality), per AGENTS.md.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Where TR-2 flows through FieldView/_enter, (a)(b)(c) | Yes | section 1 |
| 2 | What changes under (a)/(b)/(c); executable? masked? | Yes | section 2 |
| 3 | Design options with files, pin impact, TR-2 change | Yes | section 3 |
| 4 | Recommendation | Yes | section 4 |

## Tests run
None. Read-only analysis; no suite run because no file other than this report changed.

## Findings
No defects. Unverified: that `macros.py` and `baseline.py` are the only agent files reading the spike tile (grep of `SPIKES`/`spike` found `macros.py:30,212` and `baseline.py:35,122,164,181`). I did not run the executor to confirm the failure reasons in section 2; they come from reading the `_fail` call sites.

## Known limitations
No measurement of how often TR-2 plans a careful step onto spikes. No look at `evaluation/heldout/**`.

## Unresolved findings
None.

## Requested next action
Orchestrator: take the option choice (C recommended, B fallback) and the mode-id question to Saad before PT-6b implementation.

## Student decision required
Which option (A, B, C or D) for the shared planner, and whether the existing baseline mode ids keep the historical planner while revised baselines get new names.
