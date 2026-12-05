# TOOL-X design: production-agent registry for the course team tool

Task TOOL-X, decision #221. Clone base: official `columbia-university-ai-games/final-saadsatter` `main` **939a445** (PR #6, "G4 dates fix", the professor's most recent deadline and test fix, 2026-12-05 04:00Z). Branch `tooling/custom-agents` in a scratchpad clone (3 commits: 7c90fad tests, dd54f0d implementation, 2b6ccbd README). I found no separate template repository visible to this account: `columbia-university-ai-games` lists only `game-dev-f26` (no `team/` folder) and the per-student `final-*` repositories, so the official repository's `main` is the latest tool revision I could read. I did not read other students' repositories. The clone's push URL is disabled; nothing was pushed.

## 1. Inventory: where the eight ids are enforced (939a445)

| # | Point | file:line | What it does with the ids |
| --- | --- | --- | --- |
| 1 | the list | `team/workspace.py:11-12` | `ROLE_IDS` (eight) and `STARTER_ROLES` (`tech`, `qa`) |
| 2 | `init` | `workspace.py:57-59` | copies starter role files; writes one `other-roles.md` line per other role |
| 3 | `add <role>` | `workspace.py:65-66` | rejects any id not in `ROLE_IDS`; copies `defaults/roles/<id>.md` and writes an origin note |
| 4 | role-file id | `validate.py:137` | `id` must be in `ROLE_IDS`, and `:140` must equal the file stem |
| 5 | `other-roles.md` line | `validate.py:170` (regex `[\w-]+`), `:174-176` | id not in `ROLE_IDS` gives a warning and the line is dropped, not counted |
| 6 | coverage of all eight | `validate.py:191-193` | every role needs a role file or a line (warning, error from 2026-12-17) |
| 7 | counting | `validate.py:196-197` | `rep.agents = role files (not_used excluded) + other-roles "agent <path>" lines`; `known` = same ids |
| 8 | handoff ids | `validate.py:119` (`ids`), `:212-213` | `from` and `to` must be a role id or `student`/`instructor`, else error |
| 9 | role lanes | `validate.py:91` | `expects.from` / `delivers.to` must be in `ids` |
| 10 | origin notes | `validate.py:219-220` | `to` must be in `known`, else warning "not an added role" and the note is not counted |
| 11 | origin requirement | `validate.py:227-234` | every `known` id outside the starters needs a note with two links |
| 12 | floor | `validate.py:248-250` | `agents < 3 or origin_notes < 1` |
| 13 | render, coverage rows | `render.py:119, 147, 167` | one row per `ROLE_IDS` entry; `others_val` regex `\w+` at `:77-78` (cannot read a hyphenated id) |
| 14 | render, stale files | `render.py:201` | deletes `team-<id>` files only for the eight ids |
| 15 | render, summary line | `render.py:213` | "Agents: N of 3 ... Origin notes: M of 1" from `rep` |
| 16 | team.json / board | `render.py:140-156` | `roles` (role files), `others` (eight minus role files); board template reads this blob |
| 17 | status | `status.py:34-57` | classifies a role file from handoffs whose `from` is its id |
| 18 | serve | `serve.py:83` | only role files for the eight ids are editable |
| 19 | CI | `.github/workflows/final.yml` | `unittest discover test_team_*.py`, `validate`, `render --today from-team-json`, diff check |
| 20 | tests | `tests/test_team_{validate,render,workspace,serve,defaults,fm,ci}.py` | 113 tests at 939a445 |

The only way to add a counted agent in the unextended tool is a role file or an `other-roles.md` line under one of the eight ids (so a ninth agent cannot be recorded, and a handoff naming it is an error). That is the limitation the G4-PKG-r1 audit described.

## 2. The format

`agent-team/production-agents/<id>.md`, front matter parsed by the existing `team/fm.py`:

```
---
kind: production-agent
id: bug-fix
name: "Bug Fix Agent"
definition: .claude/agents/bug-fix.md
status: active            # active | retired
covers: []                # zero or more of the eight role ids
---
## Responsibilities
...
```

Rules (all enforced, all errors unless stated; `team/agents.py`):

- `kind`, `id`, `name`, `definition`, `status` required; `kind` is `production-agent`.
- `id`: lowercase letters, digits, hyphens; not one of the eight role ids or `student`/`instructor`; equals the file name. So an agent can never be added under, or collide with, a role id.
- `definition`: relative path inside the repository; the file must exist; no two agents, and no `other-roles.md` `agent <path>` line, may name the same file. This is what stops duplicate inflation.
- `covers`: each entry in the eight role ids.
- Origin note: an active agent needs `handoffs/*.md` with `kind: origin`, `to: <id>`, and two links in "Why this agent" (the existing rule, same warning-then-error timing).
- Handoff `from`/`to` may name any registered id (active or retired). An unregistered id is still an error.
- A retired agent is not counted, needs no origin note, and keeps its history valid.
- Counting: `agents = role files + other-roles agent lines + active registered agents`.
- Which Markdown counts: only files directly inside `production-agents/` other than `README.md` and `_*.md`, and those must be valid. Markdown elsewhere (including the definition files in `.claude/agents/`, notes, subfolders) is never counted.
- Render: a separate "Production agents" section of the coverage map after the eight-row table (c1, QX-7), a block on the board (c1, QX-1), `Covered by` of each covered role gains "; production agent: <id>", `team.json` gains `production_agents`, no assistant files are written for it, and the definition file is never deleted. The eight-row coverage table and the three-agent floor wording are unchanged.

## 3. Before and after (fixture: Tech Lead, QA, ML Agent, Bug Fix; real evidence links only)

Same files, `python -m team validate --today 2026-12-17` (`TOOL-X-fixture/validate-original.txt`, `validate-extended.txt`):

| | original 939a445 | extended |
| --- | --- | --- |
| result | rc=1; 4 errors ("'bug-fix' is not a role or person" x3 and 'ml-agent' x1), 2 "origin note ... not an added role", floor error | no errors, no warnings |
| counted | `agents=2 origin_notes=0` | `agents=4 origin_notes=2` |
| coverage map | not rendered (render refuses on errors) | 8 role rows, then a separate "Production agents" section with 2 `production-agent:` rows; `bi` row says "student; production agent: ml-agent"; "Agents: 4 of 3 by G4. Origin notes: 2 of 1 by G4." |

The fixture's origin notes carry only the links G4-PKG and G4-PKG-r1 verified; every sentence that must be Saad's reads "Saad writes". Its three T43 chain notes cite shas `da00e71`, `91aaa92`, `a518c71`; the fixture is evidence of the format, not an assertion about Saad's decisions.

## 4. Backward compatibility

- No `production-agents/` folder: `validate` and `render` output is byte-identical (test `NoRegistryTests`; `team.json` gains no key). All 113 original tests pass unchanged against the extended code. With a registry, `team.json`, the board and the coverage map change (section 2); the eight-row table does not.
- No existing check was weakened. The eight role ids remain mandatory coverage (test: a registered agent covering `bi` does not remove the missing-`bi`-line error). The floor is unchanged. Role files may not use a custom id (`id 'ml-agent' is not a role id`). The strict date is unchanged. The new checks only add errors (for example a missing definition file is an error, where the older `agent <path>` line only warns).
- `python -m team add` is unchanged (still the eight roles). There is no `add-agent` command: files are written by hand; adding the command is a small follow-up.
- `serve` is unchanged. Repair cycle 1 (QX-1) adds a labelled "Production agents" block to the board template, drawn from `production_agents`. A definition may not be a render-owned `team-*` file, a hard link or symlink to one (same inode; c2, QX-8), inside `agent-team/`, outside the repository (symlinks resolved), or the same file as another agent by case or identity (QX-2 to QX-6); render never removes a registered definition.
- Residual risk: a team that already has a `production-agents/` folder of its own would now see its files validated. This is unlikely, and the folder name is a one-line constant in `team/agents.py`.

## 5. Why extension, not bypass

The audit's alternatives all leave the agent out of the tool: F12/F13 (companion files the tool never reads) are honest but invisible to the counts, map and board; F1/F9 (filing under `release`) mislabel the agent. Both depend on the tool ignoring files, which is a bypass. The extension changes the one hard-coded list, keeps every check on it, and makes the extra agents first-class: validated, counted once, mapped and handoff-addressable. It is 133 new lines in one module plus a 17-line change in `validate.py` and `render.py` (about 5 net deletions), well inside the timebox, and not a substantial architectural change.

## 6. Not done / open

- The pasted directive's section 5 test list was not available to me; tests derive from the decision row 221 text in `DECISIONS-2026-11-28.md`. If section 5 names a case not listed in the report, it is not covered.
- No edit to the official CI workflow or `serve` (the board template gained the c1 block). No contact with course staff; Saad decides whether to send `TOOL-X-staff-message.md`.
- Limits (disclosed in the staff message): revision tracking for production agents is manual (`revised` is for role files only); the permissions, outputs and approval-boundary columns are `n/a` for them; neither tool checks Student decisions, the chain or origin-evidence dates; a definition may name any in-repo file, so the count does not prove an agent exists (the original `agent <path>` line is weaker still: a missing file only warns).
- README versus validator: `agent <path>` counts an outside agent, but handoffs may name only roles and people, so it cannot appear in a chain. The extension closes this for registered ids.
- Tests (c2): the patch adds 38 (29 + 6 + 3 for QX-8); QA adds 25 + 12 in separate patches; 113 + 38 + 37 = 188.
- The fixture's ML Agent has `covers: []` (c2): it is not a BI analyst, so the `bi` row reads "student".
- The extension is the instructor's tool; whether it may be used for grading is theirs to decide.
