---
handoff_id: HO-INTEG-check-qa
task_id: INTEG-check
date: 2026-12-03 (ET)
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/INTEG-check.md@cd71eb2 ; REVIEW_LOG.md integration row@cd71eb2 ; reports/T43-browser-qa.md on experiment/scroll
source_branch: gate/INTEG-check-qa (local name gate/INTEG-check)
source_commit: the branch head that adds this file
reviewed_commit: 852d1d7
verdict: ACCEPT
scope: targeted browser and opponent-sampling checks on the integrated line; no full suite, no training, no H7
next_action: orchestrator may record the integration checks as passed
student_decision_required: no
---

# INTEG-check: qa report

Status: done

## Work completed
Built the bundle at 852d1d7 and loaded three pages in headless Chromium. Wrote an independent test of the opponent planner against a transcription of the sealed aa2c0dd loop. No production code or existing test touched.

## Paths
- `tests/test_integ_check_qa.py` (new, 5 tests)
- Screenshots, outside git, `/Users/saadsatter/Classes/AI_Pract_Building_Games/shadow_masque_evidence_images/INTEG-check/`:
  - `INTEG-check-baseline-disguise.png` 1280x720, SHA-256 `125746007504530c4ecb717933440f7e29773dbcd75f8685b0669ef03c149dbc`
  - `INTEG-check-baseline-weapon.png` 1280x720, SHA-256 `a59ef5178e58b69b429bf28e1391c8134b2c8ffa2f83b79f51549a38a605f118`

Rows for `evidence-artifacts.tsv` (not written to the file; no attachment uploaded). Commit column is 852d1d7:
```
INTEG-check	INTEG-check-baseline-disguise.png	125746007504530c4ecb717933440f7e29773dbcd75f8685b0669ef03c149dbc	852d1d7	-	?play=baseline-disguise after 2 s of D held, local build, headless Chromium
INTEG-check	INTEG-check-baseline-weapon.png	a59ef5178e58b69b429bf28e1391c8134b2c8ffa2f83b79f51549a38a605f118	852d1d7	-	?play=baseline-weapon after 2 s of D held, local build, headless Chromium
```

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1a | Bundle builds | Met | `python -m tools.web.build --out <scratch>/dist`: "built 77 files"; `game.zip` holds `agents/disguise_baseline.py`, `agents/weapon_baseline.py`, `agents/versus_baseline.py`, `agents/baseline.py` |
| 1b | Default mode loads | Met | `/` shows the chooser with 3 modes (AI Model, Baseline, Human vs Human); no console or page errors. The default page is the chooser, so I did not start the trained-model mode (`?play=ai`) |
| 1c | `?play=baseline-disguise` loads, agent modules resolve, frames advance, no errors | Met | `data-state="ready"`; label "Baseline, disguise specialist (scripted)"; frames 3 -> 28 with D held 2 s; errors `[]` |
| 1d | `?play=baseline-weapon` same | Met | `ready`; "Baseline, weapon specialist (scripted)"; frames 2 -> 27; errors `[]` |
| 1e | Screenshots outside git with SHA-256 | Met | Paths and hashes above; nothing image-like in the commit |
| 2a | `plan_opponents` default equals sealed aa2c0dd plan | Met | `test_default_plan_equals_sealed_plan`: seeds 0, 1, 42, 60 updates each with a growing pool; plans, mix and primary RNG state identical after every update. `test_sealed_defaults_unchanged`: defaults 16/5/6/0.5/() and CLI with no flags give the same |
| 2b | `--opponent-mix` and `--snapshot-*` parse and give stated proportions on a fixed seed | Met | `test_cli_flags_reach_the_config`; mix 0.6/0.4 over 3200 episodes (seed 7) within 3 points of 0.4 snapshot and repeatable; `--snapshot-prob 0.25` within 3 points |
| 3 | Targeted tests only; no H7; no training | Met | Only the commands below; `update` is never called |

## Tests run
```
uv run --all-extras pytest -q tests/test_integ_check_qa.py tests/test_M2_opponent_sampling.py tests/test_M2_qa_independent.py
58 passed in 19.38s
node chk.cjs (scratchpad; Playwright, chromium_headless_shell-1243) against python3 -m http.server 8931 (stopped afterwards)
3 pages: no errors (output in the table above)
```

## Findings
No findings. Checked: the three pages above and the planner as listed. Both screenshots are 1280x720 but I did not open them to inspect the picture; the HUD text, label and frame counter were read from the DOM.

## Known limitations
The sealed comparison is a transcription of the aa2c0dd lines, not an import of that commit. `?play=ai` (trained model) was not loaded. CDN Pyodide and Phaser were used (network available). No online-mode check.

## Unresolved findings
None.

## Requested next action
Orchestrator: record both checks as passed in REVIEW_LOG; append the two TSV rows above to `evidence-artifacts.tsv` on main.

## Student decision required
None.
