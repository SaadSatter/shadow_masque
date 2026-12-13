---
handoff_id: HO-G4-RC-qa
task_id: G4-RC
date: 2026-12-13 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/G4-RC-qa.md@c3e5391; docs/final/orchestration/reports/G4-RC-tech-lead.md@40f5560458d39ff0df79757ac909297f604deac9
source_branch: gate/G4-RC-qa
source_commit: 40f5560458d39ff0df79757ac909297f604deac9
reviewed_commit: 40f5560458d39ff0df79757ac909297f604deac9
verdict: ACCEPT WITH NOTES
scope: Gate 1 release verification of release/G4-RC (#325); no new tests, no production edits
next_action: orchestrator decides on notes N1 to N3 before Gate 3; no blocker found
student_decision_required: no
---

# G4-RC: QA report (Gate 1)

Status: done. No blocker and no major finding. Three minor/documentary notes. Nothing merged, deployed, pushed to the official repository or tagged. No tests were added (the brief asks for verification only).

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | One clean full suite at 40f5560, fresh worktree, `--extra online --extra train --extra play` | Met | Detached worktree at 40f5560, fresh `.venv`: `uv run --frozen --extra online --extra train --extra play pytest -q -p no:cacheprovider -rf` -> `4745 passed, 72 skipped, 49 xfailed, 13 warnings in 1093.78s (0:18:13)`. 0 failed. (TL's 374d911 run: 4718 passed; the +27 are the drafts-r3 tests, consistent.) No other full run was started. |
| 2a | Each listed branch's commits present | Met | `git merge-base --is-ancestor` true for 0de32d6 fe6d197 7914c82 740d365 938f5c7 7fe0c05 70ed1e2 0d6ef45 cd8f3c6 f9fc812 32aaec0 500e9d0 f511ea5 43ca738 374d911 |
| 2b | `git diff --name-only 374d911 40f5560` matches the report | Met | Non-evidence list (23 files) is identical to the report's list (sorted diff empty). |
| 2c | No `pop/ agents/ server/ web/ evaluation/` or weights change since 374d911 | Met | `git diff --name-only 374d911 40f5560` filtered to those paths and `rival_weights/`: empty. |
| 2d | Weight hashes | Met | `rival_weights/tr3-run-1.json` 7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab; `agents/rl/weights/ppo-scroll-run-3.json` 254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab |
| 3a | Web build hash | Met | `python3 tools/web/build.py` on 40f5560: build `140aa513`, `weights_sha256` 7723bcee..., `game.zip` c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67, manifest 8b66ca08.... `--rival tr2`: game.zip 5d62aed9... , manifest 30025cde... (both as recorded in RELEASE_ALIGNMENT). Rebuilt default again: same hash. Hash equal, so browser smoke not re-run (per brief). |
| 3b | Forced TR-3 failure = 1 `failed_decisions` in server trace | Met | `tests/test_qa_FB_COUNT_c1.py` + `tests/test_p02_tr3_build.py -k "failed_decisions or tr2 or seat_rival"`: 5 passed (includes `test_f1_server_trace_failed_decisions_is_one_and_log_keeps_both`: trace `failed_decisions`==1, 2 raw fallback entries). These also ran inside the full suite. |
| 3c | `SM_RIVAL=tr2` selection | Met | `SM_RIVAL=tr2 python -c "import sm_playtest; print(sm_playtest.install())"` -> `tr2`; default (unset) -> tr3; test `test_tr2_selected_by_sm_rival_is_byte_identical` passes. An empty-string `SM_RIVAL` raises `WeightsError: unknown rival ''` (fail-closed; expected). |
| 4 | Docs consistency (factual) | Met with notes | See below. |
| 5 | Release identity | Met | RELEASE_ALIGNMENT (build 140aa513 / tr2 9e5bdf8b, weights and game.zip hashes) matches my rebuilds; `pages.yml` builds `python3 tools/web/build.py` on Python 3.12 (default TR-3); README names the same TR-3 hash and `SM_RIVAL=tr2`. No mismatch beyond what the TL listed (a file cannot name its own commit; merge to `main` is the deploy). |

### Item 4 detail
- TR-3 REJECT, C1 146/256 vs 148, C5 186 vs 71, exception #300/#302 present in README, GDD, RL_POLICY and CONFIGURATION. Numbers match `evaluation/results/TR3-EVAL/judge.json` (c1_min_wins 148, c1_n 256, c5_max_time_up 71) and `reports/TR3-EVAL.md` section 2 (146, 186; control 116 and 36). 7 of 9 numbered criteria is correct (C1 and C5 fail).
- No doc says TR-3 "passed" its evaluation. Only the signed T4 text says "passed seven of nine criteria" (see N3).
- `failed_decisions` appears in README, GDD, RL_POLICY, CONFIGURATION, ONLINE_PLAY. Process-wide rival documented (ONLINE_PLAY, CONFIGURATION, GAME_MODES; README only briefly).
- `[depends on` markers: none in README, docs/final (outside orchestration) or agent-config.json. The only remaining string is the sweep command inside `RELEASE_ALIGNMENT.md:39`, which is a grep recipe, not a marker.
- Signed T1, T2, T3 paragraphs: every paragraph of `SAAD-TEXTS-2026-12-12.md` T1 to T3 (read from main c3e5391) is a verbatim substring of `drafts/G4-SAAD-REVIEW-PACKET.md`; T1 and T2 also in the two official drafts. No factual inconsistency found in them.

## Findings (none blocker or major)
**N1 (minor, reproduced, documentary)** `docs/final/orchestration/drafts/G4-SAAD-REVIEW-PACKET.md:3,13,458-500`: the packet at 40f5560 still says T4 is NOT signed and carries the old T4 sentence ("improvements in combat and environmental interactions") plus the PROPOSED sentence in 6.3a. Saad's signed replacement (`SAAD-TEXTS-2026-12-13.md`, #325, on main a73a6d3 only) is not in the branch: `grep -c "higher win rate, more wins"` finds 0 hits, and the signed text is absent from the file (python substring check false). Cause: drafts-r3 43ca738 predates #325. Expected vs actual: signed T4 present in the packet; actual: stale. I did not edit it (signed text). Orchestrator should apply or fold #325 before release. Note the signed sentence itself is consistent with the evidence (weapon cells 54 vs 27 and 42 vs 25, spike deaths 0 vs 128, loops 4 vs 12, time-ups 186 vs 36).
**N2 (minor, reproduced, wording)** README.md:58, GDD.md:39, RL_POLICY.md:11 and :22, CONFIGURATION.md:58, GAME_MODES.md:21, `agent-config.json:26` call TR-2 "the immutable policy fallback" ("TR-2 (fallback)"; README:92 "fallback TR-2"). Decision #322 item 11 wording is "selectable alternative, not the failure fallback; WAIT is the failure fallback". The taxonomy rows do separate them (row 3 WAIT/no-input fallback; row 5 "Rollback if TR-3 must be withdrawn", row 4 "no quiet switch to ... TR-2") so no document claims TR-2 is substituted at failure; this is a label that can mislead a reader. Not changed.
**N3 (cosmetic)** The signed T4 sentence "TR-3 passed seven of nine criteria" is Saad's text; it means criteria passed, and every doc outside it never says TR-3 passed. Flagged only so nobody quotes it out of context.
**N4 (cosmetic, factual staleness)** `docs/final/GDD.md:24` last cell says the evaluation report is "on `gate/TR3-EVAL`, not on scroll", while the same row and README:84 link the in-tree copies at f511ea5 (report merged unchanged in this branch). Also `G4_RECORDING_SCRIPT.md` stale `gate/TR3-EVAL` sentence, already listed as open item 2 by the TL.

## Not checked
- Browser smoke and Evaluation A: not re-run (hash unchanged, no code change since 374d911; both are TL evidence on 374d911). Evaluation A evidence files not inspected.
- Forced failure through a real `python -m server --lan` and through the page console: relied on the test (which ran in the suite), not re-driven.
- The GDD/CONFIGURATION wording beyond the greps above was not read line by line; images and screenshots outside git not examined.
- CI could not be run (GitHub). `ci.yml` merge resolution not exercised beyond the suite.

## Tests run
```
uv run --frozen --extra online --extra train --extra play pytest -q -p no:cacheprovider -rf   (40f5560, fresh worktree)
4745 passed, 72 skipped, 49 xfailed, 13 warnings in 1093.78s (0:18:13)
```

## Unresolved findings
N1 to N4 above.

## Requested next action
Orchestrator: fold decision #325's signed T4 into the packet (N1) and decide on the "policy fallback" label (N2) before Gate 3.

## Student decision required
No.
