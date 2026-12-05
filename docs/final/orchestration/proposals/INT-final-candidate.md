# INT-P: final candidate integration and validation proposal

Author: tech-lead (claude-sonnet-5-5), 2026-12-05. Task INT-P (#213), branch `task/INT-P` from `ml/TR-2-I` d046f33 (PR #46 head). **A proposal. Nothing in it is approved.** Saad decides every item in section 10.

What this task did: read the repository, the decisions and the TR-2 reports, ran read-only `git` and `gh` commands, and ran one local latency measurement (section 4, under five minutes). What it did **not** do: copy or write weights, merge anything, run H7 or any held-out file, run training or the comparison, change gameplay, or edit any code, test or existing document. The candidate weights were read in place from the run folder (hash verified, nothing copied).

Sources (each read at the sha named): `reports/TR-2-consolidated.md@4b7b441` (ml/TR-2-R), `reports/TR-2-R-qa.md@e2019b7`, `reports/TR-2-R-evaluation-specialist.md@1bb3089`, `RUN-scroll-run-3-record.md` and `DECISIONS-2026-11-28.md` rows 148 to 213 at main 63ad4c7, `STATUS.md` at 63ad4c7, `INCIDENT-H7-2026-12-03.md`, `docs/final/RL_POLICY.md`, `docs/final/REQUIREMENTS_CHECKLIST.md`, `docs/final/orchestration/inputs/FINAL_REQUIREMENTS.md`, `docs/final/evaluation/PROTOCOL.md` section 3.3 and 4, `PROTOCOL-E1-revised.md`, `evaluation/heldout/README.md`, `tools/eval/run_h7.py` (code only; no H7 data file was opened), `docs/final/playtest/*`.

## 0. Summary for Saad

1. **PR #46 is mergeable in content but not green in CI.** It fast-forwards onto `experiment/scroll` (merge base equals the scroll tip 8e35b97; `git merge-tree` clean). It is a draft. Its two `pytest` jobs were cancelled at the workflow's 10-minute timeout, and the same happens on PRs #43 to #45. The suite is too long for `.github/workflows/ci.yml` as written. That is a G4 problem in its own right (section 1.3).
2. **The candidate cannot go to `main` without `experiment/scroll`.** The weights are valid only for the scrolling encoder; `main`'s one-room game cannot use them. Players get the candidate only if the scroll line reaches the graded branch (190 commits and 151 files ahead of `main`; `git merge-tree` shows no conflict). That merge, and the official-repository push, are Saad's decisions (sections 3 and 9).
3. **Integration is small if done as a new pointer, not a replacement.** One new weights file, one pair of constants, one build-list entry, plus tests. Keeping `ppo-run-1.json` and its `SHIPPED_*` constants avoids editing most existing tests (section 3.4). A handful of existing tests will still need Saad-approved one-line edits (predicted, not yet tried).
4. **Runtime is not a risk on this machine.** Measured: load 6.3 ms, per-decision median 0.16 ms, p99 1.4 ms, maximum 1.9 ms over 838 decisions (section 4). The browser build was not measured.
5. **H7 cannot be run today even with Saad's go-ahead.** `run_h7` compares HEAD with `H7.frozen_commit` (58b6115) and refuses any difference outside the seal data, ledgers and two seal tests. The tree differs in 23 code files since. A new freeze naming the candidate commit is required, and rewriting `H7.frozen_commit` breaks an existing sealed-blob test, which needs Saad's approval to amend (section 7).
6. **Rollback is one revert, but "back to ppo-run-1" is not a safe state on the scroll line.** ppo-run-1 is flagged encoder-invalid there and has no measured behaviour. The validated fallbacks are the scripted baseline mode (always present) and the official `main` G2/G3 build (section 8).
7. **Human playtesting is the largest open G4 item.** One external player (P01, on ppo-run-1, one-room) is logged. The course needs at least two distinct external players across G2 to G4 and a post-Alpha release playtest.

## 1. PR #46 merge readiness

### 1.1 What the PR is (verified by `gh pr view 46` and `git diff --stat origin/experiment/scroll d046f33`)

| Item | Value |
| --- | --- |
| Head, base | `ml/TR-2-I` d046f33, base `experiment/scroll` (tip 8e35b97, the merge of PR #45) |
| State | open, **draft**, GitHub `mergeStateStatus` UNSTABLE, no review decision |
| Size | 22 files, +3,101 and -6 |
| Code | `agents/lurk_baseline.py` (new, 53 lines: baseline-4 with the final `SEARCH` answered by `WAIT`), `evaluation/tr2_eval.py` (new, the six-criteria tool), `tools/rl/env.py` and `tools/rl/train.py` (register `baseline-lurk`) |
| Tests | two new test files; **four one-line edits to existing tests** in three files (`tests/test_M2_opponent_sampling.py` twice, `tests/test_M2_qa_independent.py`, `tests/test_M5_opponents.py`): each adds `baseline-lurk` to an expected opponent list |
| Docs | `docs/final/MACROS.md` (lurker and WAIT-only seat disclosed), the proposal r2, the TR-2-I report and its control rows |
| Merge | base equals merge base, so it fast-forwards; `git merge-tree --write-tree origin/experiment/scroll d046f33` reports no conflict |

The code change that mattered for training was frozen at 88e9978 (the run commit). d046f33 differs from 88e9978 only in two documents (`git diff --name-only 88e9978 d046f33`). Since TR-1's run commit 03ead03, `pop/` and `agents/` differ only by `agents/lurk_baseline.py`.

### 1.2 Approvals in force

| Question | Answer and source |
| --- | --- |
| May the four existing-test edits be made? | Yes: #212, "Approve the four one-line edits adding baseline-lurk to the expected opponent lists, as independently verified by QA. No additional existing-test modifications are authorized." The diff above shows exactly four such assertions changed |
| Gates on TR-2-I | QA Gate 1 ACCEPT WITH NOTES (5db3d28), Gate 2 ACCEPT WITH NOTES (ebb5c3b), Gate 3 closed (STATUS) |
| May PR #46 be merged? | **No.** #212: "PR #46 remains unmerged until separately approved." #213: "Do not execute ... PR #46 merge ... without separate approval." No later decision exists in `DECISIONS-2026-11-28.md` at 63ad4c7 |
| Suite on the PR head | The ML Agent reported 3448 passed, 33 skipped, 7 xfailed; QA reproduced it (STATUS). This task re-ran it: see section 11 |

### 1.3 CI on the PR (a finding, not a defect of the PR alone)

`gh pr checks 46`: `pytest (Python 3.11)` and `pytest (Python 3.12)` both ended `fail` at 10m14s and 10m16s; the job conclusion is `cancelled` and the cancelled step is "Deterministic tests". `.github/workflows/ci.yml` sets `timeout-minutes: 10`. PRs #43, #44 and #45 show the same two failures at 10 to 10.7 minutes. `smoke` (web) passes. CI on `main` itself passes today because `main` still holds the short midterm-era suite.

Consequences: (a) no PR on the scroll line has a green dev CI, so the Alpha check "dev CI green on main" (#140) cannot hold once the scroll line is on `main`; (b) FINAL_REQUIREMENTS section 2 asks for deterministic CI on every PR. The repair is a workflow edit (raise the timeout, split the suite, or mark the slow evidence tests) and a decision about which; it is outside this proposal's write set. I list it as a task (section 9).

### 1.4 Recommendation

Merge PR #46 into `experiment/scroll` only after Saad approves it, as a fast-forward of the reviewed head d046f33 (verify tree equality afterwards, as was done for PR #45). It adds the lurker, which is training and evaluation only (absent from `agents/modes.py`, the server and the web build, per the Gate 2 report). It changes no weights, no shipped constant and no gameplay. Merging does not by itself change what a player sees. Merge first so that the integration commit has the lurker code under it and `H7.frozen_commit` can name one commit that contains everything.

## 2. Candidate weights and effective rival provenance (#209 item 4)

The candidate is the **last weights** of one single-seed run. `checkpoint_chosen_by_score` is false.

| Item | Value (source) |
| --- | --- |
| Weights SHA-256 | `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab`; 428,208 bytes. Re-hashed by me on 2026-12-05 at `sm-run-88e9978/tools/rl/logs/scroll-run-3/weights.json`: equal to the run record, the ML report, QA and the Gate 2 report |
| Format and network | `sm-ppo-mlp-1`; 251 inputs, two hidden layers of 64 tanh units, 9 outputs (`load_net` checks the format, the sizes and the macro list) |
| Training | seed 0, from scratch, 2 workers, 3,018 updates, 48,288 episodes, 2,082,275 macro decisions, stop `time_cap` at 5,107.9 s; mix 25 baseline-4, 15 disguise, 10 weapon, 20 lurker, 30 earlier-policy self-play; run commit 88e997892c84c115f67f1aa3f7e8a492e594d3c9 |
| Observation encoder | `agents/rl/encoder.py`, N_FEATURES 251, SHA-256 prefix `635138f621e826e9` (I recomputed it on d046f33: equal) |
| Action vocabulary and masking | the nine slots BLEND, DISGUISE, WAIT, FOLLOW, STRIKE, FLEE, CLIMB, SEARCH, RIG_TRAP; `RIG_TRAP` always masked, chosen 0 times in 3,018 updates (#43, #191). The rival does not set traps and says so wherever it is described |
| Inference strategy | greedy argmax over the allowed macros, a new macro at least every `MACRO_EVERY = 4` decisions, decision cadence 6 frames, labelled `WAIT` fallback on any error (`agents/rl/policy.py`) |
| Macro executor | `agents/macros.py`, SHA-256 prefix `70a664a12bcfe4d7` (recomputed: equal), unchanged since TR-1. BLEND is Option 0: the known turn-phase loop (ML-SD1-3) is disclosed and not fixed (#209) |
| Engine commit | `pop/` unchanged since 03ead03; the run used 88e9978; the playable commit will be the integration commit (to be named in section 7 and recorded in `LOG.md` section 2) |
| Opponent code in training only | baseline-4 (`agents/versus_baseline.py`, SHA-256 prefix `54fabb83016d9c29`), disguise and weapon specialists, `agents/lurk_baseline.py` (prefix `784ae2488b1eeedc`); none ships in the game as the AI mode |
| Replay | `python -m tools.rl.replay <run folder>`: 10 of 10 (ML Agent), 31 of 31 (QA, including late self-play) |

**Effective rival** means what a player faces: this policy driven through `agents/modes.py` (`ModeRival`, `SeatControllerRival`, labelled fallbacks) at the 6-frame cadence. The evaluation harness drives the same controller through `VersusRunner`. The two paths were shown equal for ppo-run-1 on the one-room line, but on the scroll line the game-path-versus-runner-path parity tests for the shipped rival are **skipped by design** (`tests/conftest.py` `PINNED_T22`, decisions #111, #156, #159). So parity on the scroll line has not been shown for any weights. The integration task must add a parity test on a new scenario for the candidate (a new test file; no existing test needs to change for that).

**What the evidence supports, and its limits** (Gate 2 wording, required wherever PASS is quoted): the TR-2 training configuration produced a substantially improved candidate in this single-seed experiment (#213), on six pre-registered development-start criteria, all passed (33 of 36 testable starts improved on WAIT-only discovery; learner-initiated first contact 48.3% against 29.6%; draw rate at the three problem starts 0 of 40 each; greedy losses 0 of 64 training and 1 of 16 V7; one failing start p02f within the allowance; combat and length non-regression). Confounds that stay open: one seed; self-play and the lurker changed together; about nine times the training updates of TR-1 (3,018 against 324); replay logging on in TR-2 only; development starts only, which the analysis had seen. The start-clustered lower bound of the first-contact share is 36.3%, below the 38.5% threshold written for the pooled estimate, and the sampled combat upper bounds sit at 0.144 to 0.148 hearts against a 0.15 limit. Nothing here is a human result, a held-out result or a deployment authorisation.

**What changes for players** (from the consolidated report, descriptive): against the scripted opponents the rival finds the other rival far more often (a rival sighting in 63 of 80 WAIT-only games against 2 of 80), wins its games in about two thirds of the time (win length ratio 0.68), and draws almost never against baseline-4 (2 of 1,600 sampled games against 98). Its late macro mix is STRIKE about 52%, SEARCH 20%, BLEND 9%, FOLLOW 9%, CLIMB 7%, WAIT 2%. **Not shown**: how it plays a human. Demonstrated weaknesses that a human could meet: a WAIT lock after finding a passive rival (6 of 19 WAIT-only greedy draws, three starts), and post-contact standing duels in self-play (only in self-play; the shipped game has none). P01's 2026-11-27 finding, that the old rival's repeated disarm and attack sequences may frustrate players, was about ppo-run-1 and is still open; a higher STRIKE share is a hypothesis about the new rival, not a finding.

## 3. How the weights reach the playable game

### 3.1 Where each piece lives today (verified on d046f33)

| Piece | Path | Behaviour |
| --- | --- | --- |
| Weights | `agents/rl/weights/ppo-run-1.json` (429,906 bytes) | tracked |
| Pin | `agents/rl/policy.py` lines 33 and 34: `SHIPPED_WEIGHTS`, `SHIPPED_SHA256` (80e4a110...ba4c) | the single source for the AI mode |
| Loader | `policy.load_net(path, sha256)`: refuses an empty or wrong SHA-256, an unknown format, wrong sizes or macro list, a bad layer shape; warns and sets `encoder_valid = False` for hashes in `INVALID_FOR_ENCODER` (today: ppo-run-1) | stdlib only |
| Mode layer | `agents/modes.py`: `verify_shipped()` (hash, no inference), `make_controller("ai")`, `_shared_net` (hashes the file on every call, caches on path and digest) | every front end reads it |
| Front ends | `play.py` (menu and `--rival`), `server/__main__.py` (calls `verify_shipped()` at start and refuses to serve the AI mode on a mismatch), `tools/web/build.py` (`RL_FILES`, line 61, lists `weights/ppo-run-1.json`; the build refuses to run around a wrong file and writes `weights_sha256` into `manifest.json`) | |

### 3.2 Proposed change (a new integration task, say INT-I; none of it done here)

1. Add `agents/rl/weights/ppo-scroll-run-3.json`: a **byte copy** of the run's `weights.json`, checked by `shasum -a 256` equal to `254690a8...6ebab` before the commit and by a test after. (Not done here: the brief forbids copying.)
2. In `agents/rl/policy.py` add a second pair, `RIVAL_WEIGHTS` and `RIVAL_SHA256`, and make `agents/modes.py`, `server/__main__.py` and `tools/web/build.py` read it. Leave `SHIPPED_WEIGHTS` and `SHIPPED_SHA256` as they are (ppo-run-1), now documented as the legacy pair that the history tests and the rollback use. The reason is blast radius: 19 test files use `SHIPPED_*` as "the shipped rival", and several pin ppo-run-1 results (the T07 run-1 rerun, the T19 and T22 parity tests, `tests/test_rl_run1_shipped.py`). Flipping `SHIPPED_*` would force edits to all of them.
3. Keep `INVALID_FOR_ENCODER` as it is. The candidate is valid for the current encoder and must load without a warning (a test asserts `encoder_valid` true and no warning).
4. `tools/web/build.py` `RL_FILES`: add the new file. The bundle grows by about 428 KB (WEB_BUILD.md already notes the bundle grows by the weights file). Keep ppo-run-1 out of the bundle unless the rollback needs it in the page; fewer shipped bytes is simpler.
5. New tests (new files only): the file hash equals the pin; `make_controller("ai")` loads the candidate by default; the server and the web build refuse a wrong file; game-path versus runner-path parity for the candidate on a **new** scenario; a determinism check that the integrated controller reproduces the TR2-cmp greedy rows for baseline-4 (80 rows, state hashes equal), read from the run folder when present and skipped in CI when absent.
6. Docs: `docs/final/RL_POLICY.md` (status block), `GAME_MODES.md`, `WEB_BUILD.md`, `CONFIGURATION.md`, `GDD.md` "Changes since the last gate" (dated), `agent-config.json` (it still says "Run-1 weights shipped"), `evaluation/controllers.py` `POLICY_VERSION` (currently "ppo-run-1"; the comparison and H7 runners label results with it), and `docs/final/playtest/LOG.md` section 2 (weights hash per session).

### 3.3 Branch route to `main`

Everything below is a Saad decision; I do not assume any of it.

| Step | Action | Needs |
| --- | --- | --- |
| 1 | PR #46 into `experiment/scroll` | Saad's approval (section 1.4) |
| 2 | INT-I branch from the new scroll tip: the section 3.2 changes, with a QA gate (hash, loader, parity, build), a Gate 2 (the knowledge boundary is unchanged but the AI seat changes, so Gate 2 applies), then Gate 3 | Saad: the weights-pin approach and any existing-test edits |
| 3 | PR from INT-I into `experiment/scroll` | Saad merges |
| 4 | `experiment/scroll` into dev `main` (190 commits ahead, 209 behind (mostly orchestration), 151 files, +15,289 and -391; `git merge-tree` reports no conflict) | Saad merges; the CI timeout (section 1.3) must be repaired first or the merge lands on a red CI |
| 5 | Official repository `columbia-university-ai-games/final-saadsatter`: it stands at 1e24720 (G2/G3 submission, frozen by #148 and #149). "Do not bypass or modify course validation requirements" (#195) | Saad pushes; the course's tool conventions apply and were not checked here |

Step 4 is the point where players receive the candidate through the graded branch. If Saad decides the graded G4 build is not the scroll line, the candidate has no playable route at all (its encoder does not match the one-room engine), and the report on this decision belongs to him.

### 3.4 Existing tests I expect to need approved edits (predicted from `git grep`, not run)

With the second-pair design: tests that assert the mode default, the server's check or the web bundle equals `SHIPPED_*` (`tests/test_t22_modes.py` lines 206 and 207, `tests/test_qa_T22_probes.py` line 247, possibly one or two server and build tests). If instead `SHIPPED_*` were flipped, the list grows to the run-1 pinned tests above. The integration task should run the full suite on a trial branch, list every failing existing test, and ask Saad to approve that exact list, as #212 did.

## 4. Runtime inference performance (measured)

Measured with a throwaway script (not committed; it wrote nothing to the repository). Weights read in place from the run folder with the SHA-256 checked first. Code: this tree at d046f33 (agents and `pop/` equal to the run commit). The controller is the shipped path (`PolicyMacro` inside `MacroController`, greedy, decision cadence 6), played against baseline-4 on the first four tuning starts in both seats (8 duels, seed 0, `VersusRunner`, `copy_mode="json"`, `threaded=False`).

| Item | Result |
| --- | --- |
| Machine | Apple M4, 10 CPUs, macOS 26.5.2 arm64, CPython 3.13.5 (the Anaconda interpreter via `uv run`), pure Python and the standard library only (no numpy in the path) |
| Load on the machine | load average 4.1 to 4.3 during the measurement (10 CPUs). Other processes were running, including a long-lived Python process of Saad's at about 90% of one core and desktop applications. **This is a loaded laptop, not an idle benchmark, and not the hosting machine** |
| Weights file | 428,208 bytes |
| Load time (`load_net`: SHA-256, JSON parse, format and shape checks) | five loads 6.18 to 6.37 ms, median **6.30 ms** (of which the hash is 0.36 ms and the JSON parse about 5.5 ms) |
| Decisions timed | 838 calls to the controller's `decide` over 8 duels (3 to 12 seconds of game each; 255 to 2,457 frames) |
| Per-decision latency (`decide`, includes encoder update and all bookkeeping) | mean 0.27 ms, median 0.16 ms, p95 0.90 ms, p99 1.42 ms, **max 1.91 ms** |
| Network forward (`Net.act`, 235 calls, only when a new macro is chosen) | mean 0.26 ms, median 0.26 ms, p95 0.28 ms, max 0.43 ms. The first of two runs gave median 0.284, p95 0.327, max 0.394 ms |
| Whole duel wall time including the engine and the baseline | 0.03 to 0.31 s for 255 to 2,457 frames |
| Faults | 0 policy errors, 0 fallbacks, all 8 duels won by the policy |

Against the budgets in force: the runner's timeout is 5 s (#24), the online live AI seat's budget is 0.04 s (#45), and the decision cadence is 6 frames. The worst measured decision is about 1/20 of the online budget. **Not measured:** the hosted build under Pyodide (the browser interpreter is several times slower than CPython; the margin is large, but this is an estimate and has not been checked), a low-power phone, and the Cloudflare or other host. The Gate 2 report records "no TR-2 latency figure asserted"; this section supplies one for the desktop path only. Eight duels from four starts are a latency sample, not a strength sample.

## 5. Greedy default

Greedy argmax is the shipped default and the only H7 mode (#207, #210, #211; E1-D5). Sampled inference was closed as an unsuccessful standalone intervention (#211) and is not deployable; no temperature experiment is proposed. The consequences for human play, stated plainly: the policy has low entropy (0.15 at the end of training) and 26% of training games repeat another game's trace, so against identical human inputs the rival repeats itself. That helps replay and reproducibility and means a human who finds a counter can reuse it. It is a design property to watch in playtesting (section 6), not a defect to fix now.

## 6. External human playtesting plan

Uses the frozen kit (`docs/final/playtest/PROTOCOL.md`, `CONSENT.md`, `QUESTIONNAIRE.md`, `OBSERVATION_TEMPLATE.md`, `TELEMETRY.md`; approved by Saad 2026-11-27, #126, frozen v0). A change to the kit is a new version approved by Saad. Agents never act as player or observer and never fill a sheet.

### 6.1 Where things stand (`LOG.md` at d046f33)

One external session (2026-11-27, session XGJT, player P01, ppo-run-1, one-room line, hash 80e4a110...ba4c, one duel, 0 fallbacks). The course needs at least two distinct external players across G2 to G4, a revised-encounter retest, and a post-Alpha release playtest (FINAL_REQUIREMENTS section 5 and 6). No second player, no Session R and no Session B is logged.

### 6.2 Protocol proposed

- **Build:** the integration commit, with its full sha and the weights SHA-256 in `LOG.md` section 2 for every session. A session on any other commit or other weights is recorded as such and not pooled.
- **Participants:** at least two new external players (P02, P03), a target of four to six if time allows before the G4 recording. Saad recruits and runs sessions or names the facilitator. Not Saad, not on the project, not an agent. A returning P01 counts as a returning player, not a new one.
- **Sessions:** Session A (core loop, about 20 minutes, up to three rounds) for each new player, in AI Model mode. Then, if Saad wants the G1 hypothesis tested, Session B (X/Y blind, counterbalanced, baseline-4 against the candidate); Section 4 of the protocol lists what B needs (a two-seat ground-truth trace, a sealed condition code, identical presentation). Their status was "not verified" at the kit's base; the integration QA should check them before any B session. Session R needs a finding, a change and a written success criterion before the session. The only change is "the rival is now the TR-2 candidate", which is not targeted at P01's combat finding, so I would **not** label a session R unless Saad writes a criterion; calling it A is the honest label. This is Saad's decision.
- **Consent:** read `CONSENT.md` aloud word for word; option (b) (telemetry) only on a build where the facilitator has seen the file saved, otherwise option (a). Anonymous player codes; the player may stop at any time; stopped rounds are recorded as stopped. Notes publishable only if the player agrees.
- **Telemetry** (`python -m server --playtest`, `TELEMETRY.md`, schema 2): per round the human seat's `hit`, `heart_lost`, `idle`, `duel_end` (result, reason, frames), `forfeit`, `rematch`, plus the host summary (engine reason, seed, fallbacks, policy errors). The AI seat has no log of its own. The header names build, commit and versions. Files stay on the host; never hand a seat file to a player.
- **Observation sheet, before interpretation:** timestamps of first sight, first exchange, a stand-off (neither side moving for more than 30 s of game), "the rival never came", spoken frustration, rematch within 30 s, changed approach after a loss. Questionnaire part R: tension R1, identification R2/R3, fairness R4, rematch R5.
- **Authorship:** only Saad writes `LOG.md` section 6 (interpretation) and any decision. Agents may copy counts into section 5 with their name.

### 6.3 What would count as a significant weakness (proposed thresholds for Saad to accept, change or reject before the first session; they are engineering judgement, not statistics)

With four to six players nothing here is a test of significance; every round is reported, including no-encounter rounds and stopped sessions (protocol section 3). The proposal separates three kinds of evidence:

| Class | Trigger (proposed) | What follows |
| --- | --- | --- |
| Technical failure | any policy error, rival fallback, crash, aborted duel or failed weights check in any session | Bug Fix and QA, not training |
| Stalemate or non-engagement | in at least **two different players**, at least one round that ends `draw:time_up` or has no exchange of blows for the last 60 s of game while the rival is in view or has been seen, and the observation sheet records "rival did nothing" or "stood still" | a demonstrated weakness of the kind already seen in TR-2 (WAIT lock). Report to Saad with the traces; any training change is a new proposal |
| Experience | at least **half of the players, and at least three**, give fairness R4 at 3 or below on the 7-point scale and a spoken or written complaint about the rival's repeated disarm or attack sequences (P01's open finding), or at least half stop a session early because of the rival | an experience finding for Saad's interpretation; a balance question, not automatically a training question |

Not triggers: the rival beating the human, the rival being strong, a single player's frustration, a hypothesis not confirmed (the rival need not win, FINAL_REQUIREMENTS section 1). Per #213, no further training iteration is warranted unless the final review or human playtesting identifies a significant weakness that Saad judges to warrant it; the decision is his. Time note: G4 is 2026-12-11 (#192, #195), and a further run takes about 1.5 hours of training plus its comparison, QA and Gate 2, so a second iteration after playtests is very tight; this is a scheduling fact, not a recommendation.

## 7. H7 readiness and the authorisation Saad must give

### 7.1 Facts (code and records only; no H7 data file was opened)

- H7 is sealed (commit aa2c0dd, frozen commit file `evaluation/heldout/H7.frozen_commit` naming 58b6115). 8 starts, 16 games; the decision rule is the frozen one in `PROTOCOL.md` section 3.3 (`evaluation/h7_decision.py`; ACCEPT needs not-FAIL, wins minus losses at least baseline-4's own, Wilson lower bound of score/16 at least 0.25, and at least 4 wins; FAIL on any policy error, any aborted game, or a Wilson upper bound below 0.5; otherwise INCONCLUSIVE).
- **No H7 claim exists.** The ledger file `evaluation/heldout/h7_ledger.jsonl` is not in the tree; the ledger there (`ledger.jsonl`) holds only T09's H6 claim. The incident record (`INCIDENT-H7-2026-12-03.md`, audits H7-INC and H7-INC2) concludes CONFINED: no seed, cell or pair match, no games and no results; H7 is retained unmodified. The incident must be disclosed in the H7 report when H7 is read (#203).
- `tools/eval/run_h7.py` refuses before using the claim: a sealed-file hash that differs from the manifest; a net with `encoder_valid = False` (so ppo-run-1 would be refused; the candidate is accepted); a second claim on the same sealed file for any weights hash unless a strict owner token exists (none exists, #203); an unknown commit or dirty tree; a HEAD that differs from the frozen commit by more than the sealed data files, the ledgers, `H7.frozen_commit` and two seal tests; any opponent except baseline-4.
- **Today the frozen-commit check would refuse a real run**: `git diff --name-only 58b6115 d046f33` lists dozens of changed files outside the allowed set (`agents/`, `server/`, `tools/`, `evaluation/*.py`, `web/`, tests). `PROTOCOL-E1-revised.md` section 0 says the same: a new freeze "(`seal/T46` style) names a commit that contains this code; that step needs the Evaluation Specialist and Saad".
- `tests/test_e1_i_docs.py::test_every_h7_artifact_and_the_old_protocol_are_byte_identical_to_the_seal` compares the git blob of every `evaluation/heldout/H7*` file at HEAD with aa2c0dd, and `H7.frozen_commit` is one of them. Rewriting it fails that existing test. So the re-freeze needs a Saad-approved amendment to that one test (for example, exempt `H7.frozen_commit`). I have not tried it; I read the code.

### 7.2 Sequence before any H7 run (all Saad-gated)

1. PR #46 merged (section 1).
2. INT-I merged into `experiment/scroll`; QA, Gate 2 and Gate 3 closed on it; integration equivalence shown (section 3.2 item 5). This is commit **C**, the candidate commit.
3. Re-freeze commit **F**: C plus one commit that changes only `evaluation/heldout/H7.frozen_commit` to C's full sha (the diff check then sees only an allowed file). The amended blob test (section 7.1) goes in C's side or in F by Saad's approval. The Evaluation Specialist verifies that F differs from C by that file alone and that `H7.json`, `H7.manifest.json` and `PROTOCOL.md` blobs still equal aa2c0dd.
4. A seed key file (`python3 tools/eval/run_versus_suite.py --make-seed-key PATH`, mode 0600, never overwritten, id recorded).
5. A clean worktree at F (no untracked file under `evaluation/` or `tools/eval/`), no training or other full suite running (#190), machine load recorded.
6. Saad's written go-ahead (7.3).

### 7.3 The authorisation Saad must give (elements; a draft in his own words is his to write)

It must name, each exactly:

1. **The frozen candidate commit C** (full 40-hex sha) and **the freeze commit F** (full sha) on which `run_h7` will run.
2. **The weights file path and its SHA-256**, `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab`, and that the file at C hashes to it.
3. **The sealed H7 file by its SHA-256** (already recorded by the orchestrator in `REVIEW_LOG.md`; STATUS cites 63c61cd6...).
4. **One claim, one run:** "one H7 claim for one final frozen candidate across all weights files" (E1-D6, #202 and #203); run once; a crash, interruption or abort consumes the claim; no retry, no rerun, no second-claim token, no choosing another candidate on H7's results.
5. **Greedy only** (E1-D5), **baseline-4 only** (E1-D3), default `--h7`, `--manifest` and `--ledger` paths, the `run_h7` command exactly as `python3 tools/eval/run_h7.py --weights <path at F> --sha256 254690a8...6ebab --seed-key-file <key>` (no other flags).
6. **The decision rule is the sealed one, unchanged** (PROTOCOL section 3.3), and the only sentence that may be said of an ACCEPT is: the policy is "not collapsing relative to baseline-4 on 8 unseen start configurations of the known map". Never "beats", "navigates", "reads the screen", or any claim about other maps.
7. **The incident constraint**: the H7 report discloses INCIDENT-H7-2026-12-03 and its containment verdict, and prints the H7 stalemate reference from H7's own reference games only (the 62% figure was measured on V7, not H7).
8. **Freeze after F**: no change to code, weights, tests or documents that touch the run between F and the run; the TR-2 confounds and provisional claim scope (section 2) are repeated in the H7 report; PASS on development starts is not an H7 result.
9. **Who runs it and where** (the Evaluation Specialist or the orchestrator in a clean worktree), the runtime cap (the harness plays 32 duels; the matched comparison of 4,896 rows took 288 s, so a few minutes is expected, to be confirmed), the output folder and that the result goes to Saad for his own reading.
10. **What the result does and does not authorise:** H7's outcome decides no deployment by itself; replacing the shipped policy remains a separate approval (#212, #213).

An H7 run is not a prerequisite for putting the candidate in the playable build, and it is not requested by this proposal. It is the one remaining unseen-starts test; whether to spend the single claim before G4 or keep it is Saad's call.

## 8. Rollback

| Stage | Action | Result |
| --- | --- | --- |
| Before INT-I merges | nothing changes; the candidate exists only in the run folder | no rollback needed |
| After INT-I, before `main` | `git revert -m 1 <merge>` on `experiment/scroll`; or set `RIVAL_*` back to the `SHIPPED_*` pair, the one-line rollback | game and web build use ppo-run-1 again; the new file may stay in the tree harmlessly or be dropped by the revert |
| After `main` | the same revert as a PR | same |
| Any time, no code change | players choose **Baseline (scripted)** in the menu, `?play=baseline` or `--rival baseline`; this deterministic fallback exists and is tested (T22) | the AI seat is baseline-4 |
| Last graded state | the official repository `main` 1e24720 (G2/G3; ppo-run-1 on the one-room game) is untouched until Saad pushes | a complete previous build exists |

**Caveat that Saad should weigh:** on the scroll line ppo-run-1 is not a safe state. It was trained on the one-room encoder; `load_net` warns and sets `encoder_valid = False` for it; "no claim about them holds on the scrolling line" (`RL_POLICY.md`, decisions #155, #156, #179). `run_h7` would refuse it. And on its own line it failed its pre-registered bar (T09: 13 W, 2 D, 1 L of 16, bar 14; NOT SUPPORTED). So a rollback to ppo-run-1 on the scroll line restores a policy with no measured behaviour there. If the candidate had to be withdrawn at G4, the better degrade is the scripted baseline as the default AI mode on the scroll line (or the official 1e24720 build), not ppo-run-1. Saad decides which he would accept before the integration merges.

## 9. G4 submission requirements and remaining tasks

**Dates.** G4 is Fri 2026-12-11 (#192, #195); the course tool dates (strict check 12-05, tooling 12-07) were flagged as inconsistent and the course tooling must not be bypassed. `REQUIREMENTS_CHECKLIST.md` (last updated 2026-11-26) still shows G4 as Sat 5 Dec and Mon 7 Dec; it is stale. The Alpha, Beta and Gold checks (#140) were set for 2 Dec, 4 Dec and 5 Dec and later marked "pending clarification" (STATUS); I found no record that any of them passed and do not claim one did.

Status is what the repository evidence shows on 2026-12-05. "Saad" means only Saad can do it or decide.

| G4 requirement (FINAL_REQUIREMENTS section 6; #140) | Evidence found | Status |
| --- | --- | --- |
| End-to-end playable game with a deployed in-game AI | scroll line playable by `play.py`, the online server and the web build; AI mode exists but runs the encoder-invalid ppo-run-1 there; hosted URL not verified (Pages returned 404 on 2026-11-26) | partial; needs INT-I and the route to `main` |
| Deterministic fallback | Baseline mode; labelled `WAIT` fallback and 5 s timeout (#24) | done (T22, T25) |
| CI evidence | deterministic suite exists; **PR CI times out at 10 min on the scroll line** (#43 to #46) | blocked on a workflow decision (new task) |
| Replay instructions | `python -m tools.rl.replay`, `tools/telemetry`; user-facing replay instructions in the README not checked | to verify |
| Archived runnable release | none found | not started (Saad and Release) |
| Final dated GDD and Configuration update | latest "Changes since the last gate" entries are 2026-11-26 | not started for TR-1, TR-2 or the candidate |
| Executable extension and complete manifest | `agent-config.json` exists but still says "Run-1 weights shipped" | update with INT-I |
| Three production agents, evidence-backed origin note, chain of three roles, handoff-driven revision, student decisions | agents defined (tech-lead, qa, evaluation-specialist, requirements-auditor, ml-agent, bug-fix, telemetry-analyst, rules-reviewer); origin notes and registration drafts are PRs #25 and #28 (open); Saad owns the origin-note text and the registration path (#195) | Saad |
| Fuller live suite | "fuller live suite" = the local deterministic and PPO suite (#146); any paid `--live` smoke stays under $1 total and needs Saad's go | no live call made or proposed |
| Two distinct external players, revised-encounter retest, post-Alpha release playtest | only P01 logged | not done (section 6) |
| Push graded version to `main` before the recording; 3 to 5 minute recording; three Braintrust replies; confirm exact deadline time | official `main` frozen at 1e24720 | Saad |

Remaining tasks (proposed order; none dispatched by me):

1. Saad decides the items in section 10.
2. TR-2-R-r1 wording fixes (dispatched in STATUS 63ad4c7; a later main commit is titled "TR-2-R-r1 accepted", which I did not read); snapshot compression (#213, running; byte-for-byte, hashes, replay on recovered files).
3. **PR #46 merge** (Saad), then **INT-I** (tech-lead): section 3.2, with QA, Gate 2, Gate 3.
4. **CI-timeout repair** (tech-lead or Bug Fix; `.github/workflows/ci.yml`): needs Saad's choice (longer timeout, split matrix, or mark evidence tests slow) before the scroll merge to `main`.
5. **T36**: flaky `test_expired_baseline_rooms_stop_their_worker_threads` (queued, needs Saad's go).
6. Human playtests P02 and P03 (and more), the protocol items in section 6, `LOG.md` sections 2 to 9 by their authors.
7. Optional: H7 sequence in section 7, if Saad chooses to spend the claim.
8. Documents: GDD and Configuration dated update; `agent-config.json`; evidence index; the open proposal PRs (#38 M4-T, #41 D1-cP) awaiting Saad.
9. Release: archived runnable release, official-repository push, recording, Braintrust replies (Saad).

## 10. Decisions needed from Saad

1. Approve merging PR #46 into `experiment/scroll` (fast-forward of d046f33)?
2. Approve dispatching INT-I with the second-pair design (section 3.2), and approve in advance, or after a trial, the list of existing-test edits it turns up?
3. Is the graded G4 build the scroll line, and may `experiment/scroll` be merged into dev `main` and then pushed to the official repository (route, timing)?
4. How should the CI timeout be handled (section 1.3)?
5. Rollback preference on the scroll line: revert to ppo-run-1 (no validity claim), or fall back to the scripted baseline as the default AI mode (section 8)?
6. Playtest: approve the proposed thresholds for a significant weakness (section 6.3) before the first session; classify the candidate's first session as A (my suggestion) or R (needs a written criterion); who recruits and runs P02 and P03?
7. H7: spend the single claim on this candidate before G4, or reserve it? If spend: the authorisation elements in section 7.3 and approval of the amended blob test.
8. Any further training iteration only after the final review or playtests identify a weakness he judges significant (#213); this proposal requests none.

## 11. Verification run for this task

Full suite on d046f33 plus these documents, with `uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider`: `3441 passed, 34 skipped, 7 xfailed, 21 warnings in 855.65s (0:14:15)` (ML Agent and QA reported 3448 passed, 33 skipped; difference not investigated). Without the `play` extra (the CI extras): 3 failed (`tests/test_t38_rig_key.py`, no pygame), 3361 passed, 71 skipped, 7 xfailed in 847.77s. Both runs exceed the 10 minute CI timeout. Details in `reports/INT-P-tech-lead.md`.

## 12. Limits of this proposal

- Everything about the candidate's strength is the ML Agent's and the Gate 1 and Gate 2 reports' measurement on development starts, repeated here, not re-measured. I re-hashed the weights and two code files, re-read the code paths, and measured latency.
- The latency numbers come from a loaded laptop and CPython, not the browser or a server.
- The integration design and the predicted test edits are from reading the code and `git grep`, not from trying them.
- The H7 sequence is from `run_h7.py`, `PROTOCOL.md` and the E1 protocol; `run_h7` was not executed, not even as a dry run, and no held-out data file was opened or listed beyond the file names and the incident record.
- The G4 status table is what the repository shows. Saad-only items (official repository state, recordings, origin notes, recruitment) may have moved without being recorded here.

## 13. Decision #214 priorities, one row each (added after the coordinator's message)

#214 (Saad, 2026-12-05, main) lists the integration priorities. Where each is covered; "new" marks what this section adds. #214 also keeps PR #46 merge, shipped-policy replacement, H7 execution and official-repository updates under separate approval; nothing here does any of them.

| #214 priority | Where | Finding |
| --- | --- | --- |
| Exact TR-2 weights and provenance | 2 | SHA-256 `254690a8...6ebab`, 428,208 bytes, run commit 88e9978, encoder prefix `635138f621e826e9`, executor prefix `70a664a12bcfe4d7`, greedy, `RIG_TRAP` masked |
| Side-scrolling encoder compatibility (new, checked) | 13 | Read-only check on d046f33 with warnings as errors: `policy.load_net(<run folder weights>, 254690a8...)` loads; `sizes = (251, 64, 64, 9)`; `encoder.N_FEATURES = 251`; 9 macro slots; `encoder_valid = True`, no `UserWarning`. The encoder on this branch is the scrolling one (`SIGHT = 4`, `FIG_RANGE = 4`, `view_left`/`view_top`). The weights were trained on this encoder (hash unchanged since TR-1's run commit). Confirmed for the loader and the shape; behaviour in the integrated game is shown only by the INT-I parity and replay tests (section 3.2) |
| Greedy inference | 5 | default and only H7 mode; sampling closed (#211) |
| Human vs TR-2 | 6 | no human has played the candidate; plan and thresholds in 6; difficulty below |
| pygame, browser, online compatibility (new) | 3.1, 13 | All three front ends read `agents/modes.py`, so one pin change reaches `play.py`, the hosted page and the server; each refuses a wrong hash (`server` at start, `tools/web/build.py` at build, `play.py` catches `WeightsError`). Online: inference runs on the server (`server/match.py` drives the AI seat from that seat's own observation and legal list); `docs/final/ONLINE_PLAY.md` states the page draws only its own seat's view and the client never receives the controller, only its label. The integration changes no message, so no new leak surface; INT-I must add a test that the AI-seat controller and weights path never appear in any client message. Pyodide inference speed in the browser page is unmeasured (4) |
| Latency and reliability (new, partly) | 4, 13 | Measured on desktop: 0 policy errors, 0 fallbacks over 838 decisions. Fallbacks are labelled: `agents/modes.py` records `{"source": "fallback", "reason": ...}` for a failed controller or policy error, and `server/match.py` does the same on the server and in the trace; a fallback is never hidden or replaced by the baseline. The online AI seat has a 0.04 s budget; the worst measured decision was 1.9 ms |
| Gameplay invariants and controls unchanged (new) | 3.2, 13 | The integration touches only the weights pin, the build list and tests. It changes no file under `pop/`, no key map, no rule and no observation field; `agents/rl/encoder.py` and `agents/macros.py` stay byte-identical (hash check in INT-I). Only what the AI seat chooses changes. INT-I's QA should diff the tree to show no change outside `agents/rl/policy.py`, `agents/rl/weights/`, `agents/modes.py` if needed, `server/__main__.py`, `tools/web/build.py`, `evaluation/controllers.py`, docs and new tests |
| Reversible integration (new) | 8 | One-line rollback: if the pin is a second pair (3.2), switching `RIVAL_WEIGHTS`/`RIVAL_SHA256` back to the `SHIPPED_*` pair (ppo-run-1) is a two-constant edit, or one `git revert`. ppo-run-1 stays in the tree untouched. Caveat in 8: ppo-run-1 is encoder-invalid on the scroll line |
| H7 readiness | 7 | not ready today; re-freeze required; authorisation elements listed |
| External playtesting and difficulty (new) | 6, 13 | Difficulty has not been measured on humans. Machine-side facts only: vs baseline-4 greedy 79 W, 0 D, 1 L of 80; vs disguise and weapon specialists 128 W of 128; wins take about 0.68 of TR-1's length. The prior rival (ppo-run-1) was called strong, possibly frustrating, by P01. Proposed difficulty assessment in the playtest: per round, record hearts lost by the human, round length, who struck first, win/loss, R4 fairness and R1 tension; compare candidate rounds with Baseline (scripted) rounds for the same player (Session B counterbalance). A rival that wins nearly every round is not a defect in itself (the rival need not lose); it becomes a finding under 6.3 only through fairness ratings, complaints or early quits. Any easier setting would be a gameplay change and needs Saad |
