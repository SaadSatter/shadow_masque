# Restart checkpoint: 2026-12-02 (end of orchestrator session 54bf85db)

Read this first, then `STATUS.md`, the tail of `REVIEW_LOG.md`, `DECISIONS-2026-11-28.md` (#152–#192) and `HANDOFF_PROTOCOL.md` v2. Branches are the facts: if anything below disagrees with `git branch -a -vv`, trust git and fix this file.

## 1. Commits

| Line | Commit | Content |
| --- | --- | --- |
| `main` (development) | 81dde49 (this file's parent chain; ARCH-2 merge 886a019) | graded build + orchestration records + ARCH-2 agents |
| `experiment/scroll` | **aa2c0dd** | frozen 58b6115 + H7 seal. **Training-ready fallback; never rewrite** |
| official course repo | 1e24720 (frozen since 2026-11-28) | untouched |

## 2. Agents and routing (ARCH-2, merged 886a019)

Native workers: `tech-lead` (engine, gameplay, baselines, interfaces, infra), `ml-agent` (PPO, encoder, rewards, opponent sampling, training config, ML backlog; read-only investigation on its own), `bug-fix` (QA defect handoffs only), `qa`, `evaluation-specialist`, `requirements-auditor`, `telemetry-analyst`, `rules-reviewer`. **`ml-agent` and `bug-fix` load only in a session started after 886a019.** Routes and states: `HANDOFF_PROTOCOL.md` v2. Procedures: `agents/*.md`.

## 3. Decisions #187–#192 and their boundaries

- #187 ARCH-2 approved: routes Tech Lead→QA, ML Agent→QA, QA→Bug Fix→QA, accepted repairs back through the orchestrator to the origin; Eval where methodology/claims are affected; two repair cycles then the orchestrator brings evidence to Saad; separate worktrees, disjoint write sets; one issue + one draft PR per task; committed handoffs with `consumed:` refs.
- #188 Bug Fix may request scope expansion; orchestrator approves ordinary implementation expansions; design/architecture/reward/interface/criteria → Saad.
- #189 ML Agent: read-only investigation, backlog and recommendations on its own; material methodology changes and any training need Saad.
- #190 ≤ 3 writers (a ceiling); **one full suite at a time**; none during training unless coordinated; targeted tests when load allows.
- #191 first training iteration targeted Dec 5–6 if feasible; T45 trap specialist optional; **no PPO trap action without a separate proposal and Saad's approval**.
- #192 Auditor friction work; official repo untouched; G4 Fri 2026-12-11 confirmed; Alpha/Beta/Gold **pending clarification**; 12-10–12-11 submission only; **aa2c0dd preserved; no training anywhere; each attempt needs separate approval; H7 once, for one final frozen candidate**; Cloudflare changes untouched.

## 4. Tasks

| Task | State | Branch / commit | Worktree | Issue / PR | Next |
| --- | --- | --- | --- | --- | --- |
| A1 migration | **done** (Gate 3) | orch/ARCH-2 be2f34a → main 886a019 | .claude/worktrees/orch-arch2 (removable) | #20 closed | — |
| T43 disguise specialist | **SUBMITTED, awaiting QA** | task/T43 report da00e71 (work 65f8fde), suite 2810 passed | agent-a69cc4dc265f8b78f (finished) | #21 / PR #24 draft | dispatch `qa` on da00e71; then Gate 2 |
| AUD-ROLES | **done, BLOCKED_ON_SAAD** | audit/AUD-ROLES 1757027 | agent-a4296d555e3c3a7c7 (finished) | #23 / PR #25 draft | Saad picks registration path |
| M1 PPO audit | **queued** (brief fb9a410) | — | — | #22 | dispatch `ml-agent` (first task after restart) |
| T44 weapon specialist | queued (no brief yet) | — | — | — | brief after T43 QA (shares agents/ files) |
| T45 trap specialist | optional (#191) | — | — | — | after T44 |
| M2 opponent sampling, M3 diagnostics | queued | — | — | — | after M1; M2 uses `agents.disguise_baseline.make_disguise_baseline()` |
| E1 revised protocol / new seal line | queued | — | — | — | after M2 and specialists accepted; never overwrite aa2c0dd |
| Training | **not authorised** | — | — | — | Saad |

No worker is running at checkpoint time. All handoffs above are committed and pushed.

## 5. Outstanding handoffs and dependencies

- T43 report da00e71 → QA (not yet consumed). T43 open items for the brief: `tools/web/build.py` `AGENT_MODULES` lacks `disguise_baseline` (hosted page can't import it); `evaluation/controllers.py` has no entry; inherited SEARCH idles in some rooms; `CALM = 35` is the bot's margin, not a B2 criterion.
- AUD-ROLES 1757027 → Saad. ARCH-2 §8 links corrected by note (81dde49).
- M1 brief fb9a410 → ml-agent.

## 6. Recovering interrupted workers

A worker run does not survive the parent session. For any task: read its branch tip (`git log origin/<branch>`). If a report commit exists, the handoff is durable: dispatch the next role on that commit. If only work commits exist and no report, start a fresh worker of the same type on the same branch with the brief and "continue from <sha>; do not redo committed work". Never start a second worker on a branch with a live one.

## 7. Playtest servers (detached; survive restarts)

- http://localhost:8000/?play=baseline, http://localhost:8000/?play=human (static, `python3 -m http.server 8000`)
- http://127.0.0.1:8765/ (two-seat server)
- Both from `.claude/worktrees/play-scroll` at 328a753 (smooth camera + trap key). Logs: `/Users/saadsatter/Classes/AI_Pract_Building_Games/shadow_masque_playtest_logs/`. Stop only on Saad's request (`lsof -i :8000 -i :8765`).

## 8. Schedule (ARCH-2 §10, #191, #192)

12-03 M1 + T43 QA; 12-03–12-05 T44, M2; **12-05–12-06 first training iteration if feasible (needs Saad's approval)**; 12-06–12-07 T45 (opt), M3, E1; 12-08–12-09 second iteration if justified, external playtests (two players), final candidate frozen, one H7 run; **12-10–12-11 submission only**. G4 Fri 12-11. Alpha/Beta/Gold pending clarification.

## 9. Training fallback and H7 provenance

Frozen 58b6115 → seal **aa2c0dd** (2026-12-03 00:50:45 UTC). H7 SHA-256 63c61cd6817531c37c2ef4e3cd42c196efb423a44f183ffa548b4a80ab902820; strata 0 ground / 8 ledge. Criteria PROTOCOL.md 3.3 (#185, #186). Approved-in-principle command (#183, **not authorised to run**): `uv run --frozen --extra play --extra train python -m tools.rl.train --out tools/rl/logs/scroll-run-1 --seed 0 --seconds 5100 --workers 2` from a clean checkout of aa2c0dd; outputs stay uncommitted until H7. H6 d013152a… untouched.

## 10. Waiting on Saad

1. Course-role registration path for ML Agent / Bug Fix (bi/release, ask staff, or native-only) and his own origin-note text.
2. Alpha/Beta/Gold dates.
3. Any training attempt (each separately).
4. Uncommitted Cloudflare changes in the main checkout (his; untouched).

## 11. Next actions for the restarted orchestrator

1. Recover state (this file, STATUS, REVIEW_LOG tail, decisions, `git branch -a -vv`); confirm `ml-agent` and `bug-fix` are spawnable.
2. Dispatch `ml-agent` on M1 (brief fb9a410, branch `ml/M1` from aa2c0dd; no full suite while QA runs one).
3. Dispatch `qa` on T43 (consume `reports/T43-tech-lead.md`@da00e71; branch `gate/T43-qa`; on REJECT write a defect handoff to `bug-fix`).
4. Write the T44 brief (include adding `disguise_baseline` to `tools/web/build.py` and `evaluation/controllers.py` if Saad/Eval agree), dispatch after T43's QA so write sets don't overlap.
5. Keep STATUS, REVIEW_LOG, issues and draft PRs current. No training.
