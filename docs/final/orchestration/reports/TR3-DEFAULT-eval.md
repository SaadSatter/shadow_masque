---
handoff_id: HO-TR3-DEFAULT-evaluation-specialist
task_id: TR3-DEFAULT
date: 2026-12-12
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/TR3-DEFAULT-tech-lead.md@0de32d6; docs/final/orchestration/reports/TR3-DEFAULT-qa.md@fe6d197 (brief tasks/TR3-DEFAULT-eval.md@2285537)
reviewed_commit: 0de32d6
verdict: PASS-with-notes (ACCEPT WITH NOTES)
---

# TR3-DEFAULT: Gate 2 evaluation report

Scope: TR-3 becoming the shipped default rival, by documented exception (#300/#302). TR-3 did NOT pass its
evaluation (C1 146/256 vs >=148; C5 186 vs <=71, gate/TR3-EVAL f511ea5). This report says nothing to the contrary and
makes no strength claim. Local checks only: no paid call, no training, no H7/held-out run.

## Verdict
PASS-with-notes. The change selects which already-frozen policy ships; it does not alter the policy, encoder, action
interface or any frozen result. Notes N1 to N3 below.

## Checks against the brief
1. **Byte-identical TR-3, inference unchanged: yes.** `shasum -a 256 rival_weights/tr3-run-1.json` =
   `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`, equal to `sm_playtest.TR3_SHA256`.
   `git diff --name-only f3fe8e1..0de32d6` outside `tests/`: `play.py`, `server/__main__.py`, `sm_playtest.py`,
   `tools/web/build.py`, `web/__init__.py`, the Tech Lead report. Nothing under `agents/`, `pop/`, `rival_weights/`,
   `evaluation/`, `tools/rl/`; `agents/rl/tr3.py` untouched. Measured equivalence (new `tests/test_eval_tr3_default.py`):
   the shipped default controller (`modes.make_controller("ai")` after `install()`) and the frozen evaluated
   `tr3.make_tr3_rival` produce identical per-decision (input, source) traces and fallback counts against the scripted
   baseline, seeds 0-2, both seats (6 duels). No hidden information is added: the wrapper only compares `pm.errors`
   before and after `decide`, and receives the same `(obs, legal)`.
2. **TR-2 immutable and selectable: yes.** TR-2 file sha256 `254690a8...ebab` unchanged; `SM_RIVAL=tr2` and
   `--rival tr2` select it (TL tests plus QA run). Frozen results and manifests untouched (no diff under `evaluation/`
   or `docs/final/evaluation/`). Frozen-claim tests (`test_TR3_FINAL`, `test_pt4_impl_eval`, `test_eval_T22fix2_boundary`):
   `28 passed, 6 skipped`.
3. **Fallback (#315): yes.** `_surface_policy_errors` raises after the policy counts an error, so the runner records
   `source: fallback`, `fallback_reason: error`, input WAIT, once; seats log `source: fallback` and play recovers
   (QA probes plus TL forced-failure tests: `20 passed, 2 xfailed` re-run by me). Evaluation harnesses do not use
   `sm_playtest._tr3_rival`: grep shows `evaluation/tr3_act_*.py` and `tools/rl/train.py` build `tr3.make_tr3_rival`
   directly, so their figures and error accounting are unaffected. Caveat: in the shipped path, an inference error
   changes that one decision from the policy's own WAIT to the labelled fallback WAIT; behaviour equal, label honest.
4. **Determinism: yes.** Same seed + same controller twice gives identical traces (`test_default_is_deterministic_run_to_run`;
   QA's `test_guard_changes_nothing_without_errors`). No time or global-random use added in the diff.
5. **Wording: yes.** Docs diff on the branch is only the Tech Lead report; grep of added lines shows no claim that TR-3
   passed (the report states the exception). I did not review README or docs that are unchanged by the branch.

Leak findings: none found. Probed: diff of observation, mask and rival code (none changed), wrapper inputs, and that
no evaluation or held-out path imports `sm_playtest`.
Baseline fairness: unchanged, not in scope (baseline remains a menu mode and `--rival baseline`).
Reward and training method: unchanged, not in scope; no training run.
Checkpoint reproducibility: the TR-3 hash check is the same pin; a mismatch raises `WeightsError` in build and load
(QA test). Not re-trained.
Train / held-out separation: no change; `tools/rl/` untouched, H7 not run (#312 C Hold).
Evaluation validity and confounds: no new comparative evidence produced. My duels are 10-19 decision plumbing checks
against one scripted baseline, one arena start; they are not strength evidence. Failing figures stand as reported at f511ea5.
Local inference performance: not measured (not in brief; inference path unchanged). My 7 tests finish in 0.67 s total.
Replay and fallback: replay path unchanged; fallback labelled as above, one execution per failure.
Training-run readiness: not applicable to this task.

## Notes (none block)
- N1 (carried F1 from QA, #316): one failure writes two log lines, so counters of log entries
  (`play.py:413-414`, `server/__main__.py:67-68`, `server/match.py:442`) read 2 per failure. Display counts only. Fix is
  FB-COUNT-c1 (#317), out of scope. Until it lands, any user-facing "fallbacks" figure from these paths overstates by 2x.
- N2: hosted `--rival tr2` page omits `sm_playtest.py` and ignores `SM_RIVAL` (QA N2). Not browser-tested here either.
- N3: process-wide `install()` rebinding means a test or program importing `web`/`play`/`server` changes the pin for the
  process. Design consequence of the frozen-hash constraint, handled by the `tr2_rival` fixture.
- Not checked: browser build, full-suite re-run (QA ran it: `4651 passed, 72 skipped, 49 xfailed`), real-latency timing.

## Files
New: `tests/test_eval_tr3_default.py` (7 tests, `7 passed`). No production file edited.
