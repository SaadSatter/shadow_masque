---
handoff_id: HO-INT-P-eval
task_id: INT-P
date: 2026-12-05 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/INT-P-eval.md@origin/main (c70fa7a and later); docs/final/orchestration/reports/INT-P-qa.md@795147cc54c8a5899350334549ffbfebdc5dbb21; docs/final/orchestration/proposals/INT-final-candidate.md@cea49cbc959b58cea67b786152b9ccee2b997daf (origin/task/INT-P)
source_branch: gate/INT-P-eval
source_commit: 795147cc54c8a5899350334549ffbfebdc5dbb21
reviewed_commit: cea49cbc959b58cea67b786152b9ccee2b997daf (proposal); 795147c (QA)
verdict: ACCEPT WITH NOTES
scope: Gate 2 on the INT-P proposal (documents and code read; no run, no H7 run, no H7 data file opened)
next_action: orchestrator passes the proposal, QA N1-N5 and E1-E8 below to Saad for the section 10 decisions
student_decision_required: yes (the proposal's eight section 10 questions; none answered here)
---

# INT-P: evaluation-specialist report

Status: done

## Work completed
Read QA's report at 795147c first, then the 286-line proposal and the Tech Lead's report at cea49cb. Checked the claims the brief names against code at d046f33 (`agents/modes.py`, `agents/rl/policy.py`, `server/match.py`, `tools/eval/run_h7.py`, `evaluation/h7_decision.py` by name only, `tests/test_e1_i_docs.py`) and the `git diff 58b6115 d046f33 -- tools/eval/run_h7.py`. Ran no tests, no training, no H7, no paid call. I did not open `H7.json`, `H7.manifest.json` or `ledger.jsonl`. I read the 40-hex pointer in `H7.frozen_commit` only through `git grep` output (it names commit 58b6115, which is a code path, not data).

## Paths
- `docs/final/orchestration/reports/INT-P-eval.md` (this file). No tests added: nothing here needed a new fact test beyond QA's four.

## Verdict
**ACCEPT WITH NOTES.** The proposal's evidence is honest and bounded, the integration design keeps the hidden-information boundary, and nothing in it spends or weakens H7. No leak found, no held-out reach found. Eight notes follow (E1 to E8). E1 is a sequencing defect in section 7.2 that would make the H7 run refuse; it should be fixed in the proposal before Saad authorises anything. No Gate 2 defect is routed to the Bug Fix Agent because no code exists yet to be defective.

## Acceptance criteria → evidence
| # | Item in brief | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Rival provenance (#209 item 4) complete for TR-2 | yes | Proposal section 2 gives weights SHA-256 (`254690a8...6ebab`, 428,208 bytes, QA re-hashed), format, 251-64-64-9 sizes (QA ran `load_net` with warnings as errors: `encoder_valid` True), seed, updates, mix, run commit 88e9978, encoder and executor hash prefixes (QA re-hashed both), `RIG_TRAP` masked, last-weights export with `checkpoint_chosen_by_score` false, replay 10/10 and 31/31. Missing and stated as missing: game-path versus runner-path parity on the scroll line (section 2, correct: skipped by `PINNED_T22`). Provenance of the effective rival (what a player faces) is therefore complete for the weights and incomplete for the integrated path until INT-I's parity test exists (E3) |
| 2 | Greedy default | yes | `agents/modes.py::_rival_class/_rival` builds `policy.PolicyMacro(net, MACRO_EVERY, 6)` with no `sampler`; `PolicyMacro` uses `self.net.act` when `sampler is None` (`agents/rl/policy.py:136`). No front end passes `sampling`. `run_h7.py` has no sampling option (no `sampl`/`greedy` string in it); greedy is by construction, not a flag. Sampling closed (#211). The proposal's statement that low entropy and 26% repeated traces make the rival repeat itself against identical human inputs is a fair description, not a defect |
| 3 | Integration keeps hidden information and the online server boundary | yes, as a design | All three front ends read `agents/modes.py`; the server owns the controller and feeds it `ep.observe(seat)` and `ep.legal_actions(seat)` for that seat only (`server/match.py:139-140`). Inference is server-side; the client gets its own view and the controller's label. The change touches the weights pin, the build list and tests, no file in `pop/`, no encoder or executor byte. See E4 for the label and the Session B blind |
| 4 | Latency and reliability evidence adequate; cross-platform measurements named | partly | Desktop CPython: Tech Lead 838 decisions, median 0.16 ms, p99 1.4 ms, max 1.9 ms; QA 832 decisions, median 0.30 ms, p99 2.2 ms, max 13.6 ms under load; 0 policy errors, 0 fallbacks in both. Adequate for "not a desktop risk". Not adequate for release: see E5 and the measurement list under "Local inference performance" |
| 5 | H7 readiness elements | yes, with E1, E2, E6 | See "H7 readiness" below |
| 6 | Rollback choice | recommendation given | See E7 |
| 7 | Playtest plan and thresholds | plan sound, thresholds need two amendments | See E8 |
| 8 | No H7 run, no H7 data | yes | Nothing run. Files named only by `git diff --name-only` output and the incident document |

## Findings

**E1 [major, proposal text] The amended blob test cannot go in the re-freeze commit F.** Section 7.2 step 3 says the amended `tests/test_e1_i_docs.py` goes "in C's side or in F". `run_h7.check_frozen` diffs `<frozen commit>..HEAD` and refuses any changed path outside `allowed_after_seal()` = `H7.json`, `H7.manifest.json`, `evaluation/scenarios/validation_b.json`, `tests/test_t28prep_h7_rule.py`, `tests/test_t41_fix3.py`, the `suite.LEDGER_FILES` and `evaluation/heldout/H7.frozen_commit` (`tools/eval/run_h7.py:68-70, 123-147`). `tests/test_e1_i_docs.py` is not in that set. If the amendment lands in F, then `C..F` contains it and the run refuses. It must be in C (merged with INT-I or a separate commit before F), and F must change `H7.frozen_commit` alone. Reproduce from names only: `'tests/test_e1_i_docs.py' in run_h7.allowed_after_seal()` is False (not run by me; QA's fact test calls the same function, so a one-line assertion can pin it). Required test shape: C has the exemption for exactly the path `evaluation/heldout/H7.frozen_commit` and still compares every other `H7*` blob, PROTOCOL.md and `h7_decision.py`/`stats.py` to the seal aa2c0dd. Seal commit aa2c0dd does contain `H7.frozen_commit` (checked with `git show aa2c0dd --stat`), so the current test is correct as written and the exemption is a real, narrow weakening that Saad must approve.

**E2 [major, disclosure] `run_h7.py` has changed since the seal, and the authorisation must say so (QA N1 confirmed).** `git diff 58b6115 d046f33 -- tools/eval/run_h7.py` shows six commits (bb1bed3, 0adcb50, 0223355, 1430f52, 95aed19, 7d062d6): baseline-4 only (#202 D3), one claim per sealed file for any weights hash with a single-use owner token (D6, #203), the reference reported as a "symmetry reference" (baseline-4 against itself, so its wins minus losses is 0 by construction), strict token checks, and the frozen-check guard applied even on `--test-paths`. The sealed decision rule file `evaluation/h7_decision.py` and `evaluation/stats.py` are protected by a blob test and unchanged. Consequences to state in the authorisation, not to fix in code: (a) "wins minus losses at least baseline-4's own" (proposal 7.1) is, under the symmetry reference, "wins minus losses at least 0"; the authorisation and the H7 report should say so in those words; (b) the run script is part of the frozen state and is hashed into the authorisation (SHA-256 of `tools/eval/run_h7.py` at F, and of `evaluation/h7_decision.py`); (c) the report of an H7 result must list these post-seal changes next to the incident, as #203 asks for the incident. I did not verify the arithmetic of (a) in `h7_decision.decide`; the Evaluation Specialist who runs H7 should confirm it by reading, before F.

**E3 [minor] Parity and determinism checks need a CI-visible form and a neutral scenario.** Section 3.2 item 5 adds a game-path versus runner-path parity test "on a new scenario" and a determinism check against the TR2-cmp greedy rows that "skips in CI when absent". Two requirements: (a) the scenario for parity must be a development start chosen by a rule fixed before running (for example, the first tuning start), never an H6/H7 start and never chosen for how the candidate plays on it; (b) because the 80-row check reads a run folder that CI does not have, commit a small expected-hash fixture (say 8 rows: start id, seat, final state hash) so some determinism evidence runs in CI and on Saad's machine. Without (b) the only integration-equivalence evidence is a skipped test.

**E4 [minor] Controller label and the blind Session B.** The client receives "only its label" (proposal 13). The label of an integrated AI controller is `ppo-<sha8>`; the baseline's is another string. In Session B (X/Y blind) the facilitator and player must not see either; INT-I's leak test should assert that no weights path, hash prefix or controller name appears in any client message in the blind mode, as well as in the normal mode. In normal AI mode a visible label is a disclosure to the player, which is fine. Also confirm that the AI seat's identity under disguise is not changed by the integration (the encoder is byte-identical by QA's hash, so none is expected).

**E5 [minor] Latency evidence is desktop-only and small; the release needs these measurements before it is called measured.** Labelled in the section below. Sample size matters: 838 and 832 decisions with 0 errors bound the per-decision error rate at about 0.2% (rule of three, 95% upper bound), which supports "no error seen", not "reliable". The online budget (0.04 s) and the 12 Hz loop are the real constraints; the server comment at `server/match.py:81` says a slow controller must not stall the loop.

**E6 [minor] Everything after F is frozen for the whole tree, not only for evaluation files.** Section 7.3 item 8 says "no change ... that touch the run". The mechanism is stricter: any commit after F that changes a path outside the allowed set (including documents, `LOG.md`, `STATUS`-style files if they live in the checkout, G4 packaging) makes `check_frozen` refuse. Practical consequence: the H7 run must happen in a clean worktree at exactly F while ordinary G4 work continues on another branch, and the authorisation must say that worktree is the only place. A dirty tree is also refused (#64). Where the seed-key file lives (inside or outside the checkout) and whether the default `--out evaluation/runs/<id>` is created before or after the dirty check should be confirmed by reading `run_h7.py` lines 310-360 before the run; I did not trace it. Keep the key outside the repository.

**E7 [recommendation] Rollback.** Do not offer "set `RIVAL_*` back to the `SHIPPED_*` pair" as a rollback (proposal 8 row 2): that pair is encoder-invalid on the scroll line, `load_net` warns and `run_h7` refuses it, and it has no measured behaviour there. Recommended order for Saad: (1) the scripted baseline as the default AI mode on the scroll line, a one-constant or one-menu-default switch that keeps the game, the web build and the server working and is already tested (T22), labelled as the scripted rival and not as the PPO policy; (2) `git revert` of the INT-I merge only to undo (1)'s cause, not to restore ppo-run-1; (3) the official `1e24720` build as a whole-build last resort (it loses the scroll line, the side-scrolling levels and everything since). Note the cost of (1): decision #3 makes the PPO policy the AI rival, so a G4 build that falls back to the scripted baseline must say so in the README, the GDD and the recording. ppo-run-1 stays in the tree as legacy history only.

**E8 [minor] Playtest thresholds: two amendments.** Section 6.3 is labelled engineering judgement and is, correctly, not statistics. (a) The Experience trigger needs "at least half of the players, and at least three". With only P02 and P03 (the minimum the course asks for) it can never fire. Say so, and say that with fewer than three new players the experience row is descriptive only. (b) Nothing defines "too easy" or "the rival is not a threat". The text says "the rival beating the human is not a trigger", correctly, but the opposite risk is unguarded. Proposed addition for Saad to accept, change or reject: record, per round, the human's hearts lost and round length; a "no pressure" flag if in at least half of a player's rounds the human loses no heart and the round ends in a win, with R1 tension at 3 or below; two different players with that flag is reported as a difficulty finding for Saad's interpretation (never a training trigger by itself, same as the other rows). Also keep the coupling to H7 explicit: if playtests lead Saad to ask for a further training run, the candidate that H7 was spent on is no longer final. With one H7 claim and G4 on 2026-12-11, the safer order is to hold H7 until Saad has seen the first playtest rounds, or to accept in writing that H7 judges candidate C only.

## H7 readiness (what Saad must authorise, as I would check it)
The ten elements in 7.3 are complete and correctly worded (one claim, greedy only by construction, baseline-4 only, default paths, exact command, decision rule unchanged, the sentence that may be said of an ACCEPT, incident disclosure, no retry after crash or abort, no deployment effect). To add, from E1, E2 and E6:
1. State C and F as full SHAs and that F differs from C by `evaluation/heldout/H7.frozen_commit` alone (verify with `git diff --name-only C F`); the amended `tests/test_e1_i_docs.py` is already in C.
2. State the SHA-256 of `tools/eval/run_h7.py`, `evaluation/h7_decision.py` and `evaluation/stats.py` at F, and that the post-seal change list (E2) is disclosed with the incident.
3. State the symmetry reading of the reference rule.
4. Run only in a clean worktree at F; seed key outside the checkout, mode 0600, never overwritten; no other flag (`--seed` stays the default 0).
5. Before F, the Evaluation Specialist reads `check_frozen` and `allowed_after_seal` against the actual `C..F` file list and records the result; the sealed blobs of `H7.json`, `H7.manifest.json` and `PROTOCOL.md` equal aa2c0dd (the existing blob test, run once at C).
6. A statement of what happens to the claim if the run is interrupted: consumed, no retry (already in 7.3 item 4).
7. Whether to spend the claim before G4 is Saad's call (see E8); I record that the proposal does not request it.

## Leak findings
None found. Probed by reading: `server/match.py:139-140` (the AI seat is fed its own observation and legal list); `agents/modes.py` (`_rival`/`make_controller`: no sampler, no extra data); `agents/rl/policy.py` (`PolicyMacro` greedy path); the proposal's section 13 on what the client receives. The encoder and macro executor are byte-identical to the evaluated ones by QA's hash check. Open for INT-I's QA: the leak test in E4 (weights path, hash prefix and controller name absent from client messages, including the blind mode).

## Baseline fairness
Unchanged by this task. The comparison baseline is baseline-4 with the lurker (`agents/lurk_baseline.py`, training and evaluation only, disclosed in `MACROS.md` by PR #46). The lurker and the WAIT-only seat are an asymmetry in the opponent set, not in the baseline's affordances; they are disclosed. Not re-examined here.

## Reward and training method
Not touched. The candidate is the last weights of one single-seed run (`checkpoint_chosen_by_score` false); the proposal restates the Gate 2 confounds (one seed, self-play and lurker changed together, about nine times TR-1's updates, replay logging on in TR-2 only, development starts only; first-contact lower bound 36.3% below the 38.5% threshold written for the pooled estimate). The proposal does not overstate them. A reader must not take them as a human or held-out result.

## Checkpoint reproducibility
Weights hash, size, format, layer sizes and `encoder_valid` were reproduced by QA (4 passing fact tests, which skip if the run folder is absent). Reproducing the same weights from the same seed with one worker was not re-run here (Gate 2 of TR-2-R covers it); this task needs only that the byte copy added by INT-I hashes to `254690a8...6ebab`, which the proposal makes a test.

## Train / held-out separation
Unchanged. H6 was spent by T09 (ledger: one claim). H7 is sealed, unclaimed, and no TR-2 result was tuned against it; TR-2 used development starts. This task opened no held-out data. The proposal quotes no H7 value; its 62% figure is V7 and says so.

## Evaluation validity and confounds
The proposal repeats the Gate 2 scope limits and adds a human-evidence plan that keeps sessions on other builds out of pools. Confounds still open for the integrated claim: no human has played the candidate; parity on the scroll line is unproven until INT-I (E3); Session B's validity depends on QA checking its prerequisites (a two-seat ground-truth trace, a sealed condition code), as section 6.2 says.

## Local inference performance
Desktop CPython 3.13, Apple M4, loaded laptop, pure Python stdlib: **measured** by the Tech Lead (load 6.3 ms; decision median 0.16 ms, p95 0.90 ms, p99 1.42 ms, max 1.91 ms; forward median 0.26 ms; 838 decisions, 0 errors) and by QA (load 8 to 10 ms; median 0.30 ms, p95 1.6 ms, p99 2.2 ms, max 13.6 ms under a concurrent full suite; 832 decisions, 0 errors). I measured nothing new. **Estimated, not measured:** Pyodide, a phone, the host. Before release, measure and label each:
1. Pyodide in a desktop browser: weights load (the JSON parse was about 5.5 ms of 6.3 ms natively), per-decision median, p99 and maximum, and dropped frames, over at least 100 duels including full-length (3,600 frame) games. Pass line proposed for Saad: p99 under 10 ms and max under 20 ms for decisions (a 6-frame cadence at 60 fps is 100 ms; the online AI budget is 40 ms), no visible stall in the frame loop.
2. A mid-range phone browser (Saad names the device): the same figures, plus first-load time for the extra 428 KB.
3. The hosted online server: p50 and p99 of the AI seat's decision under N concurrent rooms (N as the host allows), CPU use, and the count of `slow_answer_replaced_by_wait` fallbacks; each fallback must appear labelled.
4. The play.py (pygame) path: frame time with the controller on the main thread, if it runs there.
5. A repeat of the desktop measurement on an idle machine, over at least 100 duels from at least 16 starts in both seats, for a number that is not load-sensitive.

## Replay and fallback
Replay 10 of 10 (ML Agent) and 31 of 31 (QA) on the run folder, as the proposal says. Fallbacks are labelled `"source": "fallback"` in `agents/modes.py` and `server/match.py` (QA checked the lines). Not re-run here; INT-I's QA should add the replay check on recovered files after snapshot compression (STATUS item).

## Training-run readiness
Not requested by the proposal and not recommended now (#213: no further iteration unless the final review or playtests find a significant weakness Saad judges to warrant it). A further run takes about 1.5 hours of training plus comparison, QA and Gate 2, which is very tight against G4 on 2026-12-11.

## Tests run
No test was run by me. QA's runs stand: `3441 passed, 34 skipped, 7 xfailed, 21 warnings in 889.41s` (with the `model` extra the suite is 3448 passed, 33 skipped, per QA's explanation). Both exceed the 10 minute CI limit.

## Not checked
- The hosted site, Pyodide, phone and server load (E5).
- Whether `--out` and the seed-key file affect the dirty check (E6).
- `h7_decision.decide` arithmetic under the symmetry reference (E2 a).
- The skipped parity tests' content on the scroll line (documented as skipped by design).
- The G4 status table, official repository state and course tooling (Saad-only).
- QA's N1-N5 are accepted as written; N2's "not investigated" is answered by QA (`model` extra).

## Known limitations
This is a review of a proposal. Every integration statement is a design that nobody has tried. My recommendations (thresholds in E5 and E8, rollback order in E7) are proposals for Saad, not decisions.

## Unresolved findings
E1 and E2 (major, proposal text; fix before the authorisation draft). E3 to E8 minor or recommendations. QA N1 to N5 open.

## Requested next action
Pass the proposal with E1 and E2 corrected (the Tech Lead's one-edit revision) and E3 to E8 attached to Saad's section 10 questions 2, 5, 6 and 7. Commit to review: head of `gate/INT-P-eval` (the receiver records the sha). How to check: `git diff --name-only 795147c gate/INT-P-eval` lists this report only. Unsure about: the proposed pass lines in the latency list (Saad's call); E6's dirty-check detail. Touches the knowledge boundary or AI seat: reviewed as a design only, no change made.

## Student decision required
Saad's section 10 decisions stand open; none is made here. Additional decision surfaced by this review: whether H7's single claim is spent before the first playtests (E8), and whether the narrow exemption of `H7.frozen_commit` in the sealed-blob test is approved (E1).
