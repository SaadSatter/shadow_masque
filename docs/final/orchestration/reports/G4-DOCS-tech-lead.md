---
handoff_id: HO-G4-DOCS-tech-lead
task_id: G4-DOCS
date: 2026-12-12 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/G4-DOCS.md@d6f8ee7; audit/G4-AUDIT-2 docs/final/orchestration/reports/G4-AUDIT-2-auditor.md@9a3bbaf; docs/final/orchestration/PLAYTEST-P02-2026-12-11.md@d6f8ee7 (main)
source_branch: release/G4-docs
source_commit: 6e51b1c8959a72d8652a2c859353abdb9de2885b (base f3fe8e1, origin/experiment/scroll)
reviewed_commit: n/a
verdict: n/a
scope: documentation only (README launch/replay block, agent-config.json, docs/final/**); no code or test edits
next_action: QA checks the docs against the code at the cited locators; orchestrator reconciles the dependent sentences once TR3-DEFAULT and cloudflare-default land
student_decision_required: no
---

# G4-DOCS: tech-lead report

Status: done

## Work completed
- Dated "Changes since the last gate (G2/G3 to G4), 2026-12-12" block at the top of `GDD.md` and `CONFIGURATION.md`
  (history untouched). It covers the scrolling camera and full human viewport, the opponent-hearts HUD, PT-4 to PT-9,
  RC4 dive kick and throw timing, TR-3 (weights, vocabulary, training, REJECT on C1 and C5, documented exception #300, never
  "passed"), TR-2 as fallback, the Cloudflare online default (#304), P02 by reference to Saad's record (no interpretation),
  limitations, and PENDING markers only for external playtest evidence and Saad's dive-kick art.
- One **fallback taxonomy** (seven rows, code locators, the G4 demonstration named with its forced-failure command), inserted
  byte-identically in GDD, CONFIGURATION, RL_POLICY, GAME_MODES and README (checked by string count: 1 occurrence each).
  Row 3, the labelled `WAIT` fallback, is the G4 "deterministic fallback" demonstration.
- CONFIGURATION corrected against code, with visible "Corrected 2026-12-12" markers: A3 (no OpenAI adapter; `make_provider`
  implements anthropic and vertex), A4 (legacy runner call timeout is 20.0 s, `pop/runner.py:37`, not 5 s; provider client 15.0 s),
  A5 (legacy fallback is `WAIT`, `pop/runner.py:38`, not a scripted-baseline action). New G4 configuration table: model ids and
  settings, versions, timeouts, retries, spending, fallback, boundary, artifact locations, test commands, CI paths.
- `docs/final/RELEASE_ALIGNMENT.md`: 13 steps with owner and APPROVAL marks, build-identity check (tested locally for the
  hash parts), rollback, open facts. Pages builds from `main` and so a merge is also the production deploy (stated).
- README launch and replay block (verified replay snippet), `agent-config.json` refresh (valid JSON; the keys the orchestration
  test requires are unchanged), RL_POLICY and GAME_MODES TR-3 updates, TRACKER update table, PROJECT_PLAN risk note (no re-scoring).

## Paths
`README.md`, `agent-config.json`, `docs/final/GDD.md`, `docs/final/CONFIGURATION.md`, `docs/final/RL_POLICY.md`,
`docs/final/GAME_MODES.md`, `docs/final/TRACKER.md`, `docs/final/PROJECT_PLAN.md`, `docs/final/RELEASE_ALIGNMENT.md`, this report.
`git diff --name-only f3fe8e1..6e51b1c` lists exactly the first nine; no code and no test file.

## Acceptance criteria → evidence
| # | Criterion (from the brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | One fallback taxonomy with locators, used verbatim in five docs, naming the G4 demonstration and the forced-failure command; A4/A5 fixed to code | yes | table in each doc (count 1 each); command ran: `6 passed in 1.60s` (5 tests plus the real-clock one); A4/A5 rows carry locators |
| 2 | Dated G4 blocks in GDD and CONFIGURATION, all listed topics, history intact | yes | top of both files; earlier blocks unchanged (`git diff` shows insertions plus the A3/A4/A5 row corrections only) |
| 3 | TR-3 documented as REJECT/exception, never "passed"; P02 by reference | yes | GDD "AI rival: TR-3" row, CONFIGURATION "Evaluation and its limits", RL_POLICY, GAME_MODES, README, agent-config; P02 quoted only from Saad's record |
| 4 | PENDING only for playtest-dependent items; dive-kick art pending | yes | markers in GDD/CONFIGURATION limitations; `PENDING (external playtest evidence)` and `PENDING (Saad's art session)` only |
| 5 | Release alignment plan with owners, approvals, verification commands, build-identity check, Pages from main | yes | `docs/final/RELEASE_ALIGNMENT.md` |
| 6 | agent-config.json, TRACKER, risk register, README launch and replay refreshed | yes (see Findings on "T38") | files above |
| 7 | Doc tests and full suite with the three extras; real lines | doc tests yes; full suite 1 failed (load-sensitive, passes alone) | below |
| 8 | Sentences that depend on TR3-DEFAULT flagged | yes | `[depends on TR3-DEFAULT]` markers; list under Known limitations |

## Tests run
```
uv run --frozen --extra online --extra train --extra play pytest -q -p no:cacheprovider tests/test_docs_pt9_sync.py tests/test_pt2_doc_qa.py tests/test_t41_docs.py tests/test_t41_fix2_docs.py tests/test_e1_i_docs.py tests/test_eval_t08fix1_docs.py tests/test_orchestration_config.py
53 passed in 2.92s

uv run --frozen --extra online --extra train --extra play pytest -q -p no:cacheprovider
1 failed, 4636 passed, 72 skipped, 49 xfailed, 11 warnings in 936.81s (0:15:36)
FAILED tests/test_pt_dk_qa.py::test_desktop_window_dive_kick_with_wasd_f
```
The one failure is not caused by this task (no code, test or asset changed: `git diff --name-only f3fe8e1..HEAD` is nine documentation paths). It passed alone three times (`1 passed in 0.73s`, `0.56s`, `0.62s`) and in its whole file (`24 passed, 1 xfailed in 4.01s`). The suite ran while three other agents' pytest runs shared this machine (seen in `ps`), and the test drives `play.py` with keys on a frame schedule; I read it as load sensitivity but did not prove the cause, and I did not run the full suite a second time. QA should re-run it on a quiet machine.
Also run: the fallback demonstration command from the taxonomy (4 tests plus `test_real_wall_clock_timeout_does_not_block_the_run`): `6 passed in 1.60s`.
Two builds of f3fe8e1 with `tools/web/build.py` gave identical `manifest.json` and `game.zip` hashes (example in RELEASE_ALIGNMENT). The README replay snippet printed `won:A replay identical: True`.

## Findings
No defects found in code. Documentation facts the reader should know:
- [minor] **Brief says "TRACKER.md rows T38 to TR-3"; there is no T38 row in TRACKER.md.** T38 is the human trap key (#170) and the CI `play` extra. I added a dated "Update 2026-12-12" table with TR-2, TR3-*, TR3-EVAL, P02-TR3-BUILD, P02, TR3-DEFAULT, G4-AUDIT-2, G4-DOCS and the G4 release rows instead, and said so in the text.
- [minor] G4-AUDIT-2 section 7 reported the slow-policy probe failing on a 0.15 s bound. On this base the test has no wall bound (comment "T28-fix4 item 3" in `tests/test_qa_T22_probes.py`); it passes here. The audit ran on `main` e6e22d9, which has the older test. The taxonomy states this.
- [minor] `docs/final/orchestration/PLAYTEST-P02-2026-12-11.md` and `reports/G4-AUDIT-2-auditor.md` are on `main` (619b256) and `audit/G4-AUDIT-2`, not on this base, so the relative links in GDD and TRACKER dangle until scroll and `main` are merged.
- [minor] `task/cloudflare-default` 70ed1e2 appears unmerged: `git branch -a --contains 70ed1e2` lists only that branch, although decision #304's text says "merged after a clean suite". The docs treat it as not merged and mark the sentences. It also edits README and ONLINE_PLAY.md (merge overlap with my README launch block; resolve at merge).
- [minor] `docs/final/ONLINE_PLAY.md` still says "same Wi-Fi" in its intro; I did not edit it (not in the brief's list); only GAME_MODES carries the Cloudflare note.

## Known limitations
Sentences that depend on **TR3-DEFAULT** (marker `[depends on TR3-DEFAULT]`; sweep with `git grep -n "depends on TR3-DEFAULT"`): the default-rival statements in README (AI rival paragraph and the `SM_RIVAL=tr2` line), GDD ("Default rival" row and the taxonomy rows 1 and 5), CONFIGURATION (default rival, TR-2 rows, taxonomy), RL_POLICY (Update block, default bullet), GAME_MODES (update block, `ai` mode row, online `--rival ai` note), RELEASE_ALIGNMENT (step 1, step 3, build-identity weights value, instruction section), and the forced-error test for TR-3 (TR3-DEFAULT criterion 4) and the game-seat policy-error test that exercises the default rival. Also depends on **cloudflare-default**: the README `python -m server` comment, GDD "Online hosting", CONFIGURATION artifact table, GAME_MODES online note, RELEASE_ALIGNMENT step 4.
- Facts I recorded from reports not on this base (labelled as recorded, not re-run): TR3-EVAL numbers (`gate/TR3-EVAL` f511ea5), TR-3 training numbers, P02 Gate 2 p99 0.37 ms (via G4-AUDIT-2).
- I did not edit `playtest/LOG.md` (Saad's voice) or add any P02 interpretation. Whether P02 satisfies the course's "second distinct external player" or "revised-encounter" lines is Saad's call and is left PENDING.
- The tracker still has no rows for PT-*, RC4-*, T39 to T44 etc.; I added only the rival and release rows.
- The identity check's hosted-page `curl` and the official `diff -rq` are written but not run (no deploy exists).

## Unresolved findings
None from a reviewer.

## Requested next action
Commit to review: 6e51b1c8959a72d8652a2c859353abdb9de2885b on release/G4-docs (the report's own commit sits on top; read the branch tip)
What changed: documentation only; see Work completed.
How to check it: `git diff --name-only f3fe8e1..HEAD`; for each locator in the taxonomy table and the CONFIGURATION G4 table, open the file and line; run the fallback demonstration command; `python3 -c "import json;json.load(open('agent-config.json'))"`; `git grep -c "depends on TR3-DEFAULT"`; compare the taxonomy block across the five docs.
What I am unsure about: (1) the wording that humans are "told" about the viewport asymmetry in results (#241) is taken from the decision, not from a screen; (2) the 13-step plan's approval mapping (step 6 treats the Pages deploy as part of the merge approval); (3) the exact set of paths the official `game/` copy includes (read via `gh api` listing only, not diffed).
Touches the knowledge boundary or AI seat: no (documentation only), so Gate 2 does not apply; the dependent TR3-DEFAULT task does touch the AI seat and carries its own Gate 2.

## Student decision required
None. (Orchestrator note: steps 2, 4, 5, 6, 9, 11 and 13 of RELEASE_ALIGNMENT.md need Saad's approval; nothing was merged, tagged, pushed to the official repo or deployed.)
