# Shadow Masque: tracker export (`tracker/`)

Exported 2026-12-17 for G5 (decisions #355 and #362; brief `docs/final/orchestration/tasks/G5-TRK.md`) from base
`g5/closure` @ e2b5098. The delivered game-code commit is dev `851241a`; this export does not change it.

**This is an export of the project's existing production tracking system, not a new tracker** (#355: "Do not
introduce a new tracker"). The system is Markdown records in the repository (`REVIEW_LOG.md`, `TRACKER.md`,
`DECISIONS-*`, task briefs, reports) plus GitHub pull requests and issues. The CSV files below flatten those records
so a reviewer can sort and filter them. Nothing in the CSVs is new information: each row is copied from a source
named in its `origin`, `source_file` or `raw_row` field.

## Files

| File | Rows | Source | Fields |
| --- | --- | --- | --- |
| `review_log.csv` | every dated row of `docs/final/orchestration/REVIEW_LOG.md` (the gate and records log, 2026-11-23 to 2026-12-17) | REVIEW_LOG.md | `line` (line in the source), `form`, `date`, `task`, `gate`, `reviewer`, `commit`, `verdict`, `evidence`, `follow_up`, `detail_after_gate`, `raw_row` |
| `tasks.csv` | the task rows of `docs/final/TRACKER.md` (T01 to T44, PT, TR, G4 and release rows) plus 13 post-Gold and G5 rows | TRACKER.md; post-Gold rows from REVIEW_LOG rows and briefs | `task`, `what`, `state`, `gates`, `decisions`, `evidence`, `section`, `origin` |
| `milestone_checks.csv` | the Alpha, Beta and Gold acceptance checks A1 to G3 (decision #140) | TRACKER.md | `id`, `acceptance_check`, `owner`, `due`, `depends_on`, `links_and_state_2026_11_28`, `milestone`, `origin` |
| `decisions.csv` | the decisions index, #1 to #362 | `docs/final/orchestration/DECISIONS-*.md` | `number`, `topic`, `saad_words_or_key_quote`, `reading_and_effect`, `source_file`, `line` |
| `dev_prs.csv`, `official_prs.csv` | every PR (open, merged, closed) | `gh pr list --state all` | `repo`, `number`, `title`, `state`, `author`, `created`, `merged`, `closed`, `merge_commit`, `base`, `head`, `url` |
| `dev_issues.csv`, `official_issues.csv` | every issue (open and closed) | `gh issue list --state all` | `repo`, `number`, `title`, `state`, `author`, `created`, `closed`, `labels`, `url` |
| `raw/*.json` | the unmodified `gh` JSON the PR and issue CSVs are built from | `gh` | as returned by `gh`, sorted by number |

Repositories: development `SaadSatter/shadow_masque` (public) and the official course repository
`columbia-university-ai-games/final-saadsatter` (private; its PRs #23 to #26 mirror the post-Gold dev PRs #103 to #107).

**Titles are redacted.** The title of PR #101 (development) and PR #22 (official) named the cold-start participant by
first name. In `raw/*_prs.json` and the PR CSVs it is replaced with `[participant]`; `tools/tracker/export.py` applies the
same redaction, so `--refresh-gh` cannot bring the name back. Numbers, URLs, dates and all other fields are unchanged.
The titles on GitHub and the Git history are not edited, so `raw/` is no longer the unmodified `gh` JSON for those two titles.

## Field notes

- **Decisions.** Numbers are the repository's. #115 does not appear in any decisions file (a gap in the numbering, not
  a lost row). #340 and #341 each appear twice, because the 2026-12-13 file records two different decisions under each
  number; both rows are kept, in file order. The 2026-12-17 rows (#346 to #362) are the orchestrator's index; the quotes
  in `DECISIONS-2026-12-17.md` win where they differ.
- **`review_log.csv` `form`.** The log has an eight-column form (date, task, gate, reviewer, commit, verdict, evidence,
  follow-up) used by 21 early rows, and many shorter or longer hand-written rows. Named columns are filled only for
  `form = full`. For every other row the whole row is in `raw_row`, and the cells after the gate are in
  `detail_after_gate` joined by ` | `. No cell is guessed into a column.
- **`tasks.csv` `state`.** The words are the repository's. An item is "done" only where a commit or a decision says so
  (TRACKER.md rule). Rows with `origin` = `tools/tracker/export.py POST_GOLD_ROWS` are the post-Gold rows added from
  REVIEW_LOG and the task briefs: TUT-1, TUT-1-c1, BL3, BL3-EVAL-1, SPK-DEATH, SPK-DEATH-c1, AI3, WEB-PARITY, then the
  G5 closure rows. The G5 rows (REL, TRK, QA-UI, P02) carry the state "brief committed", because that is all the
  records show at the base commit.
- **Reconciling states.** The 2026-11-28 task rows and Alpha, Beta and Gold tables in TRACKER.md are history
  (`TRACKER.md` says so in its status notes). Later rows and the REVIEW_LOG supersede them. The export does not rewrite
  them.
- **PRs.** `merge_commit` is the merge commit `gh` reports; it is blank for PRs not merged. Dev PRs #55 and #102 were closed
  unmerged (superseded; REVIEW_LOG records #55 as superseded by #61). Six dev PRs (#17, #25, #28, #31, #38, #41)
  are still open, as they were at export.
- **Official-repo issues.** Issue #1 ("Gate decisions") is open with no comments at the time of export.

## GitHub Projects

GitHub Projects holds nothing that this export misses, so no permission request is made (#355: "do not ... request
additional GitHub permissions unless necessary"). Evidence: (1) no document in the repository refers to a GitHub
Project as a tracker; the tracker is `docs/final/TRACKER.md` (decisions #6 and #10); (2) with the available token the
GraphQL query `viewer { projectsV2(first: 5) { totalCount } }` returns `0` for user `SaadSatter`; the token cannot read
projects. This is the only evidence about Projects: it was not possible to inspect an organisation-level Project, and
none is referenced anywhere in the records.

## Regenerate

```sh
python3 tools/tracker/export.py                 # rebuild the CSVs from the committed sources and raw/*.json
python3 tools/tracker/export.py --refresh-gh    # also re-fetch PRs and issues with gh (needs gh auth)
```

The script is standard-library Python, documentation tooling only, and has no clock or randomness. Run it from any
directory; it finds the repository root from its own location. After the GitHub merge of the G5 PRs, rerun with
`--refresh-gh` so the PR lists include them.

## Known limits

- The export is a snapshot (2026-12-17). PRs and issues created later are not in it until it is regenerated.
- The tracker CSV carries the weekly PPP and risk register only by reference: they stay in `docs/final/TRACKER.md` and
  `docs/final/PROJECT_PLAN.md`, because they are prose, and the PPP is Saad's own text.
- Post-Gold rows are summaries of REVIEW_LOG rows. Where a REVIEW_LOG row and a report differ, the REVIEW_LOG row (the
  orchestrator's gate record) is used and the report is named in `evidence`.
