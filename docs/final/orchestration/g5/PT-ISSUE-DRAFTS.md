# Draft closure comments: playtest issues PT-1 to PT-7 and PT-9 (G5-TRK)

Drafted 2026-12-17 on `task/G5-TRK` (base `g5/closure` @ e2b5098). **Nothing here has been posted, and no issue has
been closed** (decision #356; decision D12: "Prepare the issue updates for review before posting them." and "Do not
close an issue simply because development is ending."). Saad reviews each draft and posts it himself, or tells an
agent to. The classification and the recommendation are the Tech Lead's reading of the records, for Saad to accept or
change; they are not decisions.

Issues are on `SaadSatter/shadow_masque`. All eight are open at the time of writing (`gh issue list --state all`);
there is no PT-8 issue (PT-8 is the dive-kick task PT-DK, PR #68, which has no issue). Issue #52 has one comment
(Saad, 2026-12-06, the PT-1 rejection); the others have none.

Classes used: **resolved** (the reported behaviour was changed and verified), **accepted limitation** (a known
remaining weakness that Saad accepted or that a gate documented), **deferred** (work consciously left for later),
**unresolved defect** (a reproducible fault still present). Every issue below is classed **resolved**; where a part is
an accepted limitation it is listed under "Remaining limitation". No issue is classed deferred or unresolved, and the
evidence for that is stated, not assumed.

## Summary table

| Issue | Class | Fix (dev PR, merge commit) | Saad's acceptance | Recommend |
| --- | --- | --- | --- | --- |
| #52 PT-1 side-scroll visibility | resolved (Saad: "acceptable for now"); design limitation accepted | #61 `b3f84ac` then PT-1R #62 `4568dbf` | #247, 2026-12-09 | close, keeping his wording |
| #53 PT-2 jump over opponent | resolved | #56 `afddd45` (+#58 `8070bb2` docs) | #228, #229, #230, #234 | close |
| #54 PT-3 opponent health HUD | resolved (feature delivered) | #57 `8f0560d` | #227, #234 | close |
| #63 PT-4 thrown sword drops in front | resolved (rule change) | #72 then integrated #73 `8f8072b`; later RC4-THROW fix | #249(b), #269, #271 | close |
| #64 PT-5 flip through a closed gate | resolved; accepted limitation (documented QA notes) | #71 `a94303f` | #249(a), #269 | close, noting the limitation |
| #65 PT-6 spikes unharmed | resolved (rule change); accepted limitation (rival avoidance) | #74 `be6afaf` | #249, #258, #259, #264 | close, noting the limitation |
| #66 PT-7 knockdown balance | resolved (rule change); accepted limitation (TR-2 weakened, TR-3 retrained) | #75 `8babd41`, #76 `a7f34ff`, #79 `25f7f06` | #248, #250, #251, #254, #278, #279, #281 | close, noting the limitation |
| #67 PT-9 gameplay instructions panel | resolved (feature delivered) | #69 `9b551c8`, #70 `239f2cf`, #80 `1d2583d`; extended by #87 `c19f500` | #258, #260, #261, #262, #263 | close |

Evidence limits that apply to the whole set: (a) **REVIEW_LOG.md has Gate 3 rows only for PT-1, PT-2, PT-3, PT-1R,
PT-DK**; for PT-4 to PT-7 and PT-9 the gate record is `STATUS.md` (2026-12-07 to 2026-12-09 entries) and the QA and
Evaluation reports, which are on `main` under `docs/final/orchestration/reports/`. (b) Reports cited by file name are on the
repository's `main` at base e2b5098. Four early reports exist only as commits on gate branches and are cited by commit
and marked "gate branch, not on `main`": PT-4 QA `5e40037`, PT-5 QA `6938f37`, PT-6 QA `0294fd1` and PT-456-ML
`89056f8`. Decision #358 asks that the submission not depend on temporary branches, so the orchestrator should preserve
those four under `g5/` or accept the gap. This task does not copy them. (c) Saad's own later playtests
RC4 (2026-12-08) and RC5 (2026-12-09, "satisfied", decision #295) exercised these mechanics on the integrated build
`d312a56`; they are cited as human evidence where they cover the item. (d) Each fix was verified by automated QA and
Evaluation; the only human verification is Saad's own playtests, and P02 and P03 (different external players) at
session level. Nothing was re-tested by a new human playtest for the whole set after the final rules.

---

## #52 PT-1: continuous side-scroll visibility when stationary

**Classification: resolved, accepted by Saad as acceptable for now. Recommendation: close, quoting his wording.**

Draft comment:

> Closure proposal for review (not posted by an agent).
>
> **Observation (Saad, 2026-12-05, verbatim in `PLAYTEST-FINDINGS-2026-12-05.md` section 1):** the stationary player's room felt like an isolated map; the rival appeared and disappeared suddenly at the visible edge. Constraint: do not expose hidden opponent positions or give the AI extra information.
>
> **Decisions:** #226 (workflow), #228 (O1 + O4 render-only), #231 (presentation), then #240 (2026-12-06, "I reject PT-1's current visual design"), #241 and #242 (PT-1R: full-viewport, 11-column human view, humans only, AI keeps R-V43), #243 to #246, and #247 (2026-12-09): "The side-scrolling and full-screen visibility are acceptable for now."
>
> **Implementation:** render-only first attempt PR #61 (`b3f84ac`), rejected visually by Saad on 2026-12-06 (comment above); revision PT-1R, PR #62 merged `4568dbf`. The AI path is byte-identical (Eval: observation, encoder, weights unchanged).
>
> **Verification:** `reports/PT-1-qa.md`, `PT-1-fix-qa.md`, `PT-1-c1-qa.md`, `PT-1-INT-qa.md` (render-only round); `reports/PT-1R-qa.md` ACCEPT WITH NOTES, `PT-1R-eval.md` ACCEPT WITH NOTES (no leak reproduced, held-out set untouched, AI path unchanged). Full suite 3786 passed at `ae8b1c0` (REVIEW_LOG 2026-12-06, PT-1R). Human: Saad's RC3 playtest 2026-12-09 (quoted above), and RC5 on 2026-12-09 ("satisfied", #295). External: P02 (2026-12-11) and P03 (2026-12-13) reported no visibility issue (no such finding in `playtest/LOG.md` sections 11 and 12).
>
> **Remaining limitation (documented, accepted):** Saad's acceptance is "for now". The human-versus-TR-2 sight asymmetry (humans see 11 columns; the AI keeps its own sight rule) and the human-versus-human wall-clamping asymmetry are disclosed in the docs (#245; `docs/RULE_SOURCE_MAP.md` R-V48, 916 of 5,196 enumerated non-wall cell pairs have one-way visibility, a count of cell pairs, not of gameplay frequency, #246). A follow-up for the edge strip (PT-1R-A2, #243) was approved as a separate task; this review found no record that it was built.
>
> **Proposal:** close as resolved. Close wording suggestion: "Accepted for now by Saad (decision #247); asymmetries disclosed; edge-strip follow-up: no record that it was built."

Open question for Saad: keep his "for now" in the close comment, or leave the issue open for the edge-strip follow-up.

## #53 PT-2: jump over opponent interrupted mid-jump

**Classification: resolved. Recommendation: close.**

> Closure proposal for review (not posted by an agent).
>
> **Observation (Saad, 2026-12-05, verbatim, `PLAYTEST-FINDINGS-2026-12-05.md` section 1):** a jump over the rival is struck mid-air and the player ends up back in front. Constraint: no unconditional jump invulnerability.
>
> **Decisions:** #226, #228 (rival lunge misses a jumping rival from move frame 7, parry kept), #229 (running flips use the same window; in-air parry kept), #230 (move frame 7 counted from move start), #232 (re-pin and test approvals), #234 (merge approval for PR #56).
>
> **Implementation:** PR #56 merged `afddd45` (rule R-V22a, `docs/RULE_SOURCE_MAP.md`; failing test first); PT-2-DOC docs PR #58 merged `8070bb2` (old-rule labels and H7 disclosures).
>
> **Verification:** root cause confirmed independently by QA (`reports/PT-2-qa.md`); `PT-2-fix-qa.md` ACCEPT WITH NOTES; `PT-2-c1-qa.md`; `PT-2-eval.md` ACCEPT WITH NOTES (Gate 2, TR-2 impact measured by `PT-2-ml.md`); `PT-2-DOC-qa.md`, `PT-2-DOC-eval.md`. REVIEW_LOG: PT-2 Gate 3 FAIL then PASS after cycle 1 (2026-12-05), full suite 3582 passed. Human: no jump-over finding is recorded in Saad's later playtests (RC3, RC4, RC5) or in P02 and P03.
>
> **Remaining limitation:** none recorded. The TR-2 policy was measured against the changed rule (`PT-2-ml.md`) and later superseded as the default by TR-3.
>
> **Proposal:** close as resolved.

## #54 PT-3: opponent health HUD (student-requested feature)

**Classification: resolved (feature delivered). Recommendation: close.**

> Closure proposal for review (not posted by an agent).
>
> **Request (Saad, 2026-12-05, verbatim):** show the opponent's remaining health at the bottom of the screen, three hearts, both seats, without revealing location, disguise status or hidden information.
>
> **Decisions:** #226; #227 ("Approve display-only (Recommended)": display-only `hud.opponent_hp` and `hud.opponent_max_hp`, outside the observation and the AI encoder); #233 (test allowlist edge); #234 (merge).
>
> **Implementation:** PR #57 merged `8f0560d`.
>
> **Verification:** `reports/PT-3-qa.md`, `PT-3-c1-qa.md` (after bug-fix cycle `PT-3-c1-bug-fix.md`), `PT-3-eval.md` ACCEPT (no leak; observation unchanged). REVIEW_LOG 2026-12-05: PT-3 Gate 3 PASS, full suite 3501 passed. Human: part of the later playtest builds and of Gold; no HUD finding is recorded in any playtest record.
>
> **Remaining limitation:** none recorded.
>
> **Proposal:** close as resolved.

## #63 PT-4: thrown sword sometimes drops in front instead of travelling

**Classification: resolved by a rule change Saad chose. Recommendation: close.**

> Closure proposal for review (not posted by an agent).
>
> **Observation (Saad, 2026-12-09, verbatim):** "Sometimes when I throw my sword, it simply drops directly in front of me instead of traveling forward." Recorded as an observation, not a confirmed root cause (#247).
>
> **Finding (QA reproduction, commit `5e40037`, ACCEPT WITH NOTES; on a gate branch, not on `main`):** no engine defect; the sword stops at the room edge (R-V08), which looks wrong on the continuous viewport, and flight was visible for only about 2 ticks (`STATUS.md`, 2026-12-07 entry for PT-4 QA).
>
> **Decisions:** #247, #249 (PT-4: "(b) Cross into next room": a thrown sword continues into the linked room, a rule change), #267, #269, #271 (merge order). Saad later asked for further throw-timing work after RC4 (decisions #289, #290-RC4: throw release frame, heart loss synchronised with the visible hit, victory overlay delayed until the death animation completes).
>
> **Implementation:** PR #72 `614b9b1`, superseded by the integrated PR #73 `8f8072b` (PT-4 onto PT-5); throw timing and death animation in RC4-THROW (`reports/RC4-THROW-*.md`, merged into `experiment/scroll` and shipped in `gold`).
>
> **Verification:** `reports/PT-4-impl-qa.md` ACCEPT WITH NOTES, `PT-4-impl-eval.md` ACCEPT WITH NOTES (no leak; TR-2 never throws), `INT-PT4-merge-qa.md` ACCEPT, `RC4-THROW-qa.md` and `RC4-THROW-fix2-qa.md` ACCEPT, `RC4-THROW-eval.md` ACCEPT WITH NOTES. Human: Saad's RC5 playtest (2026-12-09 and 10) "satisfied", no issues reported (#295); P02 reported that sword throws were a successful tactic.
>
> **Remaining limitation:** a thrown sword can come to rest on a tower tile (`QA` note, "design call", `STATUS.md` 2026-12-07); Saad decided sword-on-tower handling in #269.
>
> **Proposal:** close as resolved.

## #64 PT-5: TR-2 appears to flip through a closed gate

**Classification: resolved; with two documented limitations. Recommendation: close, noting them.**

> Closure proposal for review (not posted by an agent).
>
> **Observation (Saad, 2026-12-09, verbatim):** "When the trained AI attempts to avoid traps, it sometimes appears to flip through a closed gate." Observation, not a confirmed root cause (#247).
>
> **Finding (QA reproduction, commit `6938f37`; on a gate branch, not on `main`):** engine defect reproduced: moves were validated only at planning, so flips and runs could cross a gate that slammed after planning.
>
> **Decisions:** #249 ("(a) Stop at last open cell": a move crossed by a closing gate ends at the last cell before the barred gate, no damage), #267, #269 (merge order).
>
> **Implementation:** PR #71 merged `a94303f` (Bug Fix Agent, `reports/PT-5-impl-bug-fix.md`).
>
> **Verification:** `PT-5-impl-qa.md` ACCEPT WITH NOTES (full suite 3936 passed, +12 new tests), `PT-5-impl-eval.md` ACCEPT WITH NOTES (V7-1/B and V7-7/B re-measured, as ML Agent's `PT-456-ML` (commit `89056f8`, gate branch) showed TR-2 exploited the gate crossing in 71 of 2,208 games). Human: RC4, RC5 and P02 and P03 reported no gate-crossing finding.
>
> **Remaining limitations (documented by QA, not defects in the reported behaviour):** a rival shoved into an open gate cell can walk out; hang climbs and hit pushes are not cut by a slamming gate (`PT-5-impl-eval.md` note F8, QA N1 and N2). They matter for the policy only on a new layout.
>
> **Proposal:** close as resolved; list the two limitations in the close comment.

## #65 PT-6: TR-2 appears to stand or walk over spikes unharmed

**Classification: resolved by a rule change; the AI's weakness is an accepted limitation. Recommendation: close, noting it.**

> Closure proposal for review (not posted by an agent).
>
> **Observation (Saad, 2026-12-09, verbatim):** "The trained AI sometimes appears to stand or walk over spikes without suffering the expected consequences." Observation, not a confirmed root cause (#247).
>
> **Finding (QA reproduction, commit `0294fd1`, ACCEPT WITH NOTES; on a gate branch, not on `main`):** a careful step over spikes was legitimate under R-C13, and a push-back onto sprung spikes did not impale (a rule gap; 432 frames alive on spikes in 6 baseline seeds); no render defect.
>
> **Decisions:** #249 ("Push impales"), then Saad's revision #258 ("Careful stepping currently grants spike immunity under R-C13. I do not want this mechanic in Shadow Masque": active spikes kill either rival regardless of movement type; guards immune), #259 (guards spring spikes; any occupancy of a spike cell kills; protected hits on a downed rival have no push), #264 (valid hits can push a rival onto spikes; "Accept and disclose the weakness. Do not add hardcoded movement restrictions ... or retrain at this stage"), #267, #268 (Option C: new spike-aware bot subclasses, TR-2 untouched), #270, #271, #274.
>
> **Implementation:** PR #74 merged `be6afaf` (lethal spikes and spike-aware bots `spk1`).
>
> **Verification:** `PT-6-impl-qa.md` ACCEPT WITH NOTES (4050 passed, +21 QA probes), `PT-6-eval.md` ACCEPT WITH NOTES (provisional until the PT-7 re-measurement), `PT-6R-RR-rules-reviewer.md`. Human: RC4 and RC5 covered lethal spikes; P02 died to spikes early and Saad classed it as a learnability observation (`playtest/LOG.md` 11.5).
>
> **Remaining limitations:** (1) TR-2 did not learn spike avoidance (the encoder shows spike cells, but TR-2 was trained when spikes were harmless); decision #264 accepts and discloses this; TR-3 is trained on the final rules and is the default rival. (2) The playable scripted baseline died to spikes beside the guard (Saad, 2026-12-15); fixed as SPK-DEATH (PR #105, Gate record in REVIEW_LOG 2026-12-17, 0 spike deaths in 90 QA runs, with the caveat that early sword losses against an active opponent remain).
>
> **Proposal:** close as resolved; list (1) and (2) in the close comment.

## #66 PT-7: knockdown combat balance (stabbing a downed player)

**Classification: resolved by rule changes Saad specified; the AI consequences are an accepted limitation. Recommendation: close, noting them.**

> Closure proposal for review (not posted by an agent).
>
> **Observation and proposed design (Saad, 2026-12-09, verbatim):** TR-2 could stab a knocked-down player. Proposed: no direct sword damage to a knocked-down character until recovery; disarm possible with 25% probability; one attempt per knockdown; equal for humans, TR-2 and scripted opponents; hazard damage unchanged.
>
> **Decisions:** #248, #250 (disarm on knockdown at 25%; lunging does nothing; no re-knockdown; thrown sword and guards protected), #251 (every successful knockdown carries the 25% roll; guaranteed dive-kick disarm removed; guards have three hearts), #254, #273, #276, #278 (guard recovery 12 frames, turning, new post for a stuck guard), #279 (merge #75; plan retraining), #281 (merge #76 and #77).
>
> **Implementation:** part 1 PR #75 merged `8babd41` (knockdown protection, 25% disarm roll, `spk2` and `spk3` bots); follow-up PR #76 `a7f34ff` (picking up a sword breaks a disguise); part 2 guard combat integrated as PR #79 `25f7f06` (with the `spk4` bot).
>
> **Verification:** `PT-7-p1-qa2.md` ACCEPT WITH NOTES, `PT-7-p1-eval.md` ACCEPT WITH NOTES (33,600 TR-2 games, no leak), `PT-7-pickup-qa.md`, `PT-7-pickup-eval.md`, `PT-7-p2-qa.md`, `PT-7-p2-qa2-qa.md` ACCEPT WITH NOTES, `INT-P2-qa` ACCEPT WITH NOTES (4254 passed, 71 skipped, 49 xfailed, 0 failed), Gate 2 `f4402db` (#283). Human: RC4 (2026-12-08) focus list included knockdown protection, disarming and guard recovery; RC5 (2026-12-09) "satisfied" (#295); P03 session-level pass.
>
> **Remaining limitation:** the rule change cost TR-2 its edge: TR-2's greedy win rate against the spike bots fell from 0.685 to 0.410 under PT-7 (`PT-7-p1-eval.md`; `STATUS.md` 2026-12-08). Saad chose to plan retraining (#279); TR-3 was trained once on the final rules and evaluated (TR3-EVAL REJECT on C1 and C5; selected by documented exception, #300; `docs/final/orchestration/TR-1-CONSOLIDATED-REPORT.md` and the TR-3 records). That limitation is outside the scope of this issue and is already recorded.
>
> **Proposal:** close as resolved; point to TR-3 for the AI consequence.

## #67 PT-9: gameplay instructions panel on the web page

**Classification: resolved (feature delivered, later extended). Recommendation: close.**

> Closure proposal for review (not posted by an agent).
>
> **Request (Saad, decision #258):** a gameplay instructions panel on the web page. Brief: `docs/final/orchestration/tasks/PT-9.md`.
>
> **Decisions:** #258, #260 (acceptance criteria), #261 ("Keep smooth fit-to-width": the two-player canvas scales to the width available), #262, #263 ("Accept and merge now" for the training smoke wall-clock failure treated as environmental).
>
> **Implementation:** PR #69 merged `9b551c8`; integration fix PR #70 `239f2cf` (INT-89, stale dive-kick assertion); documentation sync PR #80 `1d2583d` (DOCS-PT9). Extended after P02's onboarding feedback by the in-game Controls panel, PR #87 merged `c19f500` (tag `gold-controls-panel`), and by the post-Gold tutorial mode (TUT-1, PR #103).
>
> **Verification:** `PT-9-qa.md` REJECT (table overflow, then fixed in `PT-9-fix.md`), `PT-9-qa2.md` ACCEPT WITH NOTES (20 Chrome runs clean), `INT-89-qa` ACCEPT WITH NOTES, `DOCS-PT9-qa2.md` ACCEPT. Controls panel: CI run 49211981243 (4746 passed, 72 skipped, 49 xfailed, Python 3.11 and 3.12) and P03 (2026-12-13): the player used the panel and adapted quickly (`playtest/LOG.md` section 12). Note: a dedicated QA report for PR #87 and the end screen (#99) was not found; a new targeted check, task G5-QA-UI, is separate and must be labelled new when it reports.
>
> **Remaining limitation:** panel wraps below the canvas at 1280 px and the two-player canvas scales to a non-integer zoom (QA F1 and F2, accepted in #261).
>
> **Proposal:** close as resolved.

---

## What Saad should decide before posting

1. Accept or change each classification. Each is a reading of the records, not a decision.
2. #52: keep "acceptable for now" in the close comment, or leave open for the PT-1R-A2 edge-strip follow-up.
3. Confirm that REVIEW_LOG has no Gate 3 row for PT-4 to PT-7 and PT-9 (the gate evidence is in STATUS.md and the reports). Adding a REVIEW_LOG row for them is the orchestrator's decision, not this task's.
4. Whether to post the comments (and close) himself.
5. Date discrepancy to resolve before PT-4 to PT-7 are quoted with a date: the findings and decisions #247 to #251 are
   dated 2026-12-09 in `PLAYTEST-FINDINGS-2026-12-05.md` section 4 and `DECISIONS-2026-11-28.md`, but issues #63 to #66
   were created on 2026-12-06 (20:49 UTC, per `gh`) and already cite "decisions #247/#248", and decisions #265 to #274
   are dated 2026-12-07 and 2026-12-08, before #247's date. The drafts above copy the repository's dates and do not
   settle this. Saad says which date the RC3 playtest took place.
