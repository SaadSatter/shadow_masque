# Task G4-DOCS: Final GDD/Configuration, fallback taxonomy, release alignment plan (tech-lead)

Decisions #305, #306, #308. Base `origin/experiment/scroll` f3fe8e1 (the graded build line); branch `release/G4-docs`.
Documentation only (docs/final/**, README.md launch/replay block, agent-config.json content refresh). No code or test edits.
Input: audit/G4-AUDIT-2 @ 9a3bbaf (read sections 2, 5, 7 first); Saad's P02 record `PLAYTEST-P02-2026-12-11.md` on main @ 619b256.

## 1. Fallback taxonomy (one table, used verbatim by GDD, CONFIGURATION, RL_POLICY, GAME_MODES, README)
Distinguish, with code locators: the trained rival (TR-3 default per #306, pending TR3-DEFAULT; TR-2 selectable); the scripted
baseline as a chosen rival mode; the model-unavailable/inference-error fallback (labelled `WAIT`, `"source": "fallback"`, timeouts
`pop/versus_runner.py:50` 5.0 s, `server/rival.py:18` 0.04 s); TR-2 as the immutable policy fallback (#300); the legacy midterm LLM
runner (`pop/runner.py:37` 20 s, scripted-baseline action); anything else you find. State which one satisfies the G4 "deterministic
fallback" demonstration and the exact forced-failure command (audit §7: tests/test_qa_T22_probes.py::…slow_policy…; note it is
timing-sensitive here). Fix CONFIGURATION A4/A5 to match code; never invent values.

## 2. Final GDD and CONFIGURATION
Dated "Changes since the last gate (G2/G3 to G4) — 2026-12-12" block at the top of each; do not rewrite history. Cover: scrolling
camera and full viewport (#240–#247), opponent hearts HUD, PT-4..PT-9 rules (throw, gates, lethal spikes, knockdown protection,
disarm, guards 2 hearts), RC4 dive kick and throw timing, TR-3 (weights 7723bcee…, THROW+KICK vocabulary #291, C1/C5 REJECT
gate/TR3-EVAL f511ea5 shipped by documented exception #300/#302 — never "passed"), TR-2 fallback, Cloudflare online default (#304),
P02 facts by reference to Saad's record (no reinterpretation), limitations (time-up/avoidance, humans' wider view, no H7, no live-model
trial, browser latency unmeasured). Configuration: model ids/settings, configuration versions, timeouts, retries, spending, fallback,
information boundary, artifact locations, test commands, CI paths, all checked against code with locators. Mark only playtest-
dependent items as `PENDING (external playtest evidence)`. Mark dive-kick art as pending Saad's art session.

## 3. Release alignment plan (`docs/final/RELEASE_ALIGNMENT.md`)
Steps so the official repo `game/`, the gold tag, the Pages/browser build, the release archive (game.zip SHA-256, weights SHA-256)
and README/local instructions all identify one commit; each step names its owner and marks Saad approvals (merge, push, tag,
deploy). Include verification commands and a build-identity check. Note Pages builds from main (`.github/workflows/pages.yml`).

## 4. Refresh agent-config.json content (date, TR-3/TR-2, vocabulary), TRACKER.md rows T38→TR-3, risk register; README launch
+ replay block. Run the doc tests and the full suite with `--extra online --extra train --extra play`; report real lines.
Commit and push your branch with `reports/G4-DOCS-tech-lead.md`.
