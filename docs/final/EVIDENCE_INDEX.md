# Final project evidence index

Maps each deliverable in [`REQUIREMENTS_CHECKLIST.md`](REQUIREMENTS_CHECKLIST.md)
to evidence that exists **now**. Session numbers such as `S10` refer to
`docs/agent-sessions/10-*.md`. Only existing evidence is listed; anything
planned is marked *planned*.

Updated 2026-11-16, branch `final/g1-shadow-masque` (G1 snapshot; superseded for G4 by the dated status paragraph below, 2026-12-13).

**Cold start notes (2026-12-14):** Noah's cold-start session and his two recommendations (end screen: done in `gold-end-screen`; separate tutorial: open, planned as a bug fix or polish before G5): [`playtest/COLD_START_NOTES.md`](playtest/COLD_START_NOTES.md).

**Status 2026-12-14 (later):** the current Gold candidate is `gold-end-screen` (`2841d2a`, build `37566ffd`; `RELEASE_ALIGNMENT.md` "Gold candidate: gold-end-screen"). Before it, the candidate was `gold-controls-panel` (`c19f500`, build `1023d542`), recorded in [`RELEASE_ALIGNMENT.md`](RELEASE_ALIGNMENT.md) "Successor Gold candidate"; the P03 release verification playtest is [`orchestration/PLAYTEST-P03-2026-12-13.md`](orchestration/PLAYTEST-P03-2026-12-13.md) and [`playtest/LOG.md`](playtest/LOG.md) v1.3 section 12, with the P02 finding → Controls panel (PR #87) → P03 verification chain in log sections 7 and 8; the comparative playtest P04 (trained rival vs the spike-aware scripted baseline `baseline-4-spk1`) is [`orchestration/PLAYTEST-P04-COMPARATIVE.md`](orchestration/PLAYTEST-P04-COMPARATIVE.md) and log section 13.

**Status 2026-12-13 (G4-FINAL-FIX):** this index is the G1 snapshot and is not rewritten. G4 evidence: the deliverables table in [`../../README.md`](../../README.md) ("G4 deliverables"); release facts in [`RELEASE_ALIGNMENT.md`](RELEASE_ALIGNMENT.md) "Outcome 2026-12-13"; playtests in [`playtest/LOG.md`](playtest/LOG.md) v1.2, with the complete P02 release playtest record in [`orchestration/PLAYTEST-P02-2026-12-11.md`](orchestration/PLAYTEST-P02-2026-12-11.md) (session, consent, procedure, observations, questionnaire, interpretation, triage and release recommendation); the engine decision was not separately recorded and the build kept the Python engine, Pygame frontend and Pyodide web build.

| Deliverable | Evidence that exists | Sessions | Missing |
| --- | --- | --- | --- |
| G1 recording and deck | External links in [`README.md`](README.md) (videos never committed) | — | — |
| G1 GDD | [`GDD.md`](GDD.md); Saad's confirmations: commits `ea7bdc0`, `5046762`, `526bfce` | not yet recorded | Session record for the G1 drafting session (*planned*, `session-evidence`) |
| G1 Configuration Document | [`CONFIGURATION.md`](CONFIGURATION.md) | not yet recorded | Same |
| G1 Project Plan and Risk Register | [`PROJECT_PLAN.md`](PROJECT_PLAN.md); gate dates commit `132f0b8` | not yet recorded | Asana project link (*planned*) |
| Silent-playtester notes | Commit `1b8d684` | — | Notes themselves are Saad's |
| Inherited engine (GDD 5.1) | `pop/`, `tests/` (deterministic suite), `docs/RULE_SOURCE_MAP.md`; midterm sessions S01–S10 | S01–S10 | — |
| Inherited model player and limits | `agents/model_player.py`, `agents/providers.py`, `pop/runner.py`; live run `traces/live/20261026T180142Z` (single player) | S02–S04 | Versus prompts, per-seat isolation (*planned*) |
| Agent configuration | `CLAUDE.md`, `AGENTS.md`, `.claude/agents/rules-reviewer.md`, `.codex/agents/pop-rule-reviewer.toml`, `.claude/skills/game-rules-audit/SKILL.md`, `.claude/skills/session-evidence/SKILL.md` | — | Invocations for the final project (*planned*) |
| Engine choice | [`ENGINE_DECISION.md`](ENGINE_DECISION.md) (recommendation) | — | Saad's decision |
| Art for the online build (OQ-8) | `assets/generated/` with `MANIFEST.tsv`; [`ART_PROVENANCE.md`](ART_PROVENANCE.md); `render/dungeon.py`, `render/genart.py`; `tests/test_generated_art.py`; branch `final/art-pixellab`, PR #1 | S12 | Saad's check of the macOS window |
| Arena (OQ-4) | `pop/arena.py`; `tests/test_arena.py`; full reachability `tools/check_arena.py` (run 2026-11-16: every row of all six rooms from both starts) | S12 | Two-seat starts and guard routes (*planned*, CQ-1) |
| Two-seat engine, swordplay, guards, disguise (VERSUS_SPEC stages 1-4) | `pop/versus.py`, `pop/guards.py`; tests `tests/test_versus.py`, `test_swordplay.py`, `test_guards.py`, `test_disguise.py`; rule map R-V00 to R-V23; flip (R-V22) and step-in-and-settle (R-V23): `tests/test_flip.py`, `tests/test_flip_review.py`; branch `final/versus-engine` | S13 (flip audit, review, fixes); builder sessions not yet recorded | Independent review of stages 1-4 (*planned*, separate session); the flip's audit and review are done (table below), and a re-review of the fixes is *planned* |
| Checkpoint: model call, isolation, timeout | — | — | *planned* |
| First playable, playtest log, scope lock | *(G1 row; now exist)* [`playtest/LOG.md`](playtest/LOG.md), [`SCOPE_LOCK.md`](SCOPE_LOCK.md), the G2/G3 and G4 builds | — | none for these three |

## Skill and reviewer invocations for the final project

| Date | Agent or skill | Session | Output | Independent of the builder? |
| --- | --- | --- | --- | --- |
| 2026-12-14 UTC | `session-evidence` | S31 | [Online Controls panel](../agent-sessions/31-online-controls-panel.md) | Builder record; no independent review |
| 2026-11-16 | `session-evidence` | S12 (`e2b80258`) | `docs/agent-sessions/12-pixellab-art-and-arena.md` | Records the builder's own session |
| 2026-11-28 | `session-evidence` | S21 (`c612c020`) | `docs/agent-sessions/21-orchestrator-g23-submission.md` | Records the orchestrator's own session |
| 2026-12-03 to 12-05 | `session-evidence` | S26 (`cb3e2471`) | `docs/agent-sessions/26-orchestrator-ml-series-tr1.md` | Loaded in an orchestrator session (extractor) |
| 2026-12-12 | `session-evidence` | S29 (`861c56ec`) | `docs/agent-sessions/29-orchestrator-rc4-dk-art.md` | Records the orchestrator's own session |
| 2026-12-12 | `session-evidence` | orchestrator session `a7855e97` (not yet recorded) | `docs/agent-sessions/23-…` to `28-…` | Procedure read by name and applied to sessions 23–28 |
| 2026-11-25 | `session-evidence` | S20 (`a45fface`) | `docs/agent-sessions/20-orchestrator-gameplay-telemetry.md` | Records the orchestrator's own session |
| 2026-11-23 | `session-evidence` | S13 (`f4d83b8a`) | `docs/agent-sessions/13-flip-audit-review-fixes.md` | Records its own session (audit, review, then fixes) |
| 2026-11-18 | `game-rules-audit` | [S13](../agent-sessions/13-flip-audit-review-fixes.md) (`f4d83b8a`) | [`docs/audits/AUDIT-2026-11-18-flip-r-v22.md`](../audits/AUDIT-2026-11-18-flip-r-v22.md) (flip, commits `8c2d9bd`, `05fe136`) | Yes: run in a session other than the one that built the flip |
| 2026-11-18 | `rules-reviewer` agent | [S13](../agent-sessions/13-flip-audit-review-fixes.md) (`f4d83b8a`), subagent | [`docs/reviews/INDEPENDENT-REVIEW-flip-r-v22.md`](../reviews/INDEPENDENT-REVIEW-flip-r-v22.md) (unedited) | Yes from the builder; started from the audit session, and read the audit's findings after forming its own |

Add a row only when a transcript or committed report shows the invocation.
A subagent spawned by the implementing session is not an independent review.

## Art candidate download — 2026-11-16

[Session 11](../agent-sessions/11-free-dungeon-art-download.md) records SakPix free-demo acquisition and renderer fit constraints. Not integrated; redistribution unresolved; OQ-8 remains open. The session-evidence skill was read and applied in this Codex session; this is not an independent rules audit.

## Public online launcher — 2026-12-01

[Session 22](../agent-sessions/22-cloudflare-online-default.md) records the default
Cloudflare Tunnel launcher, public HTTP/WebSocket checks and test results.
`session-evidence` was invoked in this implementation session; no independent review.

## Orchestrator sessions — 2026-11-26 to 2026-12-11

Sessions [23](../agent-sessions/23-orchestrator-t23-followup.md) to
[28](../agent-sessions/28-orchestrator-rc4-tr3.md) record the Production
Orchestrator sessions from T23 through the TR-3 finalization (PR #81). Commits
are listed by time window from `git log`; overlapping sessions are marked. Worker
gate reports are on their `gate/*` branches; none of these records is an
independent review. Session [29](../agent-sessions/29-orchestrator-rc4-dk-art.md)
records the RC4-DK-ART dive-kick art (PixelLab, QA, PR #82, 2026-12-12). A relative-link audit of the historical orchestration reports (2026-12-14) is [`orchestration/LINK-AUDIT-2026-12-14.md`](orchestration/LINK-AUDIT-2026-12-14.md).

## Online Controls panel — 2026-12-13

[Session 31](../agent-sessions/31-online-controls-panel.md) records the client-only
Controls panel on `feature/online-controls-panel`, build `1023d542`, focused
regressions and two-player Chrome smoke/screenshots. `session-evidence` was read
and applied in this implementation session; no independent review or external
playtest, release or deployment is claimed.
