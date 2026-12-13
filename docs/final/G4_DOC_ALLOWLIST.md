# G4 documentation-only allowlist (task G4-PUB, decisions #339, #340, #341)

Written 2026-12-13, before any other change in the two publication PRs. Both `gold` tags stay frozen (development
`eb997e601fb676e5cc77caccb87e4e5129586c1c`, official `f5c2cc064372c4e64ae502b97bb06498396e8bf8`). Every changed path in both
PRs is checked against this list, and the result is in `orchestration/reports/G4-PUB-tech-lead.md`.

## Allowed path patterns

Development repository (`SaadSatter/shadow_masque`):

| Pattern | Why |
| --- | --- |
| `docs/final/**/*.md` | documentation, orchestration records, reports, drafts |
| `README.md` | the root README |
| `agent-config.json` | descriptive fields only (status note, descriptions, limitations lists, agent_team entries); no `limits` number, weight path, hash or command may change |
| `docs/final/orchestration/evidence-artifacts.tsv` | one named record file (a tab-separated index of evidence artifacts, no runtime reader); not matched by `*.md`, so it is listed by name. Added by the orchestrator on `main` (2683978); it is the only non-Markdown file under `docs/` that differs from `gold` |

Official repository (`columbia-university-ai-games/final-saadsatter`), in addition:

| Pattern | Why |
| --- | --- |
| `README.md` (root) | the G4 deliverable index |
| `agent-team/**` | hand-written course documentation (the tool's generated files are not edited) |
| `game/<any allowed development path above>` | copies of documentation files only, and only those that differ from `gold` |

## Approved non-documentation exception (decision #342)

- `tests/test_TR3_WIRE.py`: one line only, adding `--abbrev=7` to the `git log` call in `test_the_engine_in_the_protocol_is_the_last_commit_that_changed_pop` (fix/G4-ABBREV-c1, 5aa0ab4). This is an approved test fix, not documentation. It changes no runtime code, weights, results or artifacts. It applies to the development repository only. The official `game/tests/` stays identical to `gold`.

## Explicitly forbidden

No path under, or equal to, any of these may change in either PR:

- `pop/` (engine), `agents/` (controllers, baseline, `agents/rl/`, any weights; any `*.npz` or `*.json` under `agents/`)
- `render/`, `server/`, `web/`, `play.py`, `sm_playtest.py`, `play_text.py`, `evaluate.py`, `audit.py`
- `tools/`, `tests/`, `ci/`, `evaluation/` (including `evaluation/results/`)
- `assets/` (art and manifests), `rival_weights/` (the TR-3 weights), `traces/`
- `.github/` (workflows), `.claude/`, `.codex/`, `AGENTS.md`, `CLAUDE.md`, `EVALUATION.md`, `AGENT-TEAM.md`
- `pyproject.toml`, `uv.lock`
- anything under `web/` that the build packs, `game.zip`, `manifest.json`, `SHA256SUMS`, the source archive, release assets
- any other file that is code, data, a model weight, an image, or a build artifact, and any generated course file (`team.json`, `board.html`,
  `coverage-map.md`, `team/` in the official repository)
- in the official repository: `game/` files that are not documentation, and the official `.github/`, `team/`, `tests/`

## Checks that go with the list

1. `git diff --name-only <base> <head>` for each PR, each path matched against the patterns above (a scratch script, not committed).
2. Development: `git diff --name-only gold <head>` touches only allowlisted paths; `tools/web/build.py` builds the same `manifest.json` and `game.zip` as the release.
3. Official: `git diff --name-only f5c2cc0 <head> -- game` touches only allowlisted paths; `diff -rq` of `game/` against the development `gold` tree lists only
   allowlisted documentation files.
