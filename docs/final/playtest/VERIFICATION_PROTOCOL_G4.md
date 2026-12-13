# G4 verification protocol (template)

**Status: DRAFT template (task G4-KIT, 2026-12-12). Not approved and not run.** `PROTOCOL.md` is frozen
(decision #126); this file is a separate, short **verification session** for fixes made after the P02 session, not a
new core-loop session. Using it, and the one added consent sentence below, needs Saad's approval. Nothing here is
filled in: no session has been run, and no result below is a result.

**Purpose.** Re-check, with one external person watching a real screen, the four things that were fixed or changed
after external play: the dive-kick input, lethal spikes, the sword throw and its killing-throw animation, plus guards
and one duel against the shipped rival. This is the "verify fixes" half of the G4 release playtest ("triage findings and
verify fixes", `FINAL_REQUIREMENTS` G4). It does not test the comparative hypothesis and it is not Session A.

**Length.** At most 20 minutes: 3 min consent and controls, 14 min checks V1 to V5, 3 min questions and debrief.

**Roles.** As `PROTOCOL.md` section 1: facilitator, observer, external player. An agent never plays, observes or fills
in a sheet. The observer writes **observations before interpretation** (`OBSERVATION_TEMPLATE.md`, same rule):
what was seen and heard, with times, quotes verbatim. Interpretation is Saad's, written afterwards and labelled.

## 0. Before the player arrives

### 0.1 Build-identity check (the observer does this and writes the values on the sheet header)

The session tests one named build. Record **all** of these; if any differs from the release note, stop and say so.

| # | Check | How | Record |
| --- | --- | --- | --- |
| 1 | Commit | `git rev-parse HEAD` in the checkout that serves the build; `git status --porcelain` prints nothing | full sha: `<SHA>` |
| 2 | Release candidate or tag the facilitator was told to use | from the release note | https://github.com/SaadSatter/shadow_masque/releases/tag/gold |
| 3 | Rival weights | run `uv run --frozen python -c "import sm_playtest; print(sm_playtest.install()); from agents import modes; print(modes.verify_shipped())"` and compare with the TR-3 SHA-256 `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab` (TR-2 is `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab`). The call to `sm_playtest.install()` is what reads `SM_RIVAL`; `modes.verify_shipped()` alone ignores it and prints the TR-2 hash. The first printed line must be `tr3`. With no `SM_RIVAL` the default is TR-3 (`sm_playtest.py:31`); `SM_RIVAL=tr2` prints `tr2` and the TR-2 hash. Fallback evidence in any session or release record cites `trace["failed_decisions"]`, the authoritative count of failed decisions; `trace["fallbacks"]` is the raw diagnostic event list (about 2 entries per failed TR-3 decision) and is never counted as failures (decision #321) | printed value, equal or not |
| 4 | Hosted page build | `manifest.json` of the page: `build` and `weights_sha256` (`tools/web/build.py` writes both). Compare with the local build | `build` `<HASH>`, weights `<HASH>` |
| 5 | Full procedure | the "Build-identity check" block in `docs/final/RELEASE_ALIGNMENT.md` ends with `ALIGNED` | yes / no |
| 6 | Time limit | the page shows 5:00 (3,600 frames) at round start | yes / no |
| 7 | Telemetry | launched with `--playtest` and `--neutral` (the label reads "Rival", not the policy name) | yes / no |

### 0.2 Launch (one of; record the exact command typed)

```sh
# local, one keyboard (desktop). Play against the shipped rival; both key sets work against an AI (#89):
uv run --frozen --extra play python play.py --mode ai --playtest
# or online, one page per person:
uv run --frozen --extra online python -m server --rival ai --playtest --neutral
```

Hosted page (https://saadsatter.github.io/shadow_masque/) is the other option; record the URL and the `manifest.json` build.
Do **not** assume a round file is written; use consent option (a) unless the facilitator has seen a file saved
(`CONSENT.md`, "Logging rule").

### 0.3 Consent

Read `CONSENT.md` aloud, word for word, with option (a) or (b) marked on the sheet. Then add this one sentence, which
is the only addition. **Saad approved the added consent sentence (decision #329, 2026-12-13).** It stays a protocol addition; `CONSENT.md` is unchanged. A new protocol version in `LOG.md` is still to be recorded when it is first used. No verification session has been run:

> This session is shorter than the others. I will ask you to try a few specific moves, one at a time, so we can check
> that things we changed since last time work on your screen. You can say no to any of them.

The observer records the time the consent text was read, who read it, and "agreed to take part: yes / no".
A player who declines or stops: stop, ask whether the notes may be kept, delete them if the answer is no.

Say nothing about strategy or about the rival's weaknesses (decision #300: do not prime). The facilitator may name a
move and the key that does it (the controls card does the same); the facilitator never says what should happen.

## 1. Checks

Each check has: setup, steps, **expected result** (what the tests and reports say the build does; the observer
compares, but writes only what is seen), and the **observation fields** to fill before any interpretation. A check is
**seen** or **not seen** on the sheet; "pass" and "fail" are Saad's words afterwards, not the observer's.

Controls (`web/keys.js`, `play.py` `VERSUS_KEYS`): seat A is **A/D** run (Shift careful step), **W** up and jump,
**S** down, **F** attack (with W: throw, with S: sweep), **G** draw or sheathe, **T** take a uniform, **E** rig a trap.
Against an AI, the arrow set works too: arrows, **.** attack, **/** draw, **'** take, **;** rig, right Shift careful
step. A directional jump is a flip; a vertical hop is a straight-up hop.

### V1. Dive-kick input (PT-DK, RC4-DK) - about 3 min

| | |
| --- | --- |
| Why | Saad's 2026-12-05 session: the air attack did not become a kick while the jump key was held (PT-DK-1, 1b). 2026-12-08: the kick "goes into a flipping motion and then stops midway and does a roundhouse kick" (RC4 issue 2, #288, #289) |
| Setup | Arena, human vs the AI rival, a free floor, the rival not adjacent. Player has been shown the controls card only |
| Steps | (a) Ask the player to run and jump (W with A or D), and **while in the air press F** (or `.`). (b) Repeat three times, then once with **W still held** when F is pressed. (c) Ask for a straight-up hop (W alone) and press F in the air. (d) With the rival in front, once more, without saying where to kick |
| Expected | (a, b) The air press becomes a dive kick: the body leaves the flip pose, drops diagonally one cell forward, no snap back to the take-off cell (`tests/test_pt_dk_fix.py`, fix `23312f3` for the third input site; `tests/test_rc4_dk.py::test_the_drawn_body_never_snaps_back_from_flip_to_kick_to_landing`, `RC4-DK` QA `gate/RC4-DK-qa` d64250a). (c) A hop does **not** dive kick (`tests/test_rc4_dk.py::test_no_dive_kick_from_a_vertical_hop`, #253). (d) A kick that lands on the rival knocks it down for 10 frames, no heart lost, unless it holds a high stance |
| Observe | For each attempt: key(s) held at the press, whether a kick started (yes/no), on-screen clock at the press, where the body was when the kick began and where it landed (cells, as seen), whether the strip looked continuous, the rival's reaction. Quotes verbatim. Any "stuck", "snap", "pause" or "stopped midway" the player says or the observer sees: tag `BUG` with the clock |
| Known limit to read out only if asked | The dive-kick art was resolved by PR #82, merged into experiment/scroll as 967f9d9 and included in the release candidate (#329); it is no longer a pending item |

### V2. Lethal spikes (PT-6, #258) - about 3 min

| | |
| --- | --- |
| Why | P02 died to spikes early; #258 made spikes lethal for any grounded rival by any route, including a careful step, and guards immune |
| Setup | Room 2 (the Gatehouse) lower hall has spikes at columns 2 and 7 (`pop/arena.py`); rooms 4 and 5 have one each. The facilitator shows the controls card, then asks the player to "walk to the other side of this hall". Do not point at the spikes |
| Steps | (a) The player walks or runs. (b) Ask them to cross the same hall by a careful step (Shift) and once by a flip over the spike cell. (c) Watch a guard stand or walk across spikes if one is in the room (room 4 or 5) |
| Expected | (a, b first part) A grounded rival that arrives on an active or inactive spike cell dies that frame, `died:spikes`, at any hearts, running, walking or careful-stepping (`tests/test_pt6_impl.py::test_walk_run_and_careful_step_onto_spikes_kill_at_any_spike_timer`, engine commit `66c3624`, interface merge `f6d20e6`). (b second part) A flip that passes over the cell survives (`::test_a_flip_over_each_spike_cell_survives_in_both_directions`). (c) A guard lives on spikes (`::test_a_guard_springs_the_spikes_beside_it_and_walks_over_them_unharmed`, R-V52, R-V53) |
| Observe | Clock at each approach; action used (run, walk, careful step, flip, climb); what the screen showed in the frame of arrival (a death, a bar, nothing); whether the player said they expected it; reset or ending shown; what a guard did on a spike cell. Do not record "unfair" or "surprised" as observation unless said aloud (then quote it) |

### V3. Sword throw, including the killing throw (RC4-THROW) - about 4 min

| | |
| --- | --- |
| Why | 2026-12-08, Saad: "if the last move to kill the rival is a sword throw, the animation stops at winding the sword"; "I want it that the health drops once the sword hits the rival" (#288, #289) |
| Setup | Facilitator reduces nothing and sets nothing: use a fresh duel; the player draws a sword (G, then F with W for a throw). To reach a killing throw the player may need the rival at one heart: **do not coach**; if no killing throw happens naturally, record "no killing throw reached" and use the second option: a human-vs-human pair on two machines (`python -m server --rival none`, two pages), where the second person agrees to be hit |
| Steps | (a) One throw at a rival in the same room, near. (b) One throw across a room edge. (c) One throw at a wall or a closed gate. (d) If it happens, the throw that ends the duel |
| Expected | The blade leaves on the fourth throw tick, on the forward swing (`THROW_RELEASE` 4, `tests/test_rc4_throw_r1.py::test_throw_release_is_frame_4_and_recovery_follows`, task commit `a323cbd`); the displayed heart loss and the death pose land on the tick the drawn blade reaches the rival (`::test_the_drawn_sword_is_at_the_rival_on_the_tick_the_heart_is_lost`); a killing throw is drawn to the end: flight, impact, the loser's death strip, the thrower's recovery, held for a display-only epilogue of 10 ticks while the game is frozen (`EPILOGUE_TICKS = 10`, `::test_the_loser_dies_through_the_strip_and_the_thrower_finishes_the_throw`), and **only then** the win overlay (`::test_match_finishes_only_after_the_epilogue`). A throw into a wall or a closed gate costs no heart and draws no impact (`::test_a_throw_into_a_wall_costs_no_heart_and_draws_no_impact`). Online, both seats leaving during the epilogue does not strand the room (fix `ecc2b2a`, `tests/test_rc4_throw_fix_c2.py`) |
| Observe | For each throw: clock at the release key, clock when the blade left the hand (frame or mm:ss to the tenth, from a screen recording if the player consents; otherwise "not timed"), clock when the heart bar changed, clock when the death pose began, clock when the overlay appeared; whether the animation ever stopped at the wind-up (yes/no); rival or wall hit. For the killing throw, the interval from the release key to the overlay |
| Pass reading | Saad's, afterwards. The sheet records only the intervals and whether the wind-up froze |

### V4. Guards - about 2 min

| | |
| --- | --- |
| Why | Guards attack anyone not in uniform; the 2-heart guard fight and guard recovery were PT-7 changes (#248, #250, #254) |
| Setup | Room 4 or 5 (guard post) |
| Steps | The player approaches a guard, fights it, or takes a uniform (T) from a guard (always legal, #15) and walks past |
| Expected | A guard attacks a rival not in uniform; a knocked-down guard is protected for its 10-frame counter; a guard on spikes lives; a disguised rival hopping gets +48 suspicion (#18) |
| Observe | Clock; what the guard did on first sight; hearts before and after; whether the player took a uniform; whether the disguise broke and when; any guard behaviour the player questioned (quote) |

### V5. One TR-3 duel (the shipped rival) - up to 5 min

| | |
| --- | --- |
| Why | The release gate is one external duel against the rival that ships (#300, #303: TR-3 is final unless a session shows significant non-engagement or another substantive weakness, then it returns to Saad) |
| Setup | Fresh duel, 5:00 limit, neutral label "Rival" |
| Steps | The player plays one round. The observer records without comment and does not tell the player how to engage (#300: "Do not coach players into initiating combat merely to hide TR-3's exploration weakness") |
| Observe | Natural encounters: clock of the first moment both rivals are in the same room and the first exchange (`RS`, `HIT`, `GS`); whether the rival approached, waited or left a room; stretches of 30 s or more with no contact; the ending (win, loss, `draw:time_up`); the player's own words at the end; build commit and weights hash from 0.1 |

## 2. Questions (after V5, read as written, record answers verbatim)

1. "Was there a moment where a control did not do what you expected? What were you pressing?"
2. "Did anything you saw on the screen look wrong or unfinished?"
3. "Is there anything you wanted to do and could not?"
4. "Is there anything you want to tell us that we did not ask?"

Then the debrief in `CONSENT.md`. For the rival, the neutral text of decision #301 applies: "The rival you played
against was controlled by a reinforcement learning policy trained through simulated gameplay. This playtest helps us
understand how its learned behavior translates into an actual human gameplay experience." Do not prime about weaknesses.

## 3. Sheet and record

Copy `OBSERVATION_TEMPLATE.md` to `sessions/<session id>-observation.md` (this session type: **V**, verification) and add
one row per check V1 to V5 under "Rounds" with the build values from 0.1. Everything on the sheet is observation. After
the session, Saad adds the interpretation section and decides what is a defect, a finding or nothing, and whether a
`LOG.md` section 9 row is added. The observer's facts may be copied into `LOG.md`; interpretation is never written for him.

| Sheet field | Value |
| --- | --- |
| Session id, date, start | `<ID>`, `<DATE>` |
| Player code, external (yes/no), played before | `<CODE>` |
| Consent read (time, by), option (a)/(b), agreed | |
| Build commit, branch, tag | `<SHA>` |
| TR-3 weights SHA-256, manifest `build` | `<HASH>` |
| Launch command(s) exactly as typed | |
| Checks V1 to V5: seen / not seen / not attempted | |

## 4. What this session cannot show

One external person is one data point. It does not measure browser (Pyodide) latency or a two-machine duel unless
those are what was used (record it), and it does not replace the full suite, which is run on the release commit by QA.
A check that is "not attempted" or "no killing throw reached" stays that way on the record; it is never filled in from the tests.
