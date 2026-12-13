---
handoff_id: HO-G4-RC-eval
task_id: G4-RC
date: 2026-12-13 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/G4-RC-tech-lead.md@40f5560; docs/final/orchestration/tasks/G4-RC-eval.md@c3e5391; SAAD-TEXTS-2026-12-13.md@c3e5391 (#325)
source_branch: gate/G4-RC-eval
reviewed_commit: 40f5560
verdict: PASS-with-notes
student_decision_required: no
---

# G4-RC Gate 2 evaluation: report

Verdict: **PASS-with-notes.** TR-3 did not pass its frozen evaluation (REJECT; C1 146/256 against 148; C5 186 against a cap of 71); it ships by Saad's documented exception (#300, #302). Nothing here says otherwise. No paid call, training, H7 or full suite was run. Nothing merged, deployed or tagged.

## Checks

### 1. Driver and test (brief item 1): PASS
- `tools/eval/run_default_rival_suite.py` calls `sm_playtest.install()` and `modes.make_controller("ai")`, stamps the TR-3 hash and version, patches `evaluation.controllers.make_shipped_policy` inside a context manager and restores it in `finally`. It returns 2 and prints an error if the arguments contain `heldout`. It edits no default: `git diff 967f9d9 40f5560 -- evaluation docs/final/evaluation pop agents` shows only added files (the 14 TR3-EVAL result files); no modified or deleted path.
- `uv run --frozen pytest -q tests/test_eval_default_rival_driver.py`: `4 passed, 2 warnings`. Tests cover the M seat by hash, harness default untouched and restored (legacy 80e4a110 again after the run), a small plan recording TR-3, and refusal of held-out.
- **Re-run, once, local, $0** (`--split tuning --configs MvS,SvM --trials 3`, fresh seed key in the scratchpad, output outside the repo), clean tree at 40f5560: **72 rows, 0 aborted, 0 harness errors, 0 errors; M seat `ppo-tr3-7723bcee` x72; fallbacks 0, policy errors 0; terminations won:A 21, won:B 21, draw:time_up 30; scenario `success` 3 of 72.** All 72 trace directories replayed with `--replay`: 72 replayed, 0 mismatches (0 non-zero exits). This matches the Tech Lead's 374d911 figures exactly, including per-scenario splits, although my seed key is a new one (the original key is outside the repository). The run took 28 s.

### 2. Evaluation A labelling (brief item 2): PASS, one note
- Both runs are labelled "regression and integrity evidence, not independent evidence of TR-3's strength" (tech-lead report section 2; `CONFIGURATION.md` row 43), and tuning scenarios are named as those TR-3 was selected on.
- The as-specified run is disclosed as the legacy ppo-run-1 (80e4a110, encoder-invalid; `as-specified.log` carries the encoder warning; CONFIGURATION cites `evaluation/controllers.py:140-141`).
- The disclosure block is present (provider, tokens and cost N/A; legacy LLM path not claimed current; no H7 result; C1 and C5 failures stated).
- Note N1: "72 rows, not 138" appears only in the tech-lead report ("each start applies to one configuration"; open item 5 asks the orchestrator to correct the planning arithmetic). The explanation is one clause. The count itself is confirmed by my re-run. The orchestrator should correct the plan record.
- Note N2: the `success` count (20 of 72 legacy, 3 of 72 TR-3) is a development-scenario task metric, not a TR-3 criterion. The drop from 20 to 3 should not be read as strength either way, and the report rightly draws no conclusion. It is also not a regression against the frozen thresholds.

### 3. TR3-EVAL files and history (brief item 3): PASS
- All 15 files of f511ea5 (`TR3-EVAL.md` plus 14 under `evaluation/results/TR3-EVAL/`) have identical blob ids at 40f5560 (loop over `git diff-tree` of f511ea5, 0 differences).
- `TR3-EVAL.md` at f511ea5 states verdict REJECT, C1 146 (threshold 148), C5 186 (cap 71); the TR-3 section of the RC report repeats the same figures.
- `git diff 967f9d9 40f5560` over `evaluation/` and `docs/final/evaluation/`: additions only (the 14 TR3-EVAL files); `git diff --stat f511ea5 40f5560` over both paths is empty. No threshold, frozen result or historical result changed. I did not diff `pop/` or `agents/` beyond the empty result above.

### 4. Signed T4 sentence against f511ea5 (brief item 4): PASS, one note
Signed text (`SAAD-TEXTS-2026-12-13.md`, #325): "compared with TR-2 under the same frozen development evaluation, it achieved a higher win rate, more wins against weapon-specialist opponents, fewer spike deaths, and fewer guard-sweep loops ... despite the increase in time-up draws." Figures from `TR3-EVAL.md` (greedy, TR-3 against the TR-2 control):

| Claim | TR-3 | TR-2 control | Source | Holds |
| --- | --- | --- | --- | --- |
| Higher win rate | C1 146 of 256 (0.570); all 704 games 457 wins | 116 of 256 (0.453); 343 | C1 row, line 98 | yes |
| More wins against weapon specialists | 54 of 64 vs spk4, 42 vs spk2 | 27, 25 | C4 | yes |
| Fewer spike deaths | 0 of 704 (sampled 178 of 7,040) | 128 (sampled 1,530) | C3 | yes |
| Fewer guard-sweep loops | 4 greedy, 26 sampled (learner-attributed) | 12, 124 | C9 | yes |
| Increase in time-up draws | 186 of 704 | 36 | C5 | yes, and stated as a failure |

- Note N3: C1's Wilson interval for TR-3 (0.509 to 0.629) does not exclude the control's upper bound (0.514), as the report itself says. "Higher win rate" is a point-estimate statement and is accurate as such; the sentence makes no significance claim. The guard-sweep claim is learner-attributed loops only; the report also lists any-cause counts (12 greedy, 112 sampled).
- Note N4: the RC tree still carries the earlier proposed wording in the packet draft (`drafts/G4-SAAD-REVIEW-PACKET.md` 6.3a and `G4-DRAFTS-r3-tech-lead.md`, "improved win rate, sword combat, spike avoidance and guard interactions"). `SAAD-TEXTS-2026-12-13.md` is on main only. The orchestrator's #325 record says the packet is to be recorded as fully signed; the drafts at 40f5560 predate that. The signed sentence differs from the draft (it adds weapon-specialist wins, drops "sword combat" and "guard interactions", adds the time-up statement), so the packet text needs updating to the signed wording before use. I did not edit it (out of my permitted paths; Saad's text).

## Not covered
- Held-out, H7 and sampled-arm behaviour were not run. Training reproducibility, observation boundary and baseline fairness were not re-reviewed: the brief names no change to those, and `pop/`, `agents/`, `evaluation/` and weights are unchanged by the diff above.
- I did not re-verify the web build, browser smoke or forced-failure results (QA's scope).
- The drafts-r3 merge changed `.github/workflows/ci.yml` and tooling; no AI-boundary file.

## Defects for the Bug Fix Agent
None.

## Files
`docs/final/orchestration/reports/G4-RC-eval.md` on `gate/G4-RC-eval` (from 40f5560). My re-run output is in the scratchpad, not in git.
