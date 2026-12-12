---
handoff_id: HO-G4-LIVE-NEED-requirements-auditor
task_id: G4-LIVE-NEED
date: 2026-12-12 ET
from: requirements-auditor
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: tasks/G4-LIVE-NEED.md@f1aca68; reports/G4-LIVE-PLAN.md@a0e21a2 (eval/G4-LIVE-PLAN)
source_branch: audit/G4-LIVE-NEED
source_commit: f1aca68
reviewed_commit: n/a
verdict: n/a
scope: does any G4 requirement force a paid live LLM run, given the shipped rival is a local PPO policy
next_action: orchestrator puts the recommendation to Saad (decision on B)
student_decision_required: yes (confirm B stays unrun, or order the smoke)
---

# G4-LIVE-NEED: requirements-auditor report

Status: done. Read-only. No test suite, no paid call, no training.

## Answer

No requirement text I could read names an LLM or a paid call. Every "live" phrase is about the *in-game agent's current behaviour*, and the in-game agent is the PPO policy (#3). The strongest reading is that "live" means running the shipped agent now, not replaying old traces. Option A (local suite on the integrated RC, #312 A) meets that reading if it is reported honestly. A paid smoke (B) is a defensible extra, but not required by any text found. Recommendation: do not run B; disclose. Reasoning and the one residual risk are below.

## Exact requirement text

Sources: `inputs/FINAL_REQUIREMENTS.md`@f1aca68 (Saad's checklist, 2026-11-23, not course text); GDF reader `docs/gdf.md` in `columbia-university-ai-games/game-dev-f26`, main, read via `gh api` today; official repo `final-saadsatter` `team/README.md` and Gate decisions issue #1, read via `gh api` today.

1. FINAL_REQUIREMENTS §5, [R]: "Extend deterministic and repeated live-model evaluation suite. Run small live suite when models/prompts/tools/memory/permissions change and fuller suite before gates. Bound trials and spending; record model/config, outcomes, latency, cost and unavailable/failed runs. Replays are not current live evidence."
2. FINAL_REQUIREMENTS §6 G4, [R]: "Fuller live suite, revised encounter playtest, post-Alpha release playtest, triage and verified fixes; two distinct external players across gates." Also: "End-to-end playable game, deployed in-game AI, deterministic fallback, CI evidence, replay instructions and archived runnable release."
3. GDF reader, Gate 4 playbook (gdf.md l.234): "Complete budgeted live evaluation, release documentation, and the final configuration record." Evidence list (l.240): "evaluation harness and results ... Identify any accepted defects and the deterministic fallback."
4. GDF reader §5.2 / evaluation record (l.417): "For an agent evaluation, record case/suite; model/settings and configuration; permitted information/actions; baseline; trial and spending bounds; outcomes; invalid actions; latency/cost; unavailable or failed runs; traces; resulting decision. Use deterministic tests for rules and invariants and bounded live trials for current model behavior. A replay is evidence of a recorded run; current live performance requires current live evidence."
5. GDF reader G4 role text (l.242): BI summarizes "outcomes, failures, latency, cost, and the limits of the evidence"; the Signal Station example records "the tested model/configuration, including unavailable or failed runs, rather than displaying only successful conversations."
6. Course professor reply relayed by Saad (DECISIONS-2026-11-23 #3, verbatim): "Any trained or generative model can drive your in-game agent, including an RL policy you train yourself ... If you use an LLM in a fast game, put it on a slower timescale ... As long as you document and show your work, you should be good for the final."
7. Official `team/README.md`: G4 text covers production agents only (three agents, origin note, three-role chain, revision). It says nothing about live evaluation or model calls. Gate decisions issue #1: body only ("Course staff post each gate's decision here"); 0 comments at read time, so no staff decision on evaluation scope is visible there.
8. Local decisions in force: #8 "Try less than $1 for a smoke test" (effect recorded: "A smoke call happens only if an LLM component is built"); #146 "'Fuller live suite' = the local deterministic + PPO suite; any paid --live smoke stays under $1 total and needs Saad's go"; #312 A approved, B deferred, C held.

## Two readings

**Reading 1, "live" means any model run now, PPO included (A suffices).**
Support: texts 3 and 4 say "current model behavior", "current live evidence", "model/settings"; none says LLM or API. Text 6 names RL as an accepted in-game model. The PPO rival is a model whose behaviour can be run live (local, no provider). Cost is "N/A" and is recorded as such. Text 4's only exclusion is replays standing in for a current run; A is a fresh run on the release commit.
Risk: a reader who equates "live" with "provider call" finds only a 2026-10-26 trace for the legacy LLM, which is a replay by text 1. Mitigated by labelling cost/latency/provider rows N/A for PPO and not claiming an LLM was tested. A second risk is substantive: A runs the tuning scenarios TR-3 was selected on (#300), so it is regression/integrity evidence, not strength evidence. #312 A already requires saying so; text 5 ("limits of the evidence") also requires it. Missing unseen-start evidence (H7, option C, held) must be disclosed, not hidden.

**Reading 2, "live" means a paid provider call (B needed).**
Support: the checklist phrase "live-model" plus "spending" and "cost" are written from the G1 LLM-rival pitch (G1 budget basis was Haiku 4.5, up to $5). Saad's checklist is his own paraphrase, written before #3 changed the rival.
Against: that pitch was superseded by #3 and #8 and is recorded in GDD.md and CONFIGURATION.md as changed. "Bound trials and spending" is satisfied by a bound of $0 and a stated trial count. The generic reader text applies to whatever in-game agent a student has (its own examples are model timeouts, but it says "model/settings", not "provider").
Risk of running B: it tests the legacy single-player runner on S1 to S3, not the shipped duel, rival, hidden information or fallback (G4-LIVE-PLAN §1, §3), so it adds little evidence; it can be mistaken for strength evidence; it spends money (planning $0.28 to $0.55, under #8's $1) and needs a key and Saad's go. Risk of not running it: if staff read "live" as a provider call, G4 "fuller live suite" is arguable. I found no text saying so.

## Compliance rows (this question only)

| Section | Requirement (short) | Label | Status | Evidence | Gap |
| --- | --- | --- | --- | --- | --- |
| FINAL_REQ §5 | Repeated live-model suite, bounded, with config/outcomes/latency/cost/failures | [R] | PARTIAL | Plan only: `reports/G4-LIVE-PLAN.md`@a0e21a2 (eval/G4-LIVE-PLAN, not on main); #312 A approved. No run of the integrated RC on record at f1aca68 | Run A on the integrated RC; record config, rows, fallbacks, failures, replay result; cost and provider N/A |
| FINAL_REQ §6 G4 | Fuller live suite before the gate | [R] | PARTIAL | Same as above; #146 fixes the reading as local | Same; Saad's #146 is a student reading, not a staff ruling |
| GDF G4 | Budgeted live evaluation complete | [R] | PARTIAL | Same | Same, with a stated spending bound ($0 for PPO) |
| GDF §5.2 | Replay is not current live evidence | [R] | N/A to A | A is a fresh run; the 2026-10-26 LLM trace is a replay | Do not cite it as current |
| GDF G4 | Limits of evidence disclosed; failed/unavailable runs listed | [R] | MISSING | No G4 eval result exists yet | Disclose: tuning set is selection-informed (#300), TR-3 2 of 9 development criteria failed, no unseen-start evidence unless C is later approved |
| #8 / #146 | Paid smoke only with Saad's go, under $1 | [G1]/decision | N/A until ordered | No paid call recorded in the files I read | None |

## Recommendation for Saad

1. Do not run B. Nothing I could read requires a provider call, and B tests a path that is not the shipped game. Run A as #312 specifies.
2. Write the disclosure in the G4 evaluation record and Final Configuration in one block: shipped in-game agent is local PPO (#3); "live" evaluation here means a fresh local run of the shipped build; provider, tokens and cost are N/A; the legacy LLM path was last exercised 2026-10-26 and is not claimed current; A is a regression/integrity check on development scenarios; no unseen-start result unless C is approved after freeze.
3. Cheap hedge, your call: ask course staff (Gate decisions issue #1 or the instructor) one question, "For a PPO in-game agent, does 'budgeted live evaluation' mean a local run of the shipped policy?" No answer on record yet. If the answer is no, B (about $0.28 planning, under $1) is the fallback; it needs your go and a key.
4. Ordering: A is the only item that needs the RC pinned and the TR-3 hash checked first; B does not block anything and can be decided last.

## Contradictions and gaps

- FINAL_REQUIREMENTS §1 still carries the G1 LLM budget basis (Haiku, $5); GDD/CONFIGURATION record it as superseded by #3/#8. Not a conflict in force, but a reader of the checklist alone would expect LLM spend.
- CONFIGURATION.md l.171 says "Live ... AI vs scripted and AI vs AI duels" with a note that no live call is needed for the PPO rival; the same document therefore uses "live" for local runs. Consistent with reading 1.
- #8's recorded effect ("only if an LLM component is built") means B was conditional on an LLM component; none is built. Consistent with not running B.
- No staff ruling on this question exists in what I could read (issue #1 has no comments; `team/README.md` silent).

## Unverified

- The syllabus (not in the repos I read) may carry the exact G4 wording; I did not see it. The reader defers to it ("The syllabus supplies the exact timing and submission requirements").
- Current `PRICES` against the vendor page (not checked).

## Friction on record
None cited in this task.

## Tests run
None.
