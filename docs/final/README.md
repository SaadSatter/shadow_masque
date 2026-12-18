# Shadow Masque — final project (G1 Concept; G2/G3 updates dated 2026-11-26; G4 Gold 2026-12-13; G5 Final 2026-12-18, see the root README)

**Latest milestone: G5.** Current release `g5-final-v2` (corrective successor of `g5-final`). Start with [`RELEASE_NOTES_G5.md`](RELEASE_NOTES_G5.md), [`G5_REPLAY_AND_INSTALL.md`](G5_REPLAY_AND_INSTALL.md), [`AAR.md`](AAR.md) and [`playtest/FINAL_PLAYTEST_LOG.md`](playtest/FINAL_PLAYTEST_LOG.md). The G2/G3 tables below are history.

Working title: *Shadow Masque*. A two-player versus game built on this repository's Prince of Persia–style engine (the midterm).

| G1 item | Link |
|---|---|
| Recording | [G1 pitch recording (Google Drive)](https://drive.google.com/file/d/1iioIm1JEEDA7lVOisP4arZPk8TZJlA5_/view?usp=sharing) |
| Deck | [G1 pitch deck (Google Slides)](https://docs.google.com/presentation/d/1uY0srRtRv9uPN3S5nRifjzna6CjPEKrSMPiYuEDhRrA/edit?usp=sharing) |
| Initial GDD | [`GDD.md`](GDD.md) |
| Initial Configuration Document, with role coverage | [`CONFIGURATION.md`](CONFIGURATION.md) |
| Initial Project Plan, with gate dates and Initial Risk Register | [`PROJECT_PLAN.md`](PROJECT_PLAN.md) |

## G2/G3 (due Sat 28 Nov 2026, 11:59 p.m.)

| G2/G3 item | Link |
| --- | --- |
| Updated GDD and Configuration, dated "Changes since the last gate" (2026-11-26) | [`GDD.md`](GDD.md), [`CONFIGURATION.md`](CONFIGURATION.md) |
| Task tracker (tasks T01 to T35, gates, evidence, tasks through Gold, Saad's weekly PPP; refreshed 2026-11-28) | [`TRACKER.md`](TRACKER.md) |
| Scope lock (approved by Saad 2026-11-27, decision #127; amended by #137) | [`SCOPE_LOCK.md`](SCOPE_LOCK.md) |
| Playtest kit (approved, #126) and log (one external session, 2026-11-27, player P01) | [`playtest/LOG.md`](playtest/LOG.md), [`playtest/PROTOCOL.md`](playtest/PROTOCOL.md) |
| Evaluation of the AI rival | [`evaluation/RESULTS-T09.md`](evaluation/RESULTS-T09.md), [`RL_POLICY.md`](RL_POLICY.md) |
| Modes, online play, hosted build, versus runner | [`GAME_MODES.md`](GAME_MODES.md), [`ONLINE_PLAY.md`](ONLINE_PLAY.md), [`WEB_BUILD.md`](WEB_BUILD.md), [`VERSUS_RUNNER.md`](VERSUS_RUNNER.md) |
| First playable recording | Saad's, not yet linked |

## Working documents

| Document | Purpose |
|---|---|
| [`REQUIREMENTS_CHECKLIST.md`](REQUIREMENTS_CHECKLIST.md) | Gate deliverables, status, decisions in force |
| [`EVIDENCE_INDEX.md`](EVIDENCE_INDEX.md) | Where each deliverable's evidence lives |
| [`ENGINE_DECISION.md`](ENGINE_DECISION.md) | Python/Pygame vs Godot (the 2026-11-16 recommendation; no separate Saad decision is recorded, and the build stayed on the Python engine) |
| [`ART_PROVENANCE.md`](ART_PROVENANCE.md) | Where the generated art came from and on what terms (OQ-8) |

Agent configuration: [`AGENTS.md`](../../AGENTS.md) (shared invariants, Claude and Codex), [`agent-config.json`](../../agent-config.json) (course manifest for the in-game rival and the agent team), [`orchestration/README.md`](orchestration/README.md) (the native orchestrator and named workers, file-based handoffs, review gates), `.claude/agents/rules-reviewer.md` and `.codex/agents/pop-rule-reviewer.toml` (independent reviewers), `.claude/skills/game-rules-audit/` and `.claude/skills/session-evidence/` (skills).

*Coverage map (2026-11-28 note):* an earlier G1 text in `CONFIGURATION.md` B2 says the formal coverage map is not written yet. It is decided (#121, #124) and lives in the official repository's `agent-team/other-roles.md`.

Open questions are marked `OQ-n` (design) and `CQ-n` (configuration) in each document.

The midterm documents in [`docs/`](../) still describe the Level 1 reconstruction. The final project's changes are recorded here: [`GDD.md`](GDD.md) and [`CONFIGURATION.md`](CONFIGURATION.md) each open with "Changes since the last gate (G1 → G2/G3, as of 2026-11-26)", which supersedes the 2026-11-24 entry kept below it. The orchestration state, Saad's decisions and review log are in [`orchestration/`](orchestration/) ([`STATUS.md`](orchestration/STATUS.md), [`DECISIONS-2026-11-23.md`](orchestration/DECISIONS-2026-11-23.md), [`DECISIONS-2026-11-24.md`](orchestration/DECISIONS-2026-11-24.md), which also holds the entries of 2026-11-25 and 2026-11-26 up to #102, and [`DECISIONS-2026-11-26.md`](orchestration/DECISIONS-2026-11-26.md)). The rival, traps, web build, online server and evaluation are on `main` (PR #11); the three-mode menu, kneel-takes-uniform and online polish reached `main` with PR #12 (2026-11-27). The official course repository holds the graded copy (official PR #2 and PR #3 merged; `main` 3e6c769 on 2026-11-27); its agent team and course role coverage map were decided by Saad (#121, #122, #124) and are in its `agent-team/` folder.

Videos are never committed; the recording is linked only.
