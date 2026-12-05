---
handoff_id: HO-TOOL-X-qa
task_id: TOOL-X
date: 2026-12-05 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: reports/TOOL-X-tech-lead.md@0aed5df (task/TOOL-X); tasks/TOOL-X-qa.md@4669c7d
source_branch: gate/TOOL-X-qa
source_commit: see the final message (the commit adding this report, the defects handoff and the QA patch)
reviewed_commit: 0aed5df
verdict: REJECT
scope: Gate 1 for the course team-tool extension (TOOL-X.patch, fixture, design note); no game code in scope
next_action: Bug Fix Agent repairs QX-1, QX-2, QX-3 (defects handoff); QX-4 to QX-6 at the orchestrator's choice
student_decision_required: no
---

# TOOL-X: QA report

Status: done. Verdict: **REJECT** (two reproduced major defects against stated #221 criteria, one major unmet requirement).

## Work completed
Cloned the Tech Lead's official clone locally in scratchpad (remote removed, nothing pushed), reset to 939a445, applied `TOOL-X.patch` with `git am` (3 commits apply cleanly), ran the original suite from a `git archive` of 939a445 and the extended suite, diffed every changed check, ran validate and render on the fixture with both tools plus the CI render-then-diff step, resolved the fixture's evidence links against the dev repository, mapped the full #221 list to tests, and wrote 25 QA tests (6 reproduce defects).

## Paths
- `docs/final/orchestration/reports/TOOL-X-qa.md` (this report)
- `docs/final/orchestration/reports/TOOL-X-qa-defects.md` (defect handoff, `to: bug-fix`)
- `docs/final/orchestration/tooling/qa/TOOL-X-qa-tests.patch` (adds `tests/test_team_agents_qa.py`; applies on top of TOOL-X.patch; the 6 defect tests are `@unittest.expectedFailure`, which makes an unexpected pass fail the run, so Bug Fix must remove the decorator when the repair lands. Per QA procedure only QA un-xfails)
- Scratch: `/private/tmp/claude-501/s/244113509349/scratchpad/qa/` (base = 939a445 + TOOL-X + QA tests; orig = 939a445)

## Acceptance criteria -> evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Patch applies to official 939a445 | yes | `git am` of 3 commits, tree identical to TL's 2b6ccbd (`git diff 2b6ccbd` empty) |
| 2 | Original suite passes with extension reverted | yes | `Ran 113 tests ... OK` (git archive of 939a445) |
| 3 | Extended suite passes | yes | `Ran 142 tests ... OK` (113 original + 29 TL); with QA tests `Ran 167 tests ... OK (expected failures=6)` |
| 4 | Validate/render on fixture with both tools | yes | below |
| 5 | Render-then-diff CI check | yes | `render --today 2026-12-05`, commit, `render --today from-team-json`, `git add -N .; git diff --exit-code` printed no diff; `validate` rc=0 |
| 6 | Full #221 list covered | partly | table below: 12 covered by TL tests, 3 covered only by my added tests or by the original suite, and the three defect cases below are NOT met |
| 7 | #221 s4: custom agents in board, team.json, separate inventory in coverage map | partly | team.json: yes (`production_agents` key, absent without registry). Coverage map: rows `production-agent: <id>` appended to the same table after the eight role rows, labelled by prefix (acceptable, see QX-7 note). Board: **no** (QX-1) |
| 8 | No validation weakened | yes, with notes | diff review below |
| 9 | Fixture evidence links real; Saad-voiced fields blank | yes | below |
| 10 | Duplicate paths cannot inflate counts / agent files preserved | **no** | QX-2, QX-3 (and QX-4 to QX-6) |

### Full #221 list: coverage
| Case | Status | Test |
| --- | --- | --- |
| existing two-agent teams behave identically | covered | `NoRegistryTests.test_no_folder_changes_nothing`, `test_render_without_registry_has_no_new_output`, 113 original tests pass unmodified; mine: `test_retired_registration_leaves_validation_identical_to_no_registry` |
| predefined role registration still supported | covered by original suite only; I added | `A_Coverage.test_predefined_role_registration_via_other_roles_agent_line_still_counts` |
| custom ML Agent registers | covered | `CountingTests.test_active_agent_counts_once_with_its_origin_note` (id ml-agent) |
| custom Bug Fix registers | covered | `CountingTests.test_two_agents_count_separately` |
| custom agents count toward G4 minimum | covered | `test_active_agent_counts_...` (no floor warning); mine: `test_registered_agent_reaches_the_floor_with_two_role_agents`, `test_floor_not_met_without_the_registered_agent` |
| custom agents require valid origin notes | covered | `test_missing_origin_note_warns_then_errors_at_strict_date` |
| missing/invalid origin evidence rejected | covered | `test_origin_note_needs_two_links`; mine: zero links, wrong kind, note addressed to another agent |
| custom agents participate in handoffs | covered | `HandoffAndCoverageTests.test_handoff_may_name_a_registered_agent`, `test_unregistered_id_in_a_handoff_is_still_an_error` |
| duplicate identities and duplicate agent paths cannot inflate counts | **partly missing** | TL covers duplicate definition between registrations and vs other-roles. Not covered: path equal to a generated role file (QX-2), case variants (QX-4), symlinks (QX-6), self-reference (QX-5). Mine reproduce them |
| missing agent files rejected | covered | `test_definition_must_exist_inside_the_repository` |
| retired agents do not count | covered | `test_retired_agent_does_not_count_and_needs_no_origin_note`; mine: origin note to a retired agent inflates nothing |
| all eight roles still require coverage | covered | `test_registered_agent_does_not_satisfy_a_role_coverage_line` |
| generated files deterministic | covered | `test_render_is_deterministic_...`; mine: render twice stable, validate clean |
| rendering preserves independently authored agent files | **partly missing, defect** | TL: `test_render_never_deletes_a_registered_definition` uses a non-colliding name only. Mine `test_render_does_not_delete_a_registered_definition_of_an_unused_role_file` reproduces deletion (QX-3) |
| deadline-dependent behaviour deterministic | covered | warn-then-error test; mine `test_deadline_behaviour_is_a_pure_function_of_today` |
| existing invalid configurations remain invalid | covered by original suite only; I added | `test_existing_invalid_configs_stay_invalid_with_a_registry_present` |

## Tests run
Load average 3.9 at start (`uptime`). The dev repository's full suite was not run (instructed).
```
orig (git archive 939a445):  python3 -m unittest discover -s tests -p "test_team_*.py"
Ran 113 tests in 7.608s  OK
base (939a445 + TOOL-X.patch): same command
Ran 142 tests in 8.650s  OK
base + tests/test_team_agents_qa.py: same command
Ran 167 tests in 10.363s  OK (expected failures=6)
QA file alone, before xfail marks: Ran 25 tests ... FAILED (failures=6)   (QX-1..QX-6)
```
Fixture (copied `TOOL-X-fixture/{agent-team,.claude}` into a temp git repo with each tool's `team/`):
- original: `validate --today 2026-12-05` and `2026-12-17`: rc=1, `agents=2 origin_notes=0`, 4 "is not a role or person" errors, floor, 2 origin warnings. Same lines as `validate-original.txt`.
- extended: both dates rc=0, `agents=4 origin_notes=2`, no errors or warnings (matches `validate-extended.txt`).
- render: coverage map has `production-agent: bug-fix` and `production-agent: ml-agent` rows and `Agents: 4 of 3 by G4.`; team.json has `production_agents: [bug-fix, ml-agent]`. My rendered coverage-map and team.json equal the fixture's except `qa` status `tailored` vs `revised`; that column comes from git history (`team/status.py`), not from TOOL-X, and my temp repo has no history. Not a defect.

## Findings (reproduced)
Detail and reproductions are in `reports/TOOL-X-qa-defects.md`.
- **[major] QX-2** `team/agents.py:_check` (`taken` seeded only from other-roles `agent` paths) - a registration whose `definition` is a generated role file (`.claude/agents/team-qa.md`) counts as an extra agent although that file is already counted as the `qa` role. Reproduction: `tests/test_team_agents_qa.py::B_BreakIt::test_definition_may_not_be_a_generated_role_file`: with roles tech and qa added, registering `ml-agent` with that definition gives `agents=3`, `errors=[]`. Expected an error or count 2. This inflates the G4 count, which the brief says duplicate paths must not do.
- **[major] QX-3** `team/render.py` stale-file removal (`gone = [f"team-{r}" ...]`) - render deletes `.claude/agents/team-bi.md` even when a registered agent names it as its definition (bi not added). Reproduction: `test_render_does_not_delete_a_registered_definition_of_an_unused_role_file`. Expected the file preserved or render refused; actual deleted. Violates "rendering preserves independently authored agent files".
- **[major] QX-1** `team/board/template.html` has no `production_agents` handling; the board does not show registered agents (the TL disclosed this). #221 s4 lists the board. `test_board_template_draws_registered_agents`. Needs the orchestrator to confirm whether the board is in scope; QA treats the stated requirement as unmet.
- **[minor] QX-4** case variants: `.claude/agents/alpha.md` and `.../Alpha.md` pass the duplicate-definition check on a case-insensitive filesystem (macOS default) and count as two agents (`agents=4`). `test_case_variant_of_same_definition_counts_once`.
- **[minor] QX-5** a registration may name its own registry file (`agent-team/production-agents/self-ref.md`) as the agent definition and counts (`agents=3`). `test_definition_cannot_be_the_registration_file_itself`. No check that the definition is an agent file at all.
- **[minor] QX-6** a definition that is a symlink to a file outside the repository passes (the `..` check is lexical only). `test_definition_symlink_pointing_outside_the_repository`.
- **[cosmetic] QX-7** the inventory is rows in the same table as the eight roles (prefix `production-agent:`), plus the summary `Agents: 4 of 3 by G4`. Identified, but not a separate section; wording unclear. Orchestrator decision.

Unverified concerns: a retired origin note is now silently skipped where the original warned `origin note for 'x', which is not an added role` (not a weakening: the id is registered). Missing-definition is an error for the registry versus a warning for `agent <path>` lines (stricter, as the TL disclosed). Git history based statuses were not exercised with real history.

## Validation-weakening review (every changed check)
- `rep.agents`: adds `len(reg.active)`; role and external counts unchanged. Only valid, active registrations count.
- `known` and `ids`: gain registered ids only (`ids` gains retired ones too, so old handoffs stay valid). `ROLE_IDS`/`PEOPLE_IDS` untouched; role files still reject custom ids (tested).
- origin loop: `continue` for `to` in retired only; unregistered ids still warn.
- origin-note requirement loop: `known - STARTER_ROLES` now includes active registered ids, so registered agents need origin notes (stricter).
- floor check unchanged. `other-roles.md` coverage lines unchanged; a registration never satisfies one (tested).
No check was relaxed. The duplicate-path logic is the only gap (QX-2, QX-4 to QX-6).

## Fixture checks
Every evidence link resolved against the dev repository (git show at each sha): 53e7ece, 5f783d5, d5f51d4, a46dab4 (DECISIONS files, the cited line ranges contain the quoted text), 91aaa92, a518c71, da00e71 (T43 reports exist), and 9d50736 (2026-12-02 21:18 -0500, the ARCH-2 agent commit, matches the note). Not fetched from github.com (no network use); the URLs point at SaadSatter/shadow_masque, so they resolve only if that remote holds those shas. Saad-voiced sections read "Saad writes"; the origin notes' "Why this agent" carry a FIXTURE line plus real, dated quotes with links and no invented first-person text. `other-roles.md` first-person lines are from Saad's recorded decision (found in `DECISIONS-2026-11-26.md`), not new text.

## Known limitations / not checked
- GitHub Actions was not run; the CI steps were reproduced locally. The "Your tests" `uv` step needs the game folder, absent here.
- No Playwright (no browser build).
- Board rendering in a browser was not exercised (template has no hook).
- Dev repository full suite not run (instructed).
- Course acceptance of a modified tool is staff's decision.

## Unresolved findings
QX-1 to QX-7 above.

## Requested next action
Orchestrator: route `reports/TOOL-X-qa-defects.md` to the Bug Fix Agent for QX-1 to QX-3 (QX-4 to QX-6 optional; QX-7 and QX-1 scope are yours). Apply `tooling/qa/TOOL-X-qa-tests.patch` after TOOL-X.patch to get the tests.

## Student decision required
None from QA. (Whether to send the staff message and carry the extension stays with Saad, as in the TL report.)
