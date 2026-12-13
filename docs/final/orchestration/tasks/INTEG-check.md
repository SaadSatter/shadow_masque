# INTEG-check: targeted checks on the integrated branch (qa; #202 item 1)

Branch `gate/INTEG-check` from `experiment/scroll` at 852d1d7. Consume `REVIEW_LOG.md@main` integration row and `reports/T43-browser` notes on experiment/scroll.
1. Browser: build the web bundle (`tools/web/build.py`) and load `?play=baseline-disguise` and `?play=baseline-weapon` plus the default mode in headless Chromium; confirm each loads, agent modules resolve, a few frames advance, no console errors. Screenshots allowed only outside git per `EVIDENCE_STORAGE.md` (record SHA-256 and add rows to `evidence-artifacts.tsv` content in your report, not the file on main).
2. Opponent sampling: with `max_iters=0`/zero-update calls only, confirm `plan_opponents` default (no flags) equals the sealed aa2c0dd plan, and that `--opponent-mix` and `--snapshot-*` flags parse and produce the stated proportions on a fixed seed. No training.
Targeted tests only; no H7. Report `reports/INTEG-check-qa.md` (v2 header).
