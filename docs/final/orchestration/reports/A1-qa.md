---
handoff_id: HO-A1-qa
task_id: A1-QA
date: 2026-12-02
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/A1-QA.md@fb9a410 ; docs/final/orchestration/proposals/ARCH-2-agents-and-plan.md@b4f1d12 ; DECISIONS-2026-11-28.md rows 187-192@017eb00 ; orch/ARCH-2@9d50736 (no Tech Lead handoff exists for a documents task)
source_branch: gate/A1-qa
source_commit: 9d5073622e7acc66130a0cf4f8298b6322d2290e (base; this report is the only addition)
reviewed_commit: 9d5073622e7acc66130a0cf4f8298b6322d2290e
verdict: REJECT
---

# A1-QA: QA report on the ARCH-2 migration documents

Status: done. Documents review only. No tests written (none apply to prose), no suite run (per instruction). No reviewed file edited. `student_decision_required: no`.

## Summary

The new files (`ml-agent`, `bug-fix`, backlog, protocol v2) carry almost every approved rule. Two defects need fixing before Saad is asked to approve the `.claude/agents/**` change: decision #191's ban on expanding the PPO action interface for trap placement is written nowhere, and several existing files still state the old routing and the old "escalate to Saad after two failed fixes" rule, which contradict v2. Both are small documentation edits. Everything else is minor.

## Findings

Severity follows the QA procedure. Everything below is reproduced by reading the cited lines at 9d50736.

**F1 (major) #191 trap-action limit missing.** `.claude/agents/ml-agent.md` (the "Never:" paragraph) and `docs/final/orchestration/agents/ml-agent.md` section 4 forbid changing the observation/action contract only "without a brief citing Saad's approval". #191 is stricter: do not expand the PPO action interface to support trap placement without a separate proposal and Saad's approval. A case-insensitive grep for "trap" across the ml-agent files, the bug-fix files, `ML_BACKLOG.md`, `HANDOFF_PROTOCOL.md` and `agents/orchestrator.md` returns nothing. "T45 optional" is not recorded either. A generic brief could satisfy the existing wording. Expected: an explicit sentence in the ML Agent procedure and native definition (and in the Tech Lead scope note, since baselines and the contract are shared), plus a one-line note that T45 is optional. Actual: absent.

**F2 (major) Stale routing and escalation contradict v2.** The brief requires no contradiction between files. Reproduce by reading:
- `.claude/agents/qa.md:32` says "fixes go back through the orchestrator to the Tech Lead". v2 and the appended `agents/qa.md` section send REJECT to `bug-fix`.
- `docs/final/orchestration/agents/qa.md:67` and its section 1 (consumed path `<TASK-ID>-tech-lead.md`) assume a Tech Lead handoff. ML and repair handoffs are `<ID>-ml-agent.md` and `<ID>-fix-c<n>.md`. The `to: evaluation-specialist` rule keys off "the Tech Lead's handoff" only.
- `CLAUDE.md:39` ("Escalate to Saad after two failed fixes"), `.claude/agents/orchestrator.md:37` ("After two failed corrective attempts, stop and escalate to Saad") and `agents/orchestrator.md:183` (`-fix1` and `-fix2`, "ask him", "do not start -fix3 without his answer"): the proposal (section 3 rule 4, section 7) and v2 send the failure after two cycles to the orchestrator, who may route to the domain agent or then escalate. The new orchestrator section says "Escalate after two QA-Bug Fix cycles" without saying to whom. Two rules now apply to the same event, with different recipients and different branch naming (`<ID>-fix<n>` task briefs against `fix/<ID>-c<n>`).
- `docs/final/orchestration/README.md:25` (worker table) and its feature-cycle diagram (about lines 126-129: "tech-lead ... <ID>-fix<n> (at most 2, then escalate to Saad)") do not list `ml-agent` or `bug-fix`. README is outside the brief's file list, so this is a note, but it is the first document a new session reads.
Expected: one escalation rule, stated once, with the proposal's recipient (orchestrator, then Saad where needed), and the old text superseded or edited.

**F3 (minor) Evaluation Specialist not updated.** Proposal section 1 adds "review ML proposals before any training" to the Evaluation Specialist, and section 7 has Gate 2 write defect handoffs in the QA format. `bug-fix.md` accepts "a Gate 2 report in the same format", but no `evaluation-specialist` file mentions `ml-agent`, `bug-fix` or the defect-handoff format. The brief's file list omits it, so the omission may be deliberate. Say so, or add the sentence.

**F4 (minor) Write-set boundary not stated for the Tech Lead.** ML Agent's write set (`agents/rl/**` except weights, `tools/rl/**`) is clear. The Tech Lead addendum says it no longer owns `agents/rl/**` or `tools/rl/**` but does not state its own set (proposal section 2: `pop/ render/ web/ server/ play.py agents/*.py`). `agents/tech-lead.md:99` still lists "tools/rl/ training" in the layout. Disjointness holds on paper (`agents/rl/` against `agents/*.py`), but the orchestrator's "check open briefs' write sets" needs the Tech Lead's set written once. Shared files (`pop/observation.py`, `pop/interface.py`) are handled correctly as a Saad-gated interface.

**F5 (minor) Weights have no authorised writer.** Proposal section 2 allows `agents/rl/weights/**` "only with an authorised run". Both new agents say "never modify weights", so an approved training run has no owner for its output. Name who writes weights when Saad authorises a run.

**F6 (minor) ML investigation wording.** The procedure section 2 allows "zero-update trainer calls" and "short non-learning diagnostics", while the native definition says "never start any training run (even a smoke beyond existing tests)". Consistent in intent, but "beyond existing tests" and "zero-update trainer calls" leave room. Also section 2.1 says "no brief needed beyond an investigation task", whereas #189 says the ML Agent may investigate independently. Pick one reading.

**F7 (minor) Template and header.** `reports/_TEMPLATE.md` `from:` and `to:` enumerations omit `ml-agent` and `bug-fix`, and the template lacks `scope`, `next_action` and `student_decision_required`, which v2 says every header carries. The "un-xfail tests the repair made pass" step in `agents/qa.md` should say "QA's own strict-xfail tests", so it does not read as permission to edit established tests (Saad approves those edits).

**F8 (minor, note) #190 not in QA's own procedure.** One full suite at a time appears in the protocol, orchestrator, ML Agent and Bug Fix texts, but not in `agents/qa.md`, whose workers run the full suite.

**Process note.** `.claude/agents/**` and `CLAUDE.md` edits are on the owner-approval list; the branch is not yet approved, so this is correct as a proposal only.

## Acceptance criteria -> evidence

| # | Criterion (from the brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Every approved rule and adjustment present (#187-#192) | Partly | #187 routes, two cycles, worktrees, issue and draft PR, consumed refs: present (protocol v2, new procedures). #188 expansion: present (`bug-fix.md` section 3, orchestrator section). #189: present (`ml-agent.md` sections 2, 4; wording F6). #190: present (v2, orchestrator; F8). #191 first half (training iteration 12-05/06) is schedule, not a role-file rule; second half missing (F1). #192 is housekeeping and schedule; role-file items not applicable |
| 2 | No contradiction with AGENTS.md, course QA rule, existing decisions | Met, except F2 | QA still never edits production code (`agents/qa.md`, `.claude/agents/qa.md`); no hidden-information or paid-call conflict; held-out and `aa2c0dd` preserved. Conflict with the existing escalate-to-Saad rule: F2 |
| 3 | No contradiction between files | Not met | F2 |
| 4 | Write sets disjoint | Met, with note | `agents/rl/**`, `tools/rl/**` (ML Agent) against `pop/ render/ ...` and `agents/*.py` (Tech Lead); Bug Fix limited to named files; F4, F5 |
| 5 | Bug Fix limits: no test weakening, held-out, training, self-approval, expansion #188, escalation | Met | `.claude/agents/bug-fix.md` and `agents/bug-fix.md` sections 1-3: no remove/skip/xfail/weaken/edit tests; no `evaluation/heldout/**`, sealed files, weights; no training, paid calls, merge, force-push; "approving your own repair" forbidden; `expansion-requested` with orchestrator approval for ordinary expansions and Saad for design, architecture, reward, interface, criteria; escalation list present; two-cycle limit present |
| 6 | ML Agent limits (#189; no training, H7, claims) | Met, with note | No training without Saad naming that exact run; no H6/H7 or `heldout/`; "No performance claims"; material methodology changes are proposals for Saad; backlog separates demonstrated and speculative entries; F6 |
| 7 | Concurrency (#190) | Met | `HANDOFF_PROTOCOL.md` v2 "Concurrency" (three writers upper bound, one full suite, none during training unless coordinated, targeted tests when load allows); `agents/orchestrator.md` ARCH-2 section; the proposal's "two suites" is correctly superseded |
| 8 | Trap action not expanded (#191) | Not met | F1 |

## Not checked

No tests or suite (documents only, as instructed). `.claude/settings.json` has no per-agent entries (grep found none), so no permission change was needed. I did not verify the proposal's section 8 evidence (the requirements-auditor's job under #192). I did not read the whole orchestrator procedure beyond the escalation text and the new section.

## Next action

Orchestrator routes F1 and F2 (and preferably F3 to F7) to a documentation fix on `orch/ARCH-2`, then asks for a short re-check. No tests were added, so no failing-test handoff is needed. This is a documents task before the Bug Fix agent exists, so the repair goes to whoever wrote the documents.

## Re-check at ed3b40e (diff 9d50736..ed3b40e)

Re-check verdict: **ACCEPT WITH NOTES**. Documents only; no suite run; reviewed files not edited. consumed: `docs/final/orchestration/reports/A1-qa.md@5a6abcc` (my own first report) and `orch/ARCH-2@ed3b40e`.

| Finding | Status at ed3b40e | Evidence |
| --- | --- | --- |
| F1 trap (#191) | Fixed | Sentence "never expand the PPO action interface for trap placement (`RIG_TRAP` stays masked) without a separate proposal and Saad's approval" is in `.claude/agents/ml-agent.md:37`, `agents/ml-agent.md` and `agents/orchestrator.md`; T45 optional stated |
| F2 escalation and routing | Mostly fixed | `CLAUDE.md:38`, `.claude/agents/orchestrator.md:37` and `agents/orchestrator.md:183` now say the same thing: two failed QA-Bug Fix cycles, stop, evidence to Saad. `.claude/agents/qa.md` now routes REJECT to a Bug Fix defect handoff. `agents/qa.md` consumed path accepts `tech-lead\|ml-agent\|fix-cN`. README worker table lists `ml-agent` and `bug-fix`. Leftovers: see R1 |
| F3 evaluation-specialist | Fixed | Both evaluation-specialist files carry the ARCH-2 paragraph (ML proposals before training; Gate 2 defects in QA format to Bug Fix) |
| F4 Tech Lead write set | Fixed | `agents/tech-lead.md` states `pop/**`, `render/**`, `web/**`, `server/**`, `play.py`, `agents/*.py`, `tools/` except `tools/rl/**` and `tools/eval/**`; disjoint from ML Agent |
| F5 weights | Fixed in procedure, see R3 | `agents/ml-agent.md` "Weights (F5)" names the ML Agent as writer only during a Saad-approved run |
| F6 investigation wording | Half fixed | "No learning run" is defined as no optimiser step (`max_iters=0`, `total_seconds=0`, fixed or random rollouts). The "no brief needed beyond an investigation task" phrase (`agents/ml-agent.md:17`) and "beyond existing tests" (`.claude/agents/ml-agent.md:27`) are unchanged (R4) |
| F7 template, un-xfail | Template fixed; un-xfail not | `_TEMPLATE.md` now lists `ml-agent`, `bug-fix`, `scope`, `next_action`, `student_decision_required`. `agents/qa.md:95` still says "un-xfail tests that the repair made pass" without "your own" (R5) |
| F8 #190 in QA | Fixed | `agents/qa.md` now has the one-full-suite and load-average line |

### Remaining notes (none blocks; all minor)

- **R1** Pre-v2 text still describes the old route and is not marked superseded: `HANDOFF_PROTOCOL.md:43-45` (REJECT becomes `tasks/<ID>-fix<n>.md` "for the Tech Lead"), `README.md:132` and `149-150` (`<ID>-fix<n>`), `agents/orchestrator.md:81` (step 10 writes `<TASK-ID>-fix<n>`), `agents/qa.md:67` (`to:` keyed to "the Tech Lead's handoff"). The escalation recipient is now consistent everywhere (Saad), so the only conflict is who receives a REJECT. The v2 section is dated and later in the file, which makes the intent readable, but one line "superseded for ARCH-2 routes by v2" at each place would remove the ambiguity.
- **R2** Wording: `agents/qa.md:95` says a third failure "is reported to the orchestrator", and v2 says "the orchestrator escalates". Compatible with Saad-escalation; no action needed.
- **R3** `.claude/agents/ml-agent.md:29` still says flatly "Never ... modify `agents/rl/weights/**`", while the procedure now allows it during an approved run named in the brief. The native definition is stricter and the brief would override it, so safe, but align it ("unless the brief for a Saad-approved run names you").
- **R4** F6 residue as above.
- **R5** F7 residue as above.
- Fresh grep for "two failed", "failed fixes", "goes back", "back to the Tech Lead", "at most 2": the only remaining hits are R1 items and the README diagram line 132 "at most 2, then escalate to Saad", which now agrees with the rule.

Acceptance criteria 1, 3 and 8 move to Met (3 with R1). F1 and F2 majors are cleared. No new defect handoff is needed.
