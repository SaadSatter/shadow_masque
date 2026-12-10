# P02 and P03 external playtests: invitation and session-instruction drafts

**Status:** Structure approved by Saad (decision #301): single core-loop session against TR-3; blind TR-2 vs TR-3 comparison deferred; TR-3 items are supplemental observer notes; frozen protocol and its version preserved; neutral "Rival" label. Times, places and URLs stay placeholders for Saad. Saad sends and runs.
The frozen kit (PROTOCOL.md, CONSENT.md, QUESTIONNAIRE.md, OBSERVATION_TEMPLATE.md, decision #126) is not changed by this file. The extra TR-3 observations below are **observer notes added to the existing sheet**, not new questionnaire items, so the protocol version stays the same. If Saad wants them as scored items, that's a new protocol version recorded in LOG.md first.

Placeholders to fill in: `[DATE/TIME]`, `[PLACE or LINK]`, `[BUILD URL / COMMIT]`.

---

## 1. Invitation (P02, 12-11; reuse for P03, 12-12)

> Subject: 20 minutes to playtest a small two-player game?
>
> Hi [first name],
>
> I'm building *Shadow Masque*, a small 2D game for my Columbia class (AI in Practice: Building Games). Two rivals sneak through a dungeon full of guards, steal uniforms to disguise themselves, and try to take each other down.
>
> Would you play it for about 20 minutes on **[DATE/TIME]**, at **[PLACE or video call LINK]**? You play a few short rounds (five minutes at most each) against a computer-controlled rival and answer a few quick questions afterwards.
>
> - No experience needed, and nothing to install [if hosted: it runs in your browser].
> - It's anonymous: I won't record your name, only a player code, my written notes and your answers.
> - No audio or video recording unless you agree to it on the day.
> - You can stop at any time.
>
> You should not have seen or played the game before, and you shouldn't be in the class project team. If you can make it, just reply with a time that works. Thanks!
>
> Saad

Eligibility check before confirming (PROTOCOL §1): external person, not Saad, not on the project, not an agent. A returning player (P01) is marked as returning and does not replace a fresh one.

---

## 2. Session instructions for the facilitator (P02 and P03)

**Session type:** A (core loop), with the rival seat set to **TR-3**. Not Session B: there's no blind comparison.

### Before the player arrives
1. Build: TR-3 playtest build, commit `e7a3145`, worktree `../sm-play-rc4-tr3`, launched with `SM_RIVAL=tr3 uv run --frozen --extra online python -m server --host 127.0.0.1 --port 8791 --rival ai --playtest --neutral`, public URL `[BUILD URL]`. Record the URL or commit, and TR-3 weights sha `7723bcee…7ab`, on the sheet header. TR-2 (`254690a8…`) is the immutable fallback and is **not** swapped in mid-session.
2. Check that the round timer shows 5:00 (3,600 frames) at round start (PROTOCOL §4 item 6).
3. Consent option: (a) notes only, unless you've seen the round file save, in which case (b) is allowed (CONSENT.md, "Logging rule").
4. Have ready: consent script, player-code card (P02 or P03), controls card, observation sheet, questionnaire, and a visible clock.
5. Choose the player's start (West Cells or East Tower) and seed from the pre-written list. Don't choose on the day.

### Script (about 20 minutes; PROTOCOL §2, Session A)
| Time | Step |
|---|---|
| 0:00 | Read CONSENT.md aloud, word for word. Player code card. Ask separately about audio and video |
| 0:03 | Controls card, plus exactly: "Bring your rival's hearts to zero before they do it to you. Guards attack anyone who is not in uniform." Nothing else |
| 0:05 | Round 1 (up to 5 min). Observer fills the sheet |
| 0:10 | Round questions (part R). Note any rematch request and its seconds **before** offering one |
| 0:11 | Round 2 (up to 5 min), then questions |
| 0:17 | Round 3 only if time allows and the player wants it |
| 0:17 | End questions (part E), then the debrief |

### Do not coach (decision #300)
- Don't suggest finding, chasing or fighting the rival. Don't say where it is, and don't hint that waiting or exploring matters.
- Answer controls questions only ("what does this key do?"). For anything else, say: "I can't help with that one, do what you think."
- If a round stalls, let it run to time-up. A time-up draw is data, not something to rescue.

### Extra observer notes for TR-3 (decision #300; facts on the sheet, with times; no interpretation)
| Code (suggested) | Write down |
|---|---|
| `ENC1` | Clock time of the **first meaningful encounter**: the rival is in the player's view and either one moves toward the other or a blow is exchanged. If none happens, write "none" |
| `ENC` | Each later encounter, with who approached whom ("rival approached", "player approached", "both"), and whether it was natural (crossing paths) or sought |
| `PURSUE` | The rival visibly moves toward or follows the player |
| `IDLE` | The rival in view standing still or waiting for about 10 s or more, with start and end time |
| `NOENG` | About 60 s or more with no contact or no blows while the rival is in view (this also feeds the #235 stalemate check) |
| `STALL` | The player uses or repeats a tactic that avoids the rival until time-up (hiding, waiting in one place, staying in uniform near guards). Write the place and how many times |
| `SPIKE` | The rival steers around or jumps over spikes where a player or guard might have fallen, or the player remarks on it |
| `FIGHT` | Each sword exchange: who struck first and the outcome |
| Spoken | Word-for-word remarks about the rival's challenge, fairness, or "it's just waiting", "where is it?" |

The existing part R questions already cover tension (R1) and fairness (R4). Don't add spoken questions about engagement, because that would change the protocol.

### Acceptance criteria (decision #235, applied unchanged)
- **Technical:** any policy error, fallback, crash, aborted duel or failed weights check sends the session to Bug Fix and QA.
- **Stalemate:** in at least 2 players' sessions, a round ends in `draw:time_up` or has no blows in its last 60 s with the rival in view, plus an observer note.
- **Experience:** at least half the players (minimum 3) rate enjoyment 3/5 or lower and complain, or at least half stop early.
- **Decision #300:** if TR-3 shows significant non-engagement or another substantive gameplay weakness, the orchestrator returns the evidence to Saad for the final policy decision. Agents don't decide this.

### After the session
- Raw sheet to `docs/final/playtest/sessions/`, one file per session. Facts only. The interpretation in LOG.md section 6 is written by Saad alone.
- If consent (b) was used, round files to `docs/final/playtest/telemetry/`. The orchestrator can then ask the telemetry analyst for counts (time to first encounter, time-ups, idle spans).
- Record "stopped at mm:ss" with no reason unless the player gives one.

### Debrief line about the rival (Saad's wording, decision #301; say it only after all feedback is collected)
> "The rival you played against was controlled by a reinforcement learning policy trained through simulated gameplay. This playtest helps us understand how its learned behavior translates into an actual human gameplay experience."

Don't mention TR-3's known exploration weakness, waiting or time-ups, before, during or after the session.
