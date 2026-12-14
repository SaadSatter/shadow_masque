<!-- Saad's own record, supplied and approved 2026-12-14. Verbatim; agents must not edit. The session date and build were confirmed later by Saad and are given in the correction note. -->

> **Correction note (2026-12-14, added with Saad's approval; Saad's record below is unchanged, except that Saad renamed its title from "Comparative Release Playtest" to "Comparative Human Playtest").** The scripted opponent in P04 was the spike-aware baseline **`baseline-4-spk1`** ("Baseline-4, spike-aware v1 (scripted)", `agents/spike_aware.py`), **not** `versus-baseline`. `baseline-4-spk1` already exists, unchanged, in both Gold tags (`gold` eb997e6 and `gold-controls-panel` c19f500), and it was one of the opponents in the TR3-EVAL suite. It is **not** Gold's default playable baseline: in Gold, the "baseline" mode plays `versus-baseline`, and the hosted Gold archive does not include `spike_aware.py`. **Session date:** 2026-12-14, early morning (about 01:00 ET), confirmed by Saad. **Build:** the `gold-controls-panel` release (c19f500) plus one local, unreleased change selecting the spike-aware `baseline-4-spk1` as the playable scripted baseline (confirmed by Saad; the change was later committed locally as 94083ec). TR-3 and everything else as released. Launch configuration and seeds: not recorded. The record's "Release" line ("confirm session build") is answered by this; P04 is not a test of the released default baseline. The baseline's spike avoidance is a scripted planner rule; the TR-3 behaviour the participant describes (approach and retreat, keeping up in combat, having to be chased) is consistent with TR-3's learned policy; P04 by itself does not show that this behaviour was learned. "The scripted baseline" in sections 1 to 8 means `baseline-4-spk1`.

# P04 — Comparative Human Playtest

**Milestone:** G4 — Gold Candidate  
**Session type:** Comparative trained-versus-scripted rival playtest  
**Release:** gold-controls-panel (candidate release; confirm session build)  
**Duration:** 20 minutes  
**Participant:** Anonymous; previous participation status unconfirmed  
**Consent:** Anonymized observations only  
**Telemetry:** Not collected  
**Condition order:** Scripted baseline followed by TR-3

## 1. Objective

Determine whether the released trained PPO rival provides a distinctive player experience compared with the implemented scripted baseline, particularly in tactical decision-making, predictability, environmental interactions and engagement.

This session addresses the G4 Creativity & Innovation criterion:

"The released agent gives the player something the scripted baseline cannot, and the release playtest shows it."

## 2. Match outcomes

All outcomes are reported from the human player's perspective.

| Opponent | Matches | Player wins | Player losses | Player win rate |
|---|---:|---:|---:|---:|
| Scripted baseline | 2 | 2 | 0 | 100% |
| TR-3 | 3 | 1 | 2 | 33.3% |
| Total | 5 | 3 | 2 | 60% |

The participant played the scripted baseline first, followed by TR-3.

## 3. Participant responses

The following responses are preserved verbatim and recorded before interpretation.

**Q1. What differences did you notice between the two opponents?**

The baseline isn't much of a challenge, while the AI can keep up.

**Q2. Did you have to change your strategy between opponents? How?**

The baseline, its easy, just throw your sword or run around until they fall in a trap. AI avoids all traps, and must be chased and fought to win.

**Q3. Was either opponent easier to predict or exploit? Why?**

AI was harder to predict because it sometimes run towards you and other times run away.

**Q4. Did either opponent surprise you with something it did?**

The AI treats guards and rival the same, and tries to win either way.

**Q5. Did you interact with traps, guards, disguises or combat differently depending on the opponent?**

Disguises mostly helped to reclaim weapons rather than tricking. Because at the end we have to win the fight. Avoiding all guards or fighting all guards doesnt help. But forcing baseline to hit a trap is easier.

**Q6. Which opponent would you prefer to play against again, and why?**

The AI because it was more challenging and interesting

## 4. Interpretation

### Tactical adaptation

The participant reported that the scripted baseline could be defeated through relatively straightforward strategies, including throwing swords and luring the opponent into environmental traps.

Against TR-3, the participant reported that these strategies were less effective and that winning required actively pursuing and fighting the rival.

This suggests that the trained policy changes the player's decision-making process rather than simply increasing the difficulty of the same encounter.

### Predictability and engagement

The participant found TR-3 harder to predict because it alternated between approaching and retreating. This required the player to respond to changing tactical behavior rather than consistently exploit a predictable strategy.

The participant explicitly preferred playing against TR-3 again because it was more challenging and interesting.

### Environmental interactions

The participant reported greater difficulty exploiting environmental traps against TR-3 than against the scripted baseline.

This qualitative finding is consistent with the broader motivation for improving the trained rival's environmental awareness. It does not establish that TR-3 is universally immune to traps.

### Disguise limitations

The participant primarily used disguises to recover weapons rather than deceive the opponent. This indicates that the disguise mechanic currently provides practical combat utility but does not necessarily deliver the intended deception experience.

The finding is consistent with earlier feedback concerning the limited strategic value of disguises.

## 5. Findings and disposition

| Finding | Player consequence | Classification | Proposed owner | Proposed disposition |
|---|---|---|---|---|
| Scripted baseline is easier to exploit through traps and sword throws | Reduced tactical challenge | Comparative design finding | Design Lead / ML Agent | Retain baseline as comparison mode |
| TR-3 requires more active pursuit and combat | Greater tactical engagement | Positive design finding | Design Lead / ML Agent | Retain TR-3 |
| TR-3 alternates between approaching and retreating | Reduced perceived predictability | Positive behavioral finding | ML Agent | Retain current policy |
| Participant prefers TR-3 | Increased willingness to replay | Positive engagement finding | Design Lead | Retain trained rival |
| Disguises primarily provide weapon recovery rather than deception | Intended stealth experience is only partially realized | Design limitation | Design Lead | Accept for G4; investigate in future development |

No software defect was identified in the supplied questionnaire responses. No corrective implementation is proposed.

## 6. Limitations

- The comparison involved one participant and five matches.
- The participant's previous participation status is unconfirmed; this session is not counted as an additional distinct external player.
- The scripted baseline was always played first, so ordering and learning effects cannot be excluded.
- The responses and match outcomes are participant-reported.
- No telemetry was collected, so specific action sequences and trap interactions cannot be independently reconstructed.
- Exact seeds and starting-condition equivalence were not recorded in the supplied session details.
- The results support a qualitative comparison with Shadow Masque's implemented scripted baseline, not a statistically significant claim or a claim about every possible scripted opponent.

## 7. Proposed student decision

I chose to retain TR-3 because the comparative playtest demonstrated a meaningful difference in how the player approached the duel. Against the scripted baseline, the participant could rely on predictable strategies involving sword throws and environmental traps. Against TR-3, the participant reported having to actively pursue the rival and adapt to its decisions.

The participant's preference for TR-3 supports my goal of creating a challenging and engaging opponent that prepares players for competitive human-versus-human gameplay.

I also acknowledge that the disguise mechanic has not fully achieved its intended deception experience. I consider this an acceptable design limitation for G4 because the core competitive combat experience remains playable and engaging.

The comparative evidence supports retaining the current release without additional gameplay or model changes.

## 8. Creativity & Innovation conclusion

P04 provides direct comparative player evidence that the trained rival contributes a distinctive tactical experience beyond that demonstrated by the implemented scripted baseline.

The participant reported that predictable environmental exploits were less effective against TR-3, that the rival's approach and retreat behavior was harder to anticipate, and that active pursuit and combat were necessary to win.

The participant preferred the trained rival because it was more challenging and interesting. These findings support the contribution of learned tactical decision-making to Shadow Masque's player experience, while acknowledging the limitations of the small qualitative sample.
