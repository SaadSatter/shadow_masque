---
handoff_id: HO-TR3-ACT-ml-agent
task_id: TR3-ACT
date: 2026-12-09 ET
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR3-ACT.md@03fd736 (main); DECISIONS-2026-11-28.md rows 289, 290-RC4, 291@03fd736; TR3-D6-r2 report and freeze aa745eb (read from git objects)
source_branch: ml/TR3-ACT
source_commit: 4d997f3 (code and tests; the lazy-import fix and this report are the commits after it)
reviewed_commit: n/a
verdict: n/a
scope: THROW and KICK macros, TR-3 encoder/mask/loader, kicking-opponent hook and mix proposal, rebuild list for the TR-3 freeze
next_action: QA Gate 1; Evaluation Specialist Gate 2 (action vocabulary and encoder change); Saad confirms the mix numbers
student_decision_required: yes (opponent share, see section 4)
---

# TR3-ACT: ml-agent report

Status: partial by design. Items 1, 2 and the hook of 3 are built and tested; the kicking bot itself does not exist yet (`task/TR3-KICKBOT` is still at `d312a56`), so item 3 is a named hook plus a proposal; item 4 is a list. No training, no optimiser step, no H6/H7, `evaluation/heldout/**` not opened, no `--live`, `agents/rl/weights/**` untouched, `../sm-play-rc4`, `../sm-play-rc5` and servers untouched. I read the TR-3 sections of `RC4-THROW-eval.md`@6ac22f3 and `RC4-DK-eval.md`@a0806b3 (macro gap: TR-2 never emits THROW or KICK, 0 of 1,794 KICK-legal decisions; the kicker is needed as training-only opponent; max kick reach from take-off 4 standing / 5 running, which is why `KICK_REACH = 4`; throw band 3 to 6). I did not read their other sections or use their data.

## 1. Work completed

Everything is new and in one module, `agents/rl/tr3.py`, with `tests/test_TR3_ACT_vocab.py` (27 tests, written first and seen failing on the missing module, then passing).

- **Vocabulary.** `MACRO_SLOTS_TR3` = the TR-2 nine slots in the same order (RIG_TRAP stays slot 8, always masked, #191) + `THROW` (9) + `KICK` (10). Appending keeps every TR-2 index. `VOCAB_TR2` / `VOCAB_TR3` descriptors (slots, n_features, encoder, mask, controller) are the one thing a trainer or evaluator has to switch.
- **Legality, engine legal list only.** THROW is maskable iff `"THROW"` is in the legal list (engine: standing, drawn sword, R-V08) and the observation says armed. KICK is maskable iff `"KICK"` is in the legal list (engine: only in the air frames of a jump, R-V10), or the seat is standing and idle, `JUMP_<dir>` is legal, and a live figure is in its row within 4 columns with no wall between. TR-2's mask is the prefix, unchanged.
- **Expansion, same inputs a human sends.** THROW: optional single turn (`LEFT`/`RIGHT`, as STRIKE does) toward the nearest same-row figure, then `THROW`; fails `not_legal` if unarmed. KICK: `JUMP_<toward target>` (a flip, R-V22) then `KICK` at the first decision whose legal list contains it. A macro is chosen every 4 decisions but the kick window is about 2, so KICK has to be the whole move (jump then kick); measured in the real engine, flip at decision 1, `KICK` at decision 3 (frame 12), macro done, repeating, 0 substituted inputs, 0 failures (`test_every_kick_macro_ends_done_not_failed`). It never sends `KICK` unless that decision's legal list has it (asserted over the log). It never sends a direction mid-hop (R-V22 hop-then-point). A vertical hop never lists `KICK` (`test_a_hop_never_lists_kick`, engine).
- **Encoder (`EncoderTR3`).** The 251 TR-2 features unchanged and in place (test: prefix equal to the TR-2 encoder's output), then `last_macro_THROW`, `last_macro_KICK` (and the old `last_macro_none` flag is cleared when the last macro was a new one, otherwise it would say "none"), then 10 features from the seat's own observation and legal list: own flip phase (motion frame/frames while `flipped`/`jumped`), flipping, kicking, `KICK` legal, `THROW` legal, and for the nearest live figure same-row, signed distance ahead (/4), kick zone (1..4 columns, no wall), throw zone (3..6 ahead, no wall), wall between. Sword held = existing `me_armed`. 263 features. A test shows fields a seat may not see (minutes_left, seed, task, outcome) change nothing. The 4-column figure range (R-V43) means the throw zone is effectively 3..4.
- **Loading, versioned.** `load_net_tr3` (hash mandatory; sizes 263 / ... / 11 and the 11-name list must match), `PolicyMacroTR3`, `make_tr3_rival`, `Tr3MacroController` (stock controller driving `Tr3Executor`, which subclasses `MacroExecutor`, so every TR-2 macro runs the stock code). Cross-refusal is tested both ways: the TR-2 `load_net` refuses a TR-3 file; `load_net_tr3` refuses the locked TR-2 weights. A bias-only TR-3 net plays an engine episode with 0 policy errors and a real `KICK`.
- **TR-2 untouched.** `agents/rl/encoder.py`, `policy.py`, `sampling.py`, `agents/macros.py`, `tools/rl/env.py`, `train.py`, `ppo.py` are pinned by SHA-256 in the test (all equal to `d312a56`); the locked weights `254690a8...` load through the old loader (test); no existing file was edited.

## 2. Paths
- `agents/rl/tr3.py` (new, 4d997f3)
- `tests/test_TR3_ACT_vocab.py` (new)
- this report

## 3. Acceptance criteria to evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | THROW and KICK macros: legality from the engine's legal list only, KICK only mid-flip, never from a vertical hop, same inputs as a human, masking | Yes | `macro_mask_tr3`, `Tr3Executor`; tests `test_throw_is_masked...`, `test_kick_is_legal_mid_flip...`, `test_kick_is_launchable...`, `test_kick_macro_flips_then_presses_kick_only_when_the_engine_lists_it`, `test_a_hop_never_lists_kick`, `test_throw_macro_sends_the_engine_throw_once_a_sword_is_drawn` |
| 2 | Encoder features from the seat's own observation, versioned; TR-2 byte-identical and loads | Yes | `EncoderTR3`, `FEATURE_NAMES_TR3`, `load_net_tr3`; `test_tr2_files_are_byte_identical[*]`, `test_tr2_vocabulary_and_locked_weights_still_load`, `test_encoder_*` |
| 3 | Kicking opponent as a training-only pool member, proportion and why | Partly | bot not built yet: `KICK_OPPONENT_KIND = "baseline-kick-v1"`, `resolve_kick_opponent()` raises `KickOpponentMissing` naming TR3-KICKBOT until the import inside it points at the real factory (the module path `agents.kick_baseline` is a guess to be replaced); proposal in section 4 |
| 4 | Exact list of what the freeze, D6 command, criteria protocol and manifest need rebuilt | Yes | section 5 |

## 4. Opponent pool proposal (Saad confirms; nothing run)

D6 mix today: baseline-4-spk1 20, baseline-disguise-spk1 15, baseline-weapon-spk4 20, baseline-lurk-spk1 20, snapshot 25.

Proposed TR-3 mix (`TR3_MIX_PROPOSAL`): **baseline-4-spk1 15, baseline-disguise-spk1 10, baseline-weapon-spk4 15, baseline-lurk-spk1 15, baseline-kick-v1 20, snapshot 25.** The four old scripted shares are scaled by 55/75 and rounded; the snapshot share stays 25 so the self-play rule and snapshot schedule are unchanged. Why 20: the kicker has to be met often enough (about one episode in five, about 25 per 100 scripted episodes) for the learner to see and learn to answer a dive kick (a knockdown for 10 frames, no heart lost, R-V10) and to be a worthwhile target for its own kicks; equal to the largest single scripted share, not more, so the existing four still shape stealth, disguise and sword play. Alternatives: 10 (lower disturbance of the TR-2 behaviours, slower learning of kicks) or 15. With the empty-pool rule of #284 the early updates would draw the kicker at 26.7 %. Training only; never in H7, never a test opponent (the criteria protocol would need its own out-of-sample kicker or a held-in cell, decision for Evaluation). Not done: the bot's own mix entry in `tools/rl/env.SPECIALIST_KINDS`/`make_opponent` and in `train.validate_sampling` (listed below).

Risks I can see, not tested. (a) Reward gives no credit for a knockdown (no heart lost), so KICK is learned only through later hearts or a win; a shaping term would be a methodology change and is not proposed here. (b) TR-3 cannot warm-start from TR-2: the input and output layers change width; from scratch means a different initial draw and no like-for-like against TR-2's learning curve. (c) The exposed-throw penalty: a thrown sword leaves the seat unarmed, the retrieval macro (FOLLOW with fetch) is the weapon bot's only recovery logic, and the learned seat's recovery is whatever its 8 old macros do; unexamined.

## 5. What the TR-3 freeze (aa745eb), D6 command, criteria and manifest need rebuilt

`aa745eb` is the freeze of the TR-3 wiring on experiment/scroll@25f7f06 (engine `25f7f06`). `d312a56` (the TR3-ACT base) has the RC4 rules in `pop/versus.py` and `pop/display_view.py` (git diff `aa745eb..d312a56` over `pop`: those two files) and does not contain the D6 wiring (`train_tr3.py`, `snapshot_gate.py`, `tr3_criteria.py`, `tr3_thresholds.py`, the control file are absent there). So a new freeze has to be a descendant that has both, then:

1. **Engine.** `FINAL_ENGINE = "25f7f06"` in `evaluation/tr3_criteria.py` and the `pop/*` hashes in the manifest change (RC4 rules; #289 requires re-evaluating the AI under the revised rules before TR-3). The **TR-2 control (7,744 games, `tr2_control.jsonl`, sha `683f1e12...`) is stale and must be re-run on the new engine** with the same protocol; its sha and row count go back into the manifest.
2. **Trainer wiring (the real work; new code, not yet written, needs a brief).** `tools/rl/env.py` (`TrainPolicy` and `play_episode` use `agents.rl.encoder.Encoder/macro_mask/MACRO_SLOTS/N_FEATURES` and `MacroController`) and `tools/rl/train.py` (`sizes = (N_FEATURES,)+hidden+(len(MACRO_SLOTS),)`, `ppo.init_params`, snapshot weights export `macros: list(MACRO_SLOTS)` in `ppo.py` line 157, the zero-feature empty-episode array shape, final-check/in-run evaluation through `PolicyMacro`) must take a `Vocab` (`VOCAB_TR3`); suggested place `tools/rl/train_tr3.py` with a TR3 config field (`vocab="tr3"`), default TR-2 so the TR-2 draws stay golden. Snapshot opponents (`make_opponent` kind `snapshot`) must rebuild a `PolicyMacroTR3` + `Tr3MacroController` for TR-3 nets, and `snapshot_gate.check_snapshot` probe inputs (width 251, 9 slots, masks with RIG_TRAP never legal) must use 263 and 11 slots with THROW/KICK in the probe masks. `ppo.py` itself already takes sizes; its `macros` export line reads `MACRO_SLOTS` and needs the vocab's slots (this is a change to a TR-2-pinned file: add a parameter with the old default).
3. **Pinned files and tests.** My test pins `env.py`, `train.py`, `ppo.py` to `d312a56`; those pins and the existing `test_lurk_spk1_bot.py`, `test_pt7_p2_guard_hearts.py` and `test_TR3_D6_wiring.py` approved-hash pins (env.py `b2114e22...`, train.py `14a26c15...`) all change with item 2 and must be re-pinned in the same bug-fix/wiring task. `agents/rl/**` hashes in the manifest gain `tr3.py`.
4. **Opponent entry.** Add the kicker to `env.SPECIALIST_KINDS`/`make_opponent` (lazy import, like the lurk bot), to `train.validate_sampling` kinds and the log counters (`opponent_redistributed` accounting, mix keys), and to `tr3_criteria.OPPONENTS` as a labelled stratum (in-sample for training; the protocol's old four in-sample cells and eleven total become twelve cells if a kicker cell is added: game budget 704 per cell, 8,448 per policy, the manifest `game_counts` and the Evaluation Specialist's thresholds, C7 realised-mix check 20/15/20/20/25 becomes the new mix, and the early-updates redistribution percentages).
5. **Evaluator loaders.** `evaluation/tr2_eval.py` `load_checkpoint` uses `load_net` (TR-2 only) and `_Probe(PolicyMacro)` uses the TR-2 encoder: for a TR-3 checkpoint it needs `load_net_tr3` and a TR3 probe; `tr3_criteria run --weights W --sha H` needs a vocabulary switch, TR-2 control still through the old path. Criteria that count macro shares (C-series) must know the two new slot names; the thresholds file is unchanged in numbers unless Evaluation decides otherwise.
6. **D6 command.** Same hyperparameters and flags except: the mix string (section 4), a vocabulary flag if added, output dir (new name, e.g. `scroll-run-5`, never `scroll-run-4` if that dir exists), `sizes` become 263-64-64-11 (the "Artifact" line in the run proposal: `sm-ppo-mlp-1`, 251-64-64-9 changes), snapshots 11 wide, expected wall time and update count must be re-estimated (the RC4 engine and the longer macros change throughput), the FREEZE_SHA, a fresh Saad approval of the exact command and mix (#290's approval named aa745eb and the old command, and #289 already withdrew it). The preflight tests list changes to the new files.
7. **Manifest and freeze.** Regenerate `PROTOCOL_MANIFEST.json` (and `.sha256`) after items 1 to 5: code hashes of `agents/`, `evaluation/`, `pop/`, `tests/`, `tools_rl`, `start_distribution`; `engine_commit`; control block; `game_counts`; opponents block. New QA (Gate 1) and Evaluation (Gate 2) on the new freeze, since the observation/action contract (CQ-1) and encoder changed.

## 6. Tests run
Targeted, on committed 4d997f3:
```
uv run --frozen --all-extras pytest -q tests/test_TR3_ACT_vocab.py
27 passed in 1.18s
```
Full suite, once, on the clean committed tree (4d997f3, before this report was committed):
```
uv run --frozen --all-extras pytest -q -rfs      (on 4d997f3, clean tree apart from nothing)
3 failed, 4399 passed, 71 skipped, 49 xfailed, 10 warnings in 1012.21s (0:16:52)
FAILED tests/test_pt3_c1_qa.py::test_no_dynamic_import_in_ai_side_code_today
FAILED tests/test_pt7_p2_guard_hearts.py::test_tr2_locked_pipeline_is_byte_identical_to_the_base
FAILED tests/test_pt_dk_qa.py::test_dk3_no_controller_macro_or_baseline_can_emit_kick
```
After that run I changed `agents/rl/tr3.py` (replaced `importlib.import_module` by a plain lazy import) to clear the first failure, and re-ran only the affected files on the committed fix (see the commit after 4d997f3):
```
uv run --frozen --all-extras pytest -q tests/test_TR3_ACT_vocab.py tests/test_pt3_c1_qa.py tests/test_pt_dk_qa.py tests/test_pt7_p2_guard_hearts.py
2 failed, 85 passed, 3 xfailed in 4.96s
```
So the full suite was NOT re-run after the fix; its last full result is 3 failed, one of which is now fixed, two remain by design (section 7).

## 7. Findings
- [major, expected consequence of #291, needs approved edits] `tests/test_pt_dk_qa.py::test_dk3_no_controller_macro_or_baseline_can_emit_kick` asserts the string `KICK` appears in no file under `agents/`. TR-3's whole purpose (#291) puts it in `agents/rl/tr3.py`. Reproduce: `pytest tests/test_pt_dk_qa.py::test_dk3_no_controller_macro_or_baseline_can_emit_kick`. Proposed edit (not made, existing test, needs Saad/orchestrator approval): scan `agents/` except `agents/rl/tr3.py`, keep `"KICK" not in MACROS` (still true; `agents/macros.py` is untouched).
- [major, same cause] `tests/test_pt7_p2_guard_hearts.py::test_tr2_locked_pipeline_is_byte_identical_to_the_base` requires an empty `git diff BASE HEAD` over `agents/rl`; the new file is the diff. Proposed edit: exclude `agents/rl/tr3.py` and `tests/` from that diff (the TR-2 files in it stay byte-identical, which `tests/test_TR3_ACT_vocab.py::test_tr2_files_are_byte_identical` pins independently).
- [fixed] `test_pt3_c1_qa.py::test_no_dynamic_import_in_ai_side_code_today` failed on my first version (`importlib.import_module`); now a plain lazy import.
- I did not edit any existing test.

Observations (not defects): KICK's mask depends on a visible same-row figure within 4 columns, which is a launch precondition I added, not engine legality (the engine would allow a jump anywhere); the policy may therefore never "kick at nothing". Standing-kick reach (#291: unanswered, current #290-RC4 rule stands) is honoured only in that I do not special-case it: the kick is whatever the engine does from the flip position the macro produces. Kick timing is fixed at the first legal decision (the kickbot's early/mid/late presses are not modelled; a `delay` parameter is a possible extension, speculative).

## 8. Known limitations
- No learning-based validation of any of this; the net used in tests is a hand-built bias vector. No claim about whether a trained policy will use or benefit from THROW/KICK.
- KICK opponent not integrated (hook only). The import `agents.kick_baseline.make_kick_baseline` in `resolve_kick_opponent` is my guess and must be corrected by whoever integrates TR3-KICKBOT.
- Not run on a scrolling multi-room start set; tests use arena room 2 row 0.
- THROW has no sensible-use gating beyond the engine's legal list (the scripted bot's range/hp/recoverability rules are not applied); the policy has to learn them, or a later brief can add gates.

## 9. Unresolved findings
The two test-pin failures in section 7 (edits proposed, need approval).

## 10. Requested next action
QA: Gate 1 on `ml/TR3-ACT` (read `agents/rl/tr3.py`, `tests/test_TR3_ACT_vocab.py`; check the byte-identity pins and the hidden-information claim). Evaluation Specialist: Gate 2 (action vocabulary and encoder change), including whether a kicker out-of-sample cell is needed. Orchestrator: a wiring brief for section 5 item 2 once KICKBOT lands and Saad has confirmed the mix.

## 11. Student decision required
Saad: the kicker's share (proposal 20 of 100; alternatives 10 or 15) and whether the other four scripted shares scale proportionally as proposed. Not answered here.
