# G4 recording script and shot list (draft for Saad)

**Status: DRAFT (task G4-KIT, 2026-12-12; decisions #305, #311; updated 2026-12-14 for the successor Gold candidate `gold-controls-panel` and P03).** Saad records and speaks; nothing here is in his
voice except where marked "say", and every "say" line is a proposal he rewrites. Deadline: Monday 2026-12-14 23:59 ET
(#215). Length: **4:50** planned inside the 3 to 5 minutes the course asks for; the running total is in the last column.
No link is invented: `<LINK: ..., unverified>` marks something to fill from the real place before recording.

**Do not say** that TR-3 "passed". It failed C1 (146 wins of 256, threshold 148) and C5 (186 time-up draws of 704, cap 71)
and ships by Saad's documented exception, #300 (thresholds unchanged). Do not claim a paid live run, H7 evidence, an
unseen-start result or a hosted-page latency figure: none exists.

## Before recording

| # | Do | Why |
| --- | --- | --- |
| 1 | Record on one named commit `c19f5004f76c183b127e99c331769c67a5fbc2c2` (tag `gold-controls-panel`, web build `1023d542`) in a clean worktree, with `SM_RIVAL` unset first (`unset SM_RIVAL` in W2, so an inherited variable cannot override the default; decision #327) and the weights check printed: `env -u SM_RIVAL uv run --frozen python -c "import sm_playtest; print(sm_playtest.install()); from agents import modes; print(modes.verify_shipped())"` equal to `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab` (it must print `tr3` first, then the hash `7723bcee...7ab`, before you record anything; with `SM_RIVAL=tr2` it prints `tr2` and the TR-2 hash, which is a mismatch for the Gold recording) | The video must be the Gold candidate (`RELEASE_ALIGNMENT.md` build-identity check) |
| 2 | Open the windows below in this order, 1920x1080, font large enough to read from a phone | Each shot names its window |
| 3 | Pre-run the fallback command once, so the first run is cached, and keep the result line | No network, no key |
| 4 | Hide the browser bookmarks, tabs and any other repository; close other worktrees | Privacy; one build on screen |
| 5 | Do a dry run against a timer; trim by cutting shot 5 detail first, shot 6 second | Stay under 5:00 |

Windows: **W1** the game (pygame window, or the released browser build at https://saadsatter.github.io/shadow_masque/, the hosted page to demonstrate). **W2** terminal in the repository root. **W3** an editor
or file viewer on the repository. **W4** the browser on GitHub (the Actions run, the official repository).

## Shot list

| # | Time | Window | Show and say | Command or file | Length | Total |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 0:00 | W3 title card (README top) | "Shadow Masque: two princes, one dungeon, a trained AI rival. This is the Gold candidate, tag `gold-controls-panel`, commit `c19f500`." | `README.md` | 0:15 | 0:15 |
| 2 | 0:15 | W2 then W1 | **Gameplay, start to end, against TR-3.** On the hosted page (build `1023d542`), open the **Controls** button once before the duel and close it. Then one full duel from the menu to the result: the arena, the opponent-hearts HUD, a flip and a dive kick, a throw, a disguise or trap if it comes up naturally, the result screen. Keep the cut to about 1:30 of real play; do not edit out the rival's waiting or a time-up if one happens (it is a known weakness, say so) | `env -u SM_RIVAL uv run --frozen --extra play python play.py --mode ai`; pick "AI Model (trained)" if a menu shows | 1:35 | 1:50 |
| 3 | 1:50 | W2 | **Forced fallback, row 3 of the taxonomy.** Say: "The shipped TR-3 errors, the seat gets WAIT labelled `source: fallback`, play continues, and `failed_decisions` is the authoritative count, 1 per failed decision." Run the command, let the result line show, point at the seven test names | the command in `README.md` "Which row satisfies the G4 deterministic fallback demonstration" (now the same seven test ids; 8 passed when run on `release/G4-RC`), reproduced here: `uv run --frozen --extra online --extra train --extra play pytest -q tests/test_versus_runner.py::test_slow_decision_on_injected_clock_is_a_labelled_timeout_fallback tests/test_t22_server.py::test_the_default_budget_is_forty_milliseconds_and_a_slow_ai_seat_is_a_logged_fallback tests/test_t22_modes.py::test_a_policy_error_is_a_labelled_fallback_too "tests/test_qa_T22_probes.py::test_server_ai_seat_gets_only_seat_b_and_a_slow_policy_is_a_logged_fallback_never_sent" tests/test_tr3_default.py::test_pygame_ai_seat_recovers_from_a_tr3_inference_error tests/test_qa_FB_COUNT_c1.py::test_f1_seat_rival_unique_failed_decisions_is_one tests/test_qa_FB_COUNT_c1.py::test_f1_server_trace_failed_decisions_is_one_and_log_keeps_both` | 0:25 | 2:15 |
| 4 | 2:15 | W3 | **Playtest finding → change → verification.** Read only his own lines. "P02 played on December 11; the dive kick was hard to time and I had to explain the controls first. I added an in-game Controls panel, PR #87. P03, a new player, played that build on December 13, used the panel, had no dive-kick trouble and won the first match. They are different players, so I don't credit the panel alone. In a comparison session, P04, the participant preferred TR-3 even against the spike-aware scripted baseline, which they beat with sword throws and traps, while TR-3 had to be chased and fought." | `docs/final/orchestration/PLAYTEST-P02-2026-12-11.md` (E5 and the triage); `docs/final/orchestration/PLAYTEST-P03-2026-12-13.md` section 7; `docs/final/playtest/LOG.md` sections 7, 8 and 13; `docs/final/orchestration/PLAYTEST-P04-COMPARATIVE.md` section 3 | 0:30 | 2:45 |
| 5 | 2:45 | W3 | **Three-role chain: T43 and R-C.** Tech Lead to QA to Bug Fix: QA rejected the hosted archive for missing a module, Bug Fix repaired exactly that, QA verified by building and loading it. Then the QA instruction revision R-C (screenshots kept out of git), approved and applied (commit 83f0cad, #322, #324) | `docs/final/orchestration/reports/T43-tech-lead.md`, `T43-qa.md`, `T43-c1-bug-fix.md`, `T43-c1-qa.md` (commits da00e71, 91aaa92, a518c71, ec1267c per `drafts/G4-SAAD-REVIEW-PACKET.md` section 3); `.claude/agents/qa.md` (the applied R-C instruction) and `agent-team/coverage-map.md` in the official repository https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/agent-team/coverage-map.md | 0:30 | 3:15 |
| 6 | 3:15 | W4 then W2 | **CI and evaluation, including the TR-3 REJECT and the exception.** CI: the dev workflow runs the whole suite on Python 3.11 and 3.12; show the green run https://github.com/SaadSatter/shadow_masque/actions/runs/49211981243 (push on c19f500; Python 3.11 and 3.12 each 4746 passed, 72 skipped, 49 xfailed). Evaluation: show the criteria table, C1 146 against 148 and C5 186 against 71, 7 of 9 passed, "never described as passed". Say Saad's #300 exception in his own words | `.github/workflows/ci.yml`; `docs/final/orchestration/reports/TR3-EVAL.md` and `evaluation/results/TR3-EVAL/criteria_values.json` (included unchanged in the Gold build from f511ea5; also in the official repository at tag `gold`, `game/docs/final/orchestration/reports/TR3-EVAL.md`); `docs/final/orchestration/DECISION-292-TR3-2026-12-09.md`, `DECISION-293-TR3-FREEZE-2026-12-10.md`; the GDD "Changes since the last gate" block | 0:55 | 4:10 |
| 7 | 4:10 | W3 | **Accepted defects.** Read the list from the Final GDD limitations and the packet table: TR-3 time-ups against a lurker; avoidance-oriented behaviour (P02, "accept with monitoring"); humans see more than the AI; TR-2's spike weakness; no H7, no paid live run, browser latency unmeasured | `docs/final/GDD.md` limitations; `docs/final/orchestration/drafts/G4-SAAD-REVIEW-PACKET.md` section 6.2 (the "Consequence" column is a draft until Saad confirms it) | 0:20 | 4:30 |
| 8 | 4:30 | W3 | **Gold request and Hold criteria.** "I ask for Gold on this one commit, and I will hold if any of these is true": read the three or four holds that matter (graded build not one named commit with a clean full-suite line; default rival described two ways; TR-3 called passed anywhere; Gate 2 REJECT or a seat-isolation or determinism failure). Close with the commit and the release tags https://github.com/SaadSatter/shadow_masque/releases/tag/gold-controls-panel (official tag: https://github.com/columbia-university-ai-games/final-saadsatter/releases/tag/gold-controls-panel) | `drafts/G4-SAAD-REVIEW-PACKET.md` sections 6.5 and 6.6 (Saad's final wording replaces the draft) | 0:20 | 4:50 |

## Rules for the recording

- Everything shown is real: a real run, a real file. If a command fails on the day, show the failure and say so; do
  not splice a passing run from another take. Any retake is labelled in the description.
- Do not show keys, tokens, the other worktrees, or the private course repository's contents beyond what the post links.
- Original DOS assets are not shown or described beyond "the game runs without them (`--placeholder`)".
- Shot 5's R-C revision is approved and applied (commit 83f0cad); the chain (T43) is a complete three-role, two-handoff chain
  on its own, and R-C is the handoff-driven revision, shown as it stands in `.claude/agents/qa.md`.
- The recording is Saad's. The submission (the video link and the discussion post) is Saad's act, not an agent's.

## After recording (Saad)

Upload, set the viewing permission so the grader can open it without Saad's login, and paste the link in the
discussion post (`docs/final/G4_DISCUSSION_POST.md`) at the placeholder `<LINK: G4 recording, unverified>`. Open the link
in a private window to check it plays.
