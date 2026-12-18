---
handoff_id: HO-G5-V2-tech-lead
task_id: G5-V2
date: 2026-12-18 02:30 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/G5-V2.md@791e3e7b
source_branch: task/G5-V2
source_commit: f1f1adab (game code and archive source); documentation commit is the tip of task/G5-V2
reviewed_commit: n/a
verdict: n/a
scope: include dev PR #108 in proposed successor release g5-final-v2; port, archive, docs, checks
next_action: QA Gate 1, then requirements-auditor rubric reassessment; Saad decides merge, tag, publish
student_decision_required: yes
---

# G5-V2: tech-lead report

Status: done (nothing merged, tagged or published)

## Work completed
1. Confirmed #108 is the only runtime change between `851241a` and `f1f1adab`: `git diff --name-only` outside `docs/` lists only the two workflows, `web/{index.html,main.js,online.js}`, `tools/web/build.py`, `tests/test_web_parity.py` (all #108), plus tracker, QA tests, `tools/release`, `tools/tracker`, README (docs). Nothing in `pop/ agents/ render/ server/ play.py`, weights, `pyproject.toml`, `uv.lock`.
2. Ported #108 unchanged: official branch `g5/pr108-port` from `62dd7ea`, `git diff --binary 851241a 4d6b6ac -- tools web tests | git apply --directory=game` (commit `a4b1fb3c`), plus the same for `.github` (official `game/.github/workflows/` has pages.yml and web-smoke.yml; commit `721fa1c7`). PR https://github.com/columbia-university-ai-games/final-saadsatter/pull/28, not merged.
3. Online origin: the Pages workflow passes repository variable `SHADOW_MASQUE_ONLINE_ORIGIN` as `--online-origin`. Its value now (read-only `gh api`, not a secret) is a temporary `trycloudflare.com` URL, which is the live page's `online-room-config`. The archive web zip is built with no origin: `content=""`, so Human vs Human shows "No online server is configured". No server URL was invented.
4. Archives: `build_archive.py --commit f1f1adab` (not `4d6b6ac`: that commit lacks the tracker and G5 docs, so the content check against official would list the tracker files as missing; `4d6b6ac` also builds identical web zip `d97d98f3`, source `b3f748ec...1af0`, if Saad prefers it). Two runs byte-identical. Content check against official port head: no runtime file differs; the 10 archive-only files are dev QA tests, `tools/release/build_archive.py`, one agent-session note; 4 doc files differ until docs are synced to official.
5. Docs: RELEASE_NOTES_G5 (new section 0, superseded note), G5_REPLAY_AND_INSTALL (update box), STATUS top block, new `g5/ISSUE1-FINAL.md` (the file existed only on orch/g5-release-records; section 9 verbatim, checked by diff), tracker CSVs regenerated with `--refresh-gh` (redaction test passes). AAR and Final Playtest Log untouched.

## Archive hashes (two runs identical)
```
29a3d8caece2ee0a65db2d415d9850d6488d9b331a5ffaf656fbefd19e4334c5  shadow-masque-f1f1ada-source.tar.gz
e7671f6e0a88cbde364e8bb703c4a56827a59091ca617393b9a5b2678fa014f8  shadow-masque-web-d97d98f3.zip
```

## Tests run
```
uv run --all-extras pytest -q   (f1f1adab tree, Python 3.13)
5091 passed, 71 skipped, 55 xfailed, 16 xpassed, 30 warnings in 990.84s (0:16:30)
```
Five fallback tests from the unpacked archive (`uv run --all-extras pytest -q -p no:cacheprovider <5 ids>`): `5 passed in 1.14s`.
Web zip: unzipped, served with `http.server`, loaded in Chrome via Playwright (`?` default Baseline Hunter): `state ready`, frames 7 to 44, console errors `[]`. The Human vs Human link rendering is covered by `test_hosted_human_button_opens_authoritative_lobby` (both with and without origin), which passed in the suite. I did not click through a live online room.
`tests/test_tracker_redaction.py` on the regenerated tracker: 4 passed. The suite ran before the docs commit; docs and tracker CSVs changed afterwards.

## Findings / for Saad
- Pages variable points at a quick-tunnel (`trycloudflare.com`) URL: the live "Human vs Human" link works only while that tunnel is up. Not a release artifact; decide whether to say so.
- Section 9 of ISSUE1-FINAL is verbatim and still says "`g5-final` release"; v2 wording is Saad's call.
- The official docs sync (release notes, replay, ISSUE tracker, tracker CSVs into official `game/`) is not done; PR #28 holds only the #108 port. Official-side `game/docs` tests differences (4 docs) remain until then.
- No QA or Eval exists for #108; this report reuses none and adds only the checks above. `tracker/` has no G5-V2 task row and `decisions.csv` lacks the 2026-12-17 post-audit decisions (they live on orch/g5-release-records).
- Official CI on PR #28: not read.

## Requested next action
Commit to review: tip of task/G5-V2 (docs) over game code `f1f1adab`; official PR #28 head `721fa1c79a437d995796ad03cebc3a2e24867bf1`
What changed: the hosted lobby link, the origin build option and their test (all PR #108 verbatim); release records for v2.
How to check it: `python3 tools/release/build_archive.py --commit f1f1adab --out <empty> --official <checkout of g5/pr108-port> --allow-doc-drift` twice and compare hashes; `git diff --name-only 851241a f1f1adab -- . ':!docs'`.
What I am unsure about: choice of f1f1adab over 4d6b6ac for the archive; tunnel origin; docs not yet in official.
Touches the knowledge boundary or AI seat: no
