# PT-7-p1-spk2r — spk2 holds back on a just-risen rival (Tech Lead)
Decision #275 (+ #268, #273). Continue task/PT-7-p1-impl from 3c6ebcd (new commits; no rewrite).
Change agents/protected_aware.py only (plus its tests): after the target rises from a knockdown, spk2 does not sweep or lunge it for a short, fixed, documented delay (choose the smallest value that removes the chain; justify it from the engine's recovery timing, not from tuning results). No other strategy change. Locked files, spk1 and weapon_baseline.py stay byte-identical. Version string stays `spk2` (not yet frozen; record the revision in the report).
Failing test first (the V7-2/B sweep-loop finding). Re-run the spk2 counterpart and the sweep-loop tests; then full suite once on clean tree; counts separated. Do not lower the 150 bound; if still exceeded, report.
Append an r2 section to reports/PT-7-p1-impl-tech-lead.md with consumed line; push.
