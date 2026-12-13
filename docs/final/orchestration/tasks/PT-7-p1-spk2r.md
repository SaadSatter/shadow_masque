# PT-7-p1-spk2r — spk2 holds back on a just-risen rival (Tech Lead)
Decision #275 (+ #268, #273). Continue task/PT-7-p1-impl from 3c6ebcd (new commits; no rewrite).
Change agents/protected_aware.py only (plus its tests): after the target rises from a knockdown, spk2 does not sweep or lunge it for a short, fixed, documented delay (choose the smallest value that removes the chain; justify it from the engine's recovery timing, not from tuning results). No other strategy change. Locked files, spk1 and weapon_baseline.py stay byte-identical. Version string stays `spk2` (not yet frozen; record the revision in the report).
Failing test first (the V7-2/B sweep-loop finding). Re-run the spk2 counterpart and the sweep-loop tests; then full suite once on clean tree; counts separated. Do not lower the 150 bound; if still exceeded, report.
Append an r2 section to reports/PT-7-p1-impl-tech-lead.md with consumed line; push.

## Amendment (#276) — supersedes the in-place spk2 revision
- Do NOT modify spk2. Restore agents/protected_aware.py's spk2 to its 3c6ebcd behaviour if already changed; spk2 and its results are preserved.
- Implement the hold-back-on-rising correction as a new bot `baseline-weapon-spk3` in a new file (or new class), registered with explicit name/version and identity in artifacts. Only that correction on top of spk2.
- Verify over all development starts, both seats (not only V7-2): sweep counts vs the 150 bound, meaningful engagement (hits attempted/landed), repeated knockdown sequences, time-limit draws; report per start; spk2 vs spk3 side by side. Do not lower the bound.
- Disguised rival with a drawn sword: determine reachability from the engine (drawing while disguised, disguising while drawn, picking up a sword while disguised). If unreachable, document the invariant in the report and RULE_SOURCE_MAP note and add a test asserting it; if reachable, add a test that no disarm roll occurs. No new disguise mechanics.
- Historical recordings: add a documented note (VERSUS_SPEC / evidence notes) that PT-7 changes RNG consumption so pre-PT-7 traces do not replay; preserve recordings and engine references; regenerate nothing.
