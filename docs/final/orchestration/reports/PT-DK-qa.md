---
handoff_id: HO-PT-DK-qa
task_id: PT-DK-qa
date: 2026-12-06 16:20 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-DK-qa.md@ba9d970 ; docs/final/orchestration/DECISIONS-2026-11-28.md rows #248, #250-#252@ba9d970
source_branch: gate/PT-DK-qa
source_commit: 4568dbff5a10e0ce5e3db8bee5fe8a70dc24be36 (reviewed base; the commit holding tests and this report is the gate branch head)
reviewed_commit: 4568dbff5a10e0ce5e3db8bee5fe8a70dc24be36
verdict: REJECT
scope: investigation only; is the dive kick performable by a human through play.py, the page and the online server
next_action: orchestrator brings DK-1 to Saad (input-handling fix proposal below); defect handoff reports/PT-DK-qa-defects.md is ready for the Bug Fix Agent if he approves
student_decision_required: no
---

# PT-DK-qa: QA report

Status: done

## Answer for Saad (#252)

The dive kick is **performable but only by an unintuitive sequence, and the obvious sequence fails**.

- Works: jump (D+W, or Right+Up on the arrow set), **let go of the jump keys**, then press the attack key (F, or `.`) while in the air. Direction held without Up also works (D+F).
- Fails: pressing attack **while Up is still held**. The input mapper resolves attack+Up as THROW before the engine is asked about KICK, THROW is not a kick, so nothing kicks. Holding the jump keys through the flip is the natural way to play, so this is very likely what happened in the playtest.
- Window is short: 6 ticks (0.5 s at 12 ticks/s) of a standing flip (move frames 7 to 12), 8 ticks in a running flip. The kick itself lasts 4 frames.
- Not kickable at all: a vertical hop (Up only), the first half of any flip, any non-jump move.
- Online and browser use the same code path as the desktop (`WebGame.tick`), so behaviour is identical; no network-specific loss was found, but sampling is once per tick (below).
- TR-2 and every scripted baseline can **never** kick: no macro or baseline emits KICK (DK-3). This is not a human/AI asymmetry in the "AI can, human cannot" direction; it is the reverse.

## Work completed
Read the three input paths (play.py:305-340, web/bridge.py:300-312 `WebGame.tick`, server/match.py:300-320 and 134-146), the engine legality (pop/versus.py:693-695, 722-724, 793-797, 366-380, 1100-1175) and the render strip (render/versus_view.py:36, 86). Drove KICK only through key state: WebGame with physical key names, `server.match.Match` keys messages, and play.py's real `versus_main` loop with `pygame.key.get_pressed` replaced by a scripted key state. Produced a recording.

## Paths
- `tests/test_pt_dk_qa.py` (19 pass, 6 strict xfail), `tests/pt_dk_record.py` (recorder, not a test)
- Recording (outside git): `/private/tmp/claude-501/s/244113509349/scratchpad/rec/dive_kick.gif`, 31 frames, 2124x622, sha256 `d1f1ad3e6856781e6970e777934babb589b19b90d7980ad6438f3409ff22ab58`; per-frame PNGs `f00.png`-`f30.png` in the same folder. Regenerate: `uv run --extra play python tests/pt_dk_record.py <dir>` then assemble with Pillow (not in the project venv; the recorder prints that and leaves the PNGs; the GIF was assembled with system Python Pillow).
- Exact controls shown in the recording (caption on every frame): frame 0 hold **D+W** (standing flip right), frame 1 release, frame 8 press **F** in the air (engine log `(8, 'A', 'KICK')`), frame 12 release. Frame 10 shows the `rival/dive_kick` strip and the target on the floor. This is play.py's real window loop with scripted key state under the SDL dummy driver, not a physical keyboard (see Not checked).

## Acceptance criteria → evidence
| # | Criterion (from the brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Exact key combination, through frontend key handling | Met | D+W, release, F (seat A); Right+Up, release, `.` (seat B set): `test_standing_flip_then_attack_key...`, `test_second_key_set...`, `test_desktop_window_dive_kick_with_wasd_f`, `test_online_*` pass |
| 2 | Frames in which KICK is legal, cited | Met | `pop/versus.py:693-695` (busy, `_airborne`, effect in `("jumped","flipped")` at :91), `:722-724`, `:793-797`; `_airborne` set at `pop/engine.py:263` from `depart`. Measured: standing flip ticks 7..12 (6 ticks), running flip ticks 13..20 (8 ticks): `test_kick_is_legal_only_in_the_second_half...` |
| 3 | Standing flip / running flip / vertical jump | Met (vertical: not kickable) | standing and running pass; vertical hop never legal: DK-2 (xfail) |
| 4 | Sword drawn / sheathed / absent | Met | all three kick (`test_kick_works_with_sword_drawn_and_with_no_sword`, sheathed in the base tests); armed + Up queues THROW instead: DK-1b |
| 5 | Desktop, browser, online reliability | Partly | desktop loop, page key map (node), bridge, `Match` tested; DK-1 reproduces identically on all three. No real browser or socket run (Not checked) |
| 6 | TR-2 vs human executability | Met | DK-3: `agents/` contains no KICK; TR-2 cannot kick anywhere. Humans can kick only in the window above |
| 7 | Correct animation in draw list/sprites | Met | draw list carries `rival/dive_kick` while kicking (`test_standing_flip_then_attack_key...`), frame 10 of the recording shows it with the target knocked down |
| 8 | Recording with exact controls (GIF/frames outside git, path + SHA) | Met | see Paths |
| 9 | Strict xfail for inaccessibility; input fix proposed, not implemented | Met | 6 strict xfails below; proposal under DK-1 |
| 10 | Port not 8000/8765/8431 | Met | no sockets opened; online tested in-process |

## Tests run
```
uv run --extra play pytest tests/test_pt_dk_qa.py -q -p no:cacheprovider
19 passed, 6 xfailed in 2.99s      (load average 12.33 at the time; not timing sensitive)
```
Targeted only, as instructed; the full suite was not run.

## Findings

### Reproduced
- **[major] DK-1** `web/bridge.py:300-306` (also `play.py:332-333`, `server/match.py:141-143`) with `play.py:111-133 versus_input` / `seat_input`: attack with Up held returns THROW, and the LUNGE-to-KICK substitution only fires on LUNGE. Repro: `play_web({0: {"d","w"}, 7: {"d","w","f"}})` (also `{"right","up","."}`, online keys message, desktop loop). Expected: documented "in the air: dive kick" kicks; actual: no kick (`test_dk1_*`, 4 xfails).
- **[major] DK-1b** same lines, armed rival: THROW is legal for a standing armed rival even mid-flip (`pop/versus.py:714`), so attack+Up in the air queues THROW. If the keys stay held it throws the sword on landing instead of kicking (`test_dk1b_*`, xfail). Repro: draw (G), flip (D+W), at tick 22 hold D+W+F: engine log gains `THROW`, no `KICK`.
- **[minor] DK-2** a vertical hop (Up only) has effect `none`, not in `JUMPS` (`pop/versus.py:91`), so KICK is never legal (`test_dk2_*`, xfail). R-V10 says "a jump"; the spec does not say whether a hop counts: owner call.
- **[info] DK-3** TR-2, the macros (`agents/macros.py` MACROS has no kick) and all baselines never emit KICK (`test_dk3_*`, passes, pins the fact). Relevant to the held dive-kick balance decision: no AI-side kicks exist to rebalance.

### Unverified concerns
- Input is sampled once per tick (desktop `get_pressed`, page `held` snapshot in `web/main.js stepGame`, online server latches `held`). A tap shorter than one tick (83 ms) that falls between samples is lost; online latency adds jitter to a 0.5 s window. I did not reproduce a lost tap (no real keyboard or network).
- The hint text (`web/keys.js:115,117`) says "in the air: dive kick" and "with W: throw", which does not say Up must be released.

## Proposed input-handling fix (not implemented)
One shared function for the three call sites (they already duplicate the substitution): when `"KICK" in legal` (airborne jump), an attack key resolves to KICK whatever else is held (Up, Down, direction). On the ground THROW and SWEEP are unchanged; in the air THROW and SWEEP are never useful (sweeps miss an airborne rival, R-V11) and a mid-flip THROW is the DK-1b hazard. Concretely: change `versus_input`/`seat_input` to take a `can_kick` flag, or move the `act == "LUNGE" and "KICK" in legal` block to test `act in ("LUNGE","THROW","SWEEP")`, in play.py, web/bridge.py and server/match.py `_note_refused`. Add a hint line "in the air, F kicks". A rule or tuning change needs Saad's approval; this is input mapping only. Optional, owner decision: allow KICK from a vertical hop (DK-2).

## Known limitations
Rival B (idle) was the target in every hit test; kick effects on armed/blocking targets were not re-audited (out of scope; R-V10 blocked-by-high-stance unchanged).

## Not checked
- A physical keyboard and a real window (SDL dummy driver, scripted key state).
- A real browser (no Playwright or Chromium available; page key mapping checked with node, bridge in Python).
- A real WebSocket and network latency (in-process `Match` only; no port opened).
- The full suite (targeted tests only, by instruction).
- macOS cocoa alpha rendering of the kick strip (dummy driver frames only).

## Unresolved findings
DK-1, DK-1b (major), DK-2 (minor).

## Requested next action
Orchestrator: take DK-1/DK-1b and the proposal to Saad with the held dive-kick balance decision; DK-3 says the AI never kicks. If he approves the input fix, route `reports/PT-DK-qa-defects.md` to the Bug Fix Agent; QA then un-xfails `test_dk1_*` and `test_dk1b_*`.

## Student decision required
none
