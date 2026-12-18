---
handoff_id: HO-G5-V2-qa
task_id: G5-V2
date: 2026-12-18
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/G5-V2-tech-lead.md@5478e55d
reviewed_commit: 5478e55d (docs tip) over game code f1f1adab
verdict: ACCEPT WITH NOTES
student_decision_required: yes
---

# G5-V2 QA (Gate 1, includes the first QA of PR #108)

Verdict: **ACCEPT WITH NOTES.** No code defect found. Notes are documentation staleness and one hosting caveat.

| # | Criterion | Result | Evidence |
| --- | --- | --- | --- |
| 1 | `851241a..f1f1adab` runtime diff is exactly #108 | Met | Outside `docs/`: pages.yml, web-smoke.yml, tools/web/build.py, web/{index.html,main.js,online.js}, tests/test_web_parity.py are exactly the `851241a..4d6b6ac` set; `4d6b6ac..f1f1adab` touches none of web/, tools/web, .github, pop, agents, render, server, play.py. The rest is README, tracker, QA tests, tools/release, tools/tracker (docs support). |
| 2 | #108 code review | Met | See below. |
| 3 | Official PR #28 equals dev | Met (CI pending) | Head `9c83e928` (report cites older `721fa1c`). `diff -r` of dev `f1f1adab` vs `game/` at that head: no runtime file differs; differences are only docs (G5_REPLAY_AND_INSTALL, RELEASE_NOTES_G5, STATUS), tracker files, the 8 dev-only QA tests and `tools/release`. `gh pr checks 28`: one check, "Agent team and your tests", **pending** (run 50227516044). Not yet green. |
| 4 | Archive rebuild | Met | `build_archive.py --commit f1f1adab --official <PR28 head> --allow-doc-drift`: source `29a3d8caece2ee0a65db2d415d9850d6488d9b331a5ffaf656fbefd19e4334c5`, web `e7671f6e0a88cbde364e8bb703c4a56827a59091ca617393b9a5b2678fa014f8`, web build `d97d98f3`. Both match the claimed hashes; `shasum -a 256 -c SHA256SUMS` OK. |
| 5 | Regression from unpacked archive | Met | 5 fallback tests: `5 passed in 1.20s`. Web/room tests (test_web_parity, web_build, web_js, online_web, web_bridge, online_rooms, online_rooms_fix1, web_parity_qa): `126 passed, 1 skipped, 1 failed`; the failure `test_web_build.py::test_dist_is_gitignored` is only because an unpacked archive has no `.git`; the same test passes in the git worktree (`1 passed`). I did not rerun the 16-minute full suite; I rely on the tech lead's `5091 passed` (not independently reproduced). |
| 6 | Web zip static load | Met | Unzipped, served over `http.server`, loaded in system Chrome (Playwright): page renders build `d97d98f3`, mode list shows "Human vs Human is unavailable. No online server is configured.", console/page errors `[]`; `online-room-config content=""`; `node --check` on main.js and online.js passes; no `trycloudflare` string in the zip. Pyodide loads from CDN, so this needs internet. |
| 7 | Docs accurate; AAR and Final Playtest Log unchanged | Met with notes | `git diff f1f1adab 5478e55d` on `docs/final/AAR.md` and `docs/final/playtest/` is empty. Hashes in release notes, replay page and ISSUE1-FINAL match my rebuild. Section 9 of ISSUE1-FINAL is the previously approved text. Notes N1 and N2 below. |

## #108 code review
- `tools/web/build.py` `online_room_url`: accepts only an `https` origin with host, no userinfo, path (other than `/`), query, fragment, whitespace or backslash; output is `html.escape`d into a meta tag; empty origin yields empty content. Safe against injection and open-link abuse by construction (the origin comes from a repo Actions variable, not a secret).
- `web/main.js`: the Human vs Human mode becomes a plain link to `<origin>/?mode=human` (escaped via `esc`) or a text notice; no `?play=human` local path remains, which is the intended change. `web/online.js`: `?mode=human` only presets the client-side lobby choice to "human"; it cannot select a rival policy. No new messages, no state is sent or received; clients keep sending intents only, and per-seat observations are unchanged (server/, pop/ untouched).
- Workflows: pages.yml passes `vars.SHADOW_MASQUE_ONLINE_ORIGIN` (a variable, not a secret) as `--online-origin "$VAR"`; web-smoke uses `https://rooms.example.com` (placeholder). No hardcoded tunnel or key in code or workflows (`grep trycloudflare` hits only docs, tracker and the existing `server/__main__.py` message text).
- Existing test edit `tests/test_web_parity.py`: PICK_HARNESS gained a `roomUrl` argument and returns `modes` HTML; one new test `test_hosted_human_button_opens_authoritative_lobby` (with and without origin). It strengthens rather than weakens; no assertion removed. Passes in the archive run.

## Findings
- **N1 (Low, docs):** release notes section 0 and ISSUE1-FINAL cite PR #28 port head `721fa1c`; the current head is `9c83e928` (docs sync added). Update or say "head at time of writing". The release notes' content-check counts (2205 in `game/`, 4 differing docs) are likewise from the earlier head; against `9c83e928` the tool reports 2208 in `game/`, 8 differ, and still lists tracker CSVs (`dev_prs.csv`, etc.) as drift, because the official tracker is newer than the archive's. No runtime file differs either way. Re-run the content check after the final docs sync.
- **N2 (Medium for sequencing):** official CI on PR #28 is still pending, so "CI green" is not yet claimable; ISSUE1-FINAL must not state it until it passes.
- **N3 (Info, hosting):** the live page's Human vs Human link depends on a temporary `trycloudflare.com` tunnel variable; the archived zip has none by design. Already disclosed in the release notes. The live build `fc7b14e1` differs from the archived `d97d98f3` by that variable only.
- **N4 (Info):** I did not exercise a live online room (needs a tunnel and two browsers); the link rendering is covered by the parity test and the static load above.

No images committed. No production code or existing tests edited.

---

## Addendum, round 2 (docs only), reviewed dev aa105692 vs 5478e55d and official PR #28 head 05abe2a3 vs 9c83e928

Verdict: ACCEPT WITH NOTES.

| Check | Result |
| --- | --- |
| README online steps match `ONLINE_PLAY.md`, nothing invented | Met. Install cloudflared (brew on macOS, no account), `uv run --extra online python -m server` (localhost server plus temporary tunnel, new URL each restart, Ctrl-C stops both), `--lan` option, all in ONLINE_PLAY.md |
| Release notes, replay doc, ISSUE1-FINAL, STATUS say online needs a running server, own tunnel per README, no dependence on Saad's server | Met in all four |
| No specific trycloudflare subdomain in either repo | Met. `git grep -E '[A-Za-z0-9-]+\.trycloudflare\.com'` finds nothing at aa105692 or official 05abe2a3 (generic mentions remain in ONLINE_PLAY.md and server/__main__.py) |
| Section 9 differs only by g5-final -> g5-final-v2 | Met, text identical to the approved paste otherwise |
| No runtime file changed | Met. Dev diff names: README, 3 docs, STATUS, ISSUE1-FINAL, tech-lead report only. Official 9c83e928..05abe2a3 touches only docs and README |
| Official game/ runtime equals dev f1f1adab | Met. Tree hashes of pop, render, agents, server, web, tools/rl, play.py, evaluate.py identical |
| Official CI on PR #28 (head 05abe2a3) | NOT YET MET. `gh pr checks 28`: "Agent team and your tests" pending (run 50228669708). Earlier CI 50227516044 passed on 9c83e928. Re-check before merge |

Findings
- Note 1 (STATUS.md line 692): the redaction edits a historical record (P02-TR3 smoke-test entry), replacing a trycloudflare URL with "an address omitted from this record (G5-V2)". It is labelled and justified (temporary, dead URL), but it is a change to a historical record. Saad should know.
- Note 2: RELEASE_NOTES_G5.md quotes the content check against PR head `2c3cd347` and dev tip `4b859dee`, while the PR head is now `05abe2a3` and the dev tip is `aa105692`. The files named differ from 2c3cd347 only in docs and README (no runtime file), and the text says later commits are documentation only, so it is accurate but stale. The notes also cite `9c83e928` as the "port and documentation-sync head".
- Note 3: official CI pending, see above.
