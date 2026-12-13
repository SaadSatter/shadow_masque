# ARCH-2: production agent architecture revision and revised plan to G4 (proposal)

Status: **proposal for Saad's approval. Nothing here is in force.** Written 2026-12-02 by the Production Orchestrator from Saad's three instructions of 2026-12-02 (architecture revision, safeguards, G4 moved to Fri 2026-12-11). Until approved, the current workflow (`HANDOFF_PROTOCOL.md`, decisions #1–#186) stays in force, and so do the seal `aa2c0dd` and every running process.

## 1. Proposed native agent definitions

| Agent | File (new or changed) | Model | Tools | Writes | Never |
| --- | --- | --- | --- | --- | --- |
| Production Orchestrator | `.claude/agents/orchestrator.md` (routing table updated) | Opus | as now | orchestration records on `main`; branch/PR/issue admin | implement; review its own work; merge without Saad |
| `tech-lead` | `.claude/agents/tech-lead.md` (scope narrowed) | Sonnet | Read, Grep, Glob, Edit, Write, Bash | engine, gameplay, baselines, interfaces, server/web/render, infra | `agents/rl/**`, `tools/rl/**`, rewards/encoder, held-out files; QA-reported repairs (go to Bug Fix) |
| **`ml-agent`** (new) | `.claude/agents/ml-agent.md`, procedure `orchestration/agents/ml-agent.md` | Sonnet | Read, Grep, Glob, Edit, Write, Bash | `agents/rl/**` (not weights unless a run is authorised), `tools/rl/**`, encoder, rewards, opponent sampling, training config, learning-curve analysis, `proposals/ML-*.md`, ML backlog | start training; evaluate on H6/H7; claim performance; change observation/action contract without Saad (CQ-1) |
| `qa` | `.claude/agents/qa.md` (routing changed) | Sonnet | as now | tests, defect handoffs, its report | production code (unchanged course rule) |
| **`bug-fix`** (new) | `.claude/agents/bug-fix.md`, procedure `orchestration/agents/bug-fix.md` | Sonnet | Read, Grep, Glob, Edit, Write, Bash | only files named in the consumed QA defect handoff, plus regression tests for that defect | new features; redesign of gameplay, PPO, rewards or the obs/action contract; acceptance-criteria changes; removing, weakening, skipping or xfail-ing a failing test; held-out artifacts; training; approving its own repair |
| `evaluation-specialist` | unchanged role; adds "review ML proposals before any training" | Sonnet | as now | evaluation code, eval tests, its report | production code; H7 re-runs |
| `requirements-auditor`, `telemetry-analyst`, `rules-reviewer` | unchanged | | | | |

## 2. Ownership and file boundaries

| Path | Owner | Others may |
| --- | --- | --- |
| `pop/**`, `render/**`, `web/**`, `server/**`, `play.py`, `agents/*.py` (baselines, macros) | Tech Lead | Bug Fix (named files only); QA reads |
| `agents/rl/**` (excl. weights), `tools/rl/**` | ML Agent | Bug Fix (named files only) |
| `agents/rl/weights/**` | nobody without an authorised run | |
| `evaluation/**`, `tools/eval/**`, `evaluation/heldout/**` | Evaluation Specialist | sealed files: nobody |
| `tests/**` | the implementing agent adds; QA adds and edits | Bug Fix adds regression tests only; existing-test edits need Saad (unchanged) |
| `docs/final/orchestration/**` | Orchestrator | each agent commits its own report |

The observation/action contract (`pop/observation.py`, `pop/interface.py`, macro vocabulary) is a **shared interface**: a change needs a brief naming both Tech Lead and ML Agent and Saad's approval (CQ-1).

## 3. Routing rules

1. Feature: Orchestrator → Tech Lead → QA.
2. ML: Orchestrator → ML Agent → QA → (Evaluation Specialist, for any change that affects training or claims).
3. QA ACCEPT → Orchestrator: Gate 2 if required, then Gate 3 and integration; Orchestrator forwards the accepted commit to the originating agent as its next base.
4. QA REJECT → Bug Fix → QA. At most **two** QA–Bug Fix cycles, then escalation to the Orchestrator with the evidence (Saad's safeguard 3; it replaces today's "two failed fixes" rule only for this loop).
5. Bug Fix escalates at once (no repair) if the fix needs: an architecture decision, new gameplay behaviour, a reward or PPO-architecture change, an obs/action contract change, or an acceptance-criteria change. The Orchestrator consults the originating domain agent and, where needed, Saad.
6. While a repair is open, the originating agent may take **independent** backlog tasks only. A task that depends on the repaired code waits for the accepted repair commit (safeguard 2).
7. Two agents never hold concurrent write scopes that overlap. The Orchestrator checks the "Writes" lists of open briefs before dispatch.

## 4. Handoff state machine

```
BRIEFED ─► IN_PROGRESS ─► SUBMITTED(report@commit) ─► IN_QA
IN_QA ─► QA_ACCEPT ─► [IN_EVAL ─► EVAL_ACCEPT] ─► GATE3 ─► INTEGRATED ─► RETURNED_TO_ORIGIN
IN_QA ─► QA_REJECT(defect handoff@commit) ─► IN_REPAIR(cycle n) ─► SUBMITTED ─► IN_QA
IN_REPAIR(n=3) or Bug-Fix escalation ─► ESCALATED ─► Orchestrator/Saad decision
any ─► BLOCKED_ON_SAAD (student decision)
```

Every arrow is a committed, pushed file. Each handoff header carries: task and handoff IDs; from/to agent; source branch and exact commit; consumed artifact path@commit (explicit acknowledgement line: `consumed: <path>@<sha>`); scope; acceptance criteria; tests and evidence (real result lines); findings and limitations; verdict; next action; student decision required (yes/no, never written by an agent).

**QA defect handoff** (new, `reports/<TASK>-qa-defects.md`): reviewed commit; each defect with id, severity, reproduction steps, failing test id (committed, failing or strict-xfail), expected vs actual behaviour, suspected files (advisory), and whether it touches a decision-reserved area.

## 5. GitHub conventions

- Branches (unchanged names): `task/<ID>` (Tech Lead), **`ml/<ID>`** (ML Agent), `gate/<ID>-qa`, `gate/<ID>-eval`, **`fix/<ID>-c<n>`** (Bug Fix, cycle n, from the QA defect-handoff commit), `seal/<ID>`, `experiment/*`. Never force-push, never delete.
- One GitHub issue per task (label `feature`, `ml`, `defect`, `eval`, `blocked-on-saad`), body links the brief; each handoff commit is posted as a comment.
- One **draft PR** per task into its integration line (`experiment/scroll` now), linking issue, reports and fix cycles; marked ready only at Gate 3. Saad merges anything into `main`.
- Official course repository: untouched until Saad approves formal role changes.

## 6. Parallel worktree strategy

- Each active implementation, repair or review gets its own worktree under `.claude/worktrees/` (as today) and its own branch.
- At most three writers at once (Tech Lead, ML Agent, Bug Fix), with disjoint write sets (section 2). Reviewers write only reports and tests in their own worktrees.
- Full-suite runs serialised where possible (each takes 7–13 min; parallel runs on this laptop drove the load average to about 130 on 2026-12-02 and nearly produced a false "hung" diagnosis). The Orchestrator staggers dispatch so at most two full suites run at once.
- Saad's playtest worktree (`.claude/worktrees/play-scroll`, ports 8000/8765) and the seal branch are never touched by workers.
- Finished workers' leftover servers and test processes are checked and stopped by the Orchestrator at each Gate 3.

## 7. Defect escalation policy

| Situation | Route |
| --- | --- |
| Implementation defect inside approved scope | QA → Bug Fix → QA (≤ 2 cycles) |
| Third failure on the same defect | Orchestrator, with all reports; Orchestrator may route to the domain agent or escalate to Saad |
| Fix needs design, reward, architecture, contract or criteria change | Bug Fix stops → Orchestrator → domain agent proposal → Saad |
| Defect in a sealed or held-out artifact | never repaired; Orchestrator → Evaluation Specialist → Saad |
| Defect found by Gate 2 | Evaluation Specialist writes the defect handoff in the QA format; same loop |
| Test needs editing to reflect an approved decision | not a defect; QA edits, citing the decision; Saad approves edits to established tests |

## 8. Existing evidence for the new roles (facts on record; whether it justifies a formal course role is Saad's call)

Both roles' first commits would be after 2026-12-02, so all dates below predate them.

**Bug Fix (repeated corrective cycles returned to the implementer).** 80 remote branches carry a `-fixN` suffix. Examples, each a QA or Gate 2 finding returned to the Tech Lead for a repair round:
- T41-fix4 (brief d86a298, 2026-12-02): Gate 2 F1, ledger key case bypass (`reports/T41-fix3-eval.md`@b292680).
- T41-fix5 (brief a0d83c3, 2026-12-02): QA-F1/F2, rename and `--test-paths` gaps (`reports/T41-fix4-qa.md`@4f05678).
- T41-fix3 (brief 2e594b3, 2026-12-01): QA-F1, refusal record blocks retry (`reports/T41-fix2-qa.md`@78db706).
- T08-fix2-fix1 (2026-11-25), T22-fix2, T20-fix2, T04-fix3, T10a-fix2: second- and third-level repair rounds.

**ML Agent (ML work done by the gameplay implementer, with repeated methodology corrections).**
- T07 PPO stack (391089f, 2026-11-24) → T07-fix1 "PPO stack corrections before the full training run" (e51dd12, 2026-11-24) → T16 "PPO pre-training polish" (c401200) → T17 (63ff5ea).
- T28 retraining plan by the Tech Lead (`reports/T28-tech-lead.md`@038789a, 2026-11-29); Gate 2 found three must-fixes (`reports/T28-fix4-eval.md`@31522d7, 2026-11-30), then five more after amendment (`reports/T28-fix4-prop-eval.md`@263ed10).
- T41 encoder change (`reports/T41-tech-lead.md`@1b3c44d, 2026-12-01) built by the Tech Lead.
- T09 held-out result 13 W 2 D 1 L, bar not met (`evaluation/RESULTS-T09.md`).

The Requirements Auditor should verify every link and date before any origin note is drafted. Agents never write the friction narrative or the "Why this agent" text for Saad.

## 9. Immediate backlog (proposed, all on `experiment/scroll` lines; no training)

| ID | Agent | Task | Depends on | Gate |
| --- | --- | --- | --- | --- |
| A1 | Orchestrator | Native definitions and procedures for `ml-agent`, `bug-fix`; routing edits to orchestrator/qa/tech-lead; `HANDOFF_PROTOCOL.md` v2 (defect handoff, state machine) | Saad approves this plan | QA review of the protocol docs |
| T43 | Tech Lead | Disguise-specialist baseline (`baseline-disguise`), baseline-4 unchanged, reuse macros/navigation; tests and recorded episodes showing distinct behaviour | A1 | QA, Gate 2 |
| T44 | Tech Lead | Weapon-retrieval specialist (`baseline-sword`) | T43 (shared files) | QA, Gate 2 |
| T45 | Tech Lead | Ambush/trap specialist (`baseline-trap`), if feasible: note `RIG_TRAP` is masked for PPO | T44 | QA, Gate 2 |
| M1 | ML Agent | PPO audit report (read-only): rewards, credit assignment, exploration, sample efficiency, opponent sampling, the known held-out gap; backlog entries with evidence/benefit/effort/risk/validation | A1 | Eval review |
| M2 | ML Agent | Configurable opponent sampling (baseline-4, specialists, snapshots) behind config; default reproduces the sealed config exactly | M1; T43 interface | QA, Gate 2 |
| M3 | ML Agent | Per-opponent training diagnostics (win/draw/loss, episode length, WAIT share per opponent) in logs | M2 | QA, Gate 2 |
| E1 | Evaluation Specialist | Revised training protocol for multi-opponent runs; new frozen-code provenance as a **new** seal line (`seal/T46`), never overwriting `aa2c0dd`; H7 untouched and run once for the final candidate only | M2, specialists accepted | Saad |
| B* | Bug Fix | QA-confirmed defects from the above | QA defect handoffs | QA |

`aa2c0dd` stays the training-ready fallback: if no revised protocol is approved by the cut-off, the approved single run (#183) on `aa2c0dd` remains available to Saad.

## 10. Revised schedule to G4 (Fri 2026-12-11)

Alpha (Wed 12-02), Beta (Fri 12-04) and Gold (Sat 12-05) are **not assumed moved**; Saad to confirm. Only G4 moved.

| Dates | Work | Exit |
| --- | --- | --- |
| Wed 12-02 – Thu 12-03 | A1 architecture; M1 audit; T43 start | Saad approves definitions; M1 report |
| Thu 12-03 – Sat 12-05 | T43, T44 through QA/Bug Fix; M2; Beta/Gold course items if not moved | specialists accepted; M2 accepted |
| Sun 12-06 – Mon 12-07 | T45 (if feasible); M3; E1 protocol; first authorised training iteration (Saad approves each) | per-opponent diagnostics on validation only |
| Tue 12-08 – Wed 12-09 | second iteration if justified; external playtests (two distinct players); final candidate frozen; one H7 run | H7 decision recorded |
| Thu 12-10 – Fri 12-11 | submission prep: final regression, docs, recording, CI; no new features | G4 |

Stable fallback throughout: `main` (graded build) and `experiment/scroll` at `aa2c0dd`.

## 11. Risk register

| Risk | Likelihood | Impact | Mitigation |
| --- | --- | --- | --- |
| Usage limits stop workers (hit 4 times since 11-30) | high | days lost | commit-as-you-go; stagger dispatch; Orchestrator resumes on reset |
| Parallel suites overload laptop | high | false failures | ≤ 2 suites at once; record load average |
| Branch drift between Tech Lead, ML and Bug Fix lines | medium | conflicts, duplicate defects | disjoint write sets; dependent work waits for accepted commits |
| H7 consumed by a weak candidate | medium | no final claim | H7 only for the final frozen candidate; iterate on tuning/validation only |
| Ground stratum empty in H7 (0 of 8) | certain | no ground claim | stated; validation/tuning carry ground diagnostics |
| Training runtime unknown | medium | iteration budget | first authorised run records step rate; plan second iteration from it |
| Formal course roles lack sufficient friction evidence | medium | G4 agent count | auditor verifies; Saad decides; ML Agent or Bug Fix only if evidence holds |
| Alpha/Beta/Gold still on original dates | unknown | conflicting priorities | Saad confirms |

## 12. Course production-agent requirements (G4)

G4 needs ≥ 3 production agents, ≥ 1 added from evidence with an origin note (two dated friction instances before its first commit), a three-role chain with two handoffs and student decisions, and one handoff-driven revision (`COURSE_ROLE_MAP.md`; `FINAL_REQUIREMENTS.md` §4). Proposed, pending Saad: (a) requirements-auditor verifies section 8's evidence; (b) Saad decides whether `ml` and/or `bugfix` become course roles (`python -m team add`) and writes the "Why this agent" text; (c) a natural chain: `ml` → `tech` → `qa` (opponent-sampling interface) or `qa` → `bugfix` → `qa`; (d) the native worker names the course role file as an input, as for tech/qa. Nothing in the official repository changes before Saad approves.

## 13. Migration plan

1. Saad approves this plan (or edits it). Record as a decision.
2. Orchestrator commits the native definitions and procedures (A1) on a branch, QA reviews them as documents, Saad approves the `.claude/agents/**` change (it is on the approval list), Orchestrator merges the orchestration records.
3. In-flight work keeps its current route: the seal line and any open T41/T42 items finish under today's protocol.
4. First tasks under the new routes: M1 and T43 in parallel (disjoint files).
5. The first QA rejection under the new route is the Bug Fix Agent's first task.
6. After one week, Orchestrator reports cycle counts and escalations so Saad can revise the two-cycle default.

> **Correction (2026-12-02, after AUD-ROLES `reports/AUD-ROLES-auditor.md`@1757027):** several §8 links are wrong (brief/doc commits cited as the work; 038789a is the world-window task; T10a-fix2 is a GDD relabel). Use the auditor report §3 for verified links.
