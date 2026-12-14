# G4 release triage: defects, usability findings and accepted issues

Consolidated 2026-12-14 from existing reports. No new run, trace or test was made for this file. Paths without a folder are in `docs/final/orchestration/reports/`.

**How defects are reproduced here.** Each software defect below has a deterministic failing test written by QA on the named build. It was committed as a strict `xfail` and un-xfailed only after the fix passed it. That test is the reproduction: same inputs, same engine, same result every run. **None of these defects was reproduced from a recorded playtest trace.** No trace or seed is claimed for them, and no frame number is given beyond what the test sets up.

## 1. Software defects (reproduced, fixed, verified by internal QA)

| ID, severity | Found on (build) | Player consequence | Reproduction (expected vs observed) | Owner chain | Fix | Verification |
| --- | --- | --- | --- | --- | --- | --- |
| QA-F1, major (T43) | `da00e71` | the hosted page could select the disguise opponent but its module was missing from `game.zip`, so that mode would fail in the browser | `T43-qa-defects.md`: `tests/test_t43_qa.py::test_hosted_archive_ships_the_module_the_page_can_select`; expected `agents/disguise_baseline.py` in the archive, observed absent | Tech Lead → QA (REJECT) → Bug Fix → QA | `a518c71` (`T43-c1-bug-fix.md`) | `T43-c1-qa.md`: ACCEPT WITH NOTES; later real-browser check `3286e3e` |
| DK-1, DK-1b, major | `4568dbf` | pressing attack in the air threw the sword instead of dive-kicking; armed players lost their sword on landing | `PT-DK-qa-defects.md`: `tests/test_pt_dk_qa.py` (`test_dk1_*`, `test_dk1b_*`); expected KICK, observed THROW | QA (REJECT) → Bug Fix (fix to fix5) → QA | final code `23312f3` (`PT-DK-fix5.md`) | `PT-DK-qa5.md`: ACCEPT, no findings |
| QA-THROW-1 | `bde708a` | if a player disconnected during the display-only end screen, the engine's recorded winner could be overwritten by a forfeit | `RC4-THROW-qa.md`; `uv run --all-extras pytest -q tests/test_rc4_throw_qa.py --runxfail -k winner_dropping`; expected engine outcome kept, observed forfeit | QA → Bug Fix (fix, fix2) → QA | `2913a94`, then `ecc2b2a` (`RC4-THROW-fix.md`, `RC4-THROW-fix2.md`) | `RC4-THROW-fix-qa.md`: ACCEPT WITH NOTES; `RC4-THROW-fix2-qa.md`: ACCEPT, no findings |

All three fixes are in both Gold builds (`gold` `eb997e6` and `gold-controls-panel` `c19f500`). Their tests pass in the full suite on `c19f500` (CI run 49211981243). These are internal QA verifications. They are not external playtest verifications.

## 2. Rule changes from Saad's own playtests (design, not defects)

| Finding | Change | Verification |
| --- | --- | --- |
| Careful stepping gave spike immunity (rule R-C13), which Saad did not want (PT-6, his playtest; decisions #258 to #268) | spikes lethal to a grounded rival by any route; guards immune | Tech Lead `PT-6-impl-tech-lead.md` (`911e516`); QA `PT-6-impl-qa.md` (reviewed `706c125`): ACCEPT WITH NOTES; tests `tests/test_pt6_spikes_qa.py` |

## 3. Usability findings (external players; no deterministic reproduction)

These came from people playing, so they have no reproduction script. The evidence is what the players did and said, as recorded in Saad's records.

| Finding | Player consequence | Owner | Change | Verification |
| --- | --- | --- | --- | --- |
| P02 (2026-12-11): the controls had to be explained before play, and the dive kick was "difficult to time" (P02 record, E5 and triage) | slower onboarding; advanced moves hard to use | Design Lead (Saad) | a Controls button and dialog on the online match page, usable before and during a match, PR #87, `c19f500`, build `1023d542`. P02's build (`e7a3145`) already showed the PT-9 instructions sidebar on that page (#258); the dialog reuses that content and keeps it reachable while playing | P03 (2026-12-13), Saad's record: the panel was used, no dive-kick difficulty, TR-3 beaten in the first match. P02 and P03 are different players, so the difference is not attributed to the panel alone (`orchestration/PLAYTEST-P03-2026-12-13.md`, section 7) |
| P02: reduced perceived disguise advantage | less reason to tell the rival from guards | Design Lead | none | proposed future investigation (P02 record, triage) |
| P04 (comparative; opponent the spike-aware `baseline-4-spk1`, not Gold's default baseline; session 2026-12-14 about 01:00 ET on Gold plus a local baseline-selection change, per Saad): even the spike-aware scripted baseline is easy to exploit with sword throws and traps; TR-3 has to be pursued and fought, is harder to predict, and the player preferred it | a different, more engaging duel against the trained rival | Design Lead / ML Agent | none; TR-3 retained, baseline kept as a comparison mode | qualitative, one participant (`orchestration/PLAYTEST-P04-COMPARATIVE.md`); not a defect |

## 4. Accepted issues (not fixed), with the reason for acceptance

| Issue | Consequence | Reason accepted | Decision |
| --- | --- | --- | --- |
| TR-3 avoidance and time-up draws (C5: 186 of 704; C1 missed by 2 wins) | longer, sometimes drawn duels against a hiding opponent | Saad treats defensive play as legitimate and the rival as challenging but beatable; P02 and P03 both beat it. To be monitored, not fixed | #300 (selection exception); P02 triage "Accept with monitoring"; #340 |
| Humans see more than the AI (11 x 3 view and opponent hearts; AI 4 columns x 1 row) | a human has an information edge | a deliberate, disclosed design choice for readability | #226, #227 |
| No held-out (H7) evaluation | no claim about unseen starts | not authorised without Saad's explicit approval | #300, #312 C |
| Dive-kick timing test failed once, unexplained (F2, minor) | none observed in play | passed 20 of 20 under load and in every later full suite; kept as history, not resolved | G4 approval packet item 7; REVIEW_LOG 2026-12-12 |
| Disguises mostly recover weapons rather than deceive (P02, P04) | the intended deception experience is only partly realised | Saad: an acceptable G4 design limitation because the core competitive combat stays playable and engaging; investigate in future development | P04 record, sections 5 and 7 |
| The scripted baselines and the trained model can both be improved, and players cannot easily choose between versions | the in-game menu offers one trained model (TR-3) and one scripted baseline; other baseline versions (for example the spike-aware `baseline-4-spk1` and the weapon specialists) are selectable only by name from the command line or a URL, not all of them are in the browser build, and TR-2 is selectable only through the `SM_RIVAL` setting | Saad: accepted for G4; future development should improve both the baselines and the model, and let players pick any baseline or model version from the game itself | Saad, 2026-12-14 |
| `tests/test_t22_server.py:148` coverage depends on the environment | one test path is not exercised everywhere | accepted as a testing limitation; no further repairs authorised | #331 |
| TR-3 browser latency unmeasured; online two-machine play not verified | performance in the browser is not established for TR-3 | not measured before release; TR-2 browser latency was measured (`G4_EVALUATION_SUMMARY.md`) | disclosed in `GDD.md` "Known limitations" |

The deterministic fallback for a failed AI decision is the labelled `WAIT` (`README.md`, seven-test command).
