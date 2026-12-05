# H7 freeze and execution plan for the TR-2 candidate (proposal; ML Agent, TR-2-V, 2026-12-05)

Status: **proposal only.** Nothing in this file freezes, authorises or runs H7. No H7, H6 or `evaluation/heldout/**` file was read to write it; `H7.frozen_commit` is cited from the Gate 2 INT-P report (`reports/INT-P-eval.md@f1826a7`), not opened. It adopts INT-P Gate 2 findings E1, E2, E6 and the proposal `INT-final-candidate.md@cea49cb` sections 7.1 to 7.3. The authorisation itself, and every decision in it, is Saad's to write.

## 1. What exists and what does not

| Item | State on 2026-12-05 |
| --- | --- |
| Candidate weights | `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab` (428,208 bytes, last weights of scroll-run-3, run commit `88e997892c84c115f67f1aa3f7e8a492e594d3c9`). Re-hashed this session on the run folder: equal. |
| **Exact candidate commit C** | **Does not exist yet.** It is the commit that will hold the integrated candidate. Today: PR #46 (`ml/TR-2-I` d046f33) is unmerged; `task/INT-I` is at `77fc8e9` (failing tests only, red); `origin/experiment/scroll` is `8e35b97` and does not contain `88e9978`. No SHA can be stated honestly. C is fixed when INT-I has passed Gates 1 to 3 and Saad has merged it into `experiment/scroll`. |
| Freeze commit F | does not exist; defined in section 3 |
| Sealed H7 | seal commit `aa2c0dd`, frozen pointer names `58b6115` (per INT-P Gate 2). No H7 claim exists in the ledger (INT-P proposal 7.1). |
| Post-seal changes to the run script | `tools/eval/run_h7.py` differs from the `58b6115` blob (SHA-256 `a517b506...db934`): six commits, +203 -15 lines (E2). At `ad47780` its SHA-256 is `ca5e9e836a79c84bc6c28e5d37ef34fc91cf2bc06eede77f9bb1ee0e607e2c8f`. |

## 2. Files to hash and record in the authorisation (E2)

Computed at `ad47780`; **recompute at F** and quote the F values. The two sealed code files are byte-identical to the seal `aa2c0dd`.

| File | SHA-256 at ad47780 | Equal to the seal aa2c0dd? |
| --- | --- | --- |
| `tools/eval/run_h7.py` | `ca5e9e836a79c84bc6c28e5d37ef34fc91cf2bc06eede77f9bb1ee0e607e2c8f` | no: changed after the seal (disclose, E2) |
| `evaluation/h7_decision.py` | `a02144ae433abdf494429ac8b606304bd387282e7460cc35e4e46fdd497d52b1` | yes |
| `evaluation/stats.py` | `9ac0fb371449e8b4c2f42ed46dcced86157855769920b58fad3d8dd744be66d0` | yes |
| the weights file at C | must equal `254690a8...6ebab` | n/a (new file) |
| `H7.json`, `H7.manifest.json`, `PROTOCOL.md` | the Evaluation Specialist records their git blob ids equal `aa2c0dd` (existing blob test); this plan does not open them | verified by test only |

## 3. Sequence (adopts INT-P 7.2; E1 and E6 applied)

1. PR #46 merged; INT-I merged into `experiment/scroll`; INT-I Gates 1 to 3 closed. **That commit is C.**
2. **The E1 test amendment goes into C, not F.** `run_h7.check_frozen` refuses any path changed between the frozen commit and HEAD outside `allowed_after_seal()` (`H7.json`, `H7.manifest.json`, `evaluation/scenarios/validation_b.json`, `tests/test_t28prep_h7_rule.py`, `tests/test_t41_fix3.py`, the four ledger files, `evaluation/heldout/H7.frozen_commit`). `tests/test_e1_i_docs.py` is not in the set. Pinned today by `tests/test_tr2v_freeze_facts.py` (passes on this branch).
   - The amendment (needs Saad's approval; it changes an existing test): in `test_every_h7_artifact_and_the_old_protocol_are_byte_identical_to_the_seal`, skip exactly the path `evaluation/heldout/H7.frozen_commit` and still compare every other `H7*` blob, `PROTOCOL.md` and the ledger names to `aa2c0dd`. Nothing else in that file changes; `test_the_sealed_decision_code_is_byte_identical_to_the_seal` stays as is.
   - The weakening is real and narrow: after it the test no longer detects a rewritten pointer. The pointer is detected instead by the `git diff --name-only C F` step below and by `check_frozen`.
3. **F = C plus one commit that changes only `evaluation/heldout/H7.frozen_commit`** to C's full 40-hex SHA. Verify `git diff --name-only C F` prints exactly that one path. F is made only on Saad's written instruction; the ML Agent makes no re-freeze commit.
4. Evaluation Specialist, before F: reads `check_frozen` and `allowed_after_seal` against the real `C..F` file list and records the result; confirms the sealed blobs equal `aa2c0dd`; confirms the symmetry reading (E2 a): under the reference baseline-4-against-itself, wins minus losses is 0 by construction (`SYMMETRY_TEXT` in `run_h7.py`), so the rule "wins minus losses at least baseline-4's own" means "at least 0". I did not verify `h7_decision.decide` arithmetic.
5. Seed key: `python3 tools/eval/run_versus_suite.py --make-seed-key PATH` with PATH **outside the checkout**, mode 0600, never overwritten; its id recorded. (An untracked file under `evaluation/` or `tools/eval/` makes the tree dirty, decision #64; `evaluation/runs/` is git-ignored but the key should not live in the repository at all.)
6. **Clean worktree at exactly F**, used for nothing else: `git status --porcelain --untracked-files=all` empty. Any commit after F that changes a path outside the allowed set (documents included) makes the run refuse (E6), so G4 packaging and other work continue on other branches and worktrees. `H7.second_claim_authorisation.json` must not exist (no second-claim token is authorised, #203). Machine load recorded; no training or full suite running (#190).
7. One command, no other flag (`--seed` stays 0; default `--h7`, `--manifest`, `--ledger`; default `--out`):
   `python3 tools/eval/run_h7.py --weights <weights path at F> --sha256 254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab --seed-key-file <key path>`
   (weights path to be named by INT-I; not known today).

What the script does, read from `tools/eval/run_h7.py` at `ad47780`: refuses an `encoder_valid = False` net (TR-2 passes; ppo-run-1 would be refused), refuses a second claim for the same sealed file unless a strict token exists, refuses an unclean tree or a commit that differs from the frozen pointer beyond the allowed set, **writes the claim line to the ledger before the first game** (so a crash or abort consumes the claim), and plays 16 games for the policy (8 starts, both seats) and 16 reference games (baseline-4 against itself). It plays baseline-4 only, greedy only (no sampling option exists in the script), and hands the rows unchanged to `h7_decision.decide`.

## 4. The single claim, and the only sentence allowed

One H7 claim for one final frozen candidate across all weights files (E1-D6, #202, #203). Greedy only, baseline-4 only. If ACCEPT, the only sentence that may be said is the sealed one: the policy is "not collapsing relative to baseline-4 on 8 unseen start configurations of the known map". Never "beats", "navigates", "reads the screen", or any claim about other maps. H7 does not authorise deployment or replacing the shipped policy by itself (#212, #213). The H7 report must carry: the TR-2 confounds (one seed; self-play 50 to 30 percent and the lurker changed together; 9.3 times TR-1's updates; replay logging on only in TR-2; development starts only; discovery probes partly trained against), the post-seal changes to `run_h7.py` (E2), and the incident record below.

## 5. Incident constraints (`INCIDENT-H7-2026-12-03.md`, #203)

- Disclose the incident and its containment verdict (CONFINED: 0 meaningful seed, cell or pair matches; no games; no H7 data returned to any worker) in the H7 report when H7 is read.
- Print the H7 stalemate reference from H7's own reference games only; the 62 percent figure was measured on V7 and must not be reused.
- Nothing from a development-start result may be presented as H7 evidence; PASS on development starts is not an H7 result.
- No worker other than the one Saad names may open H7 files; this proposal's author did not.

## 6. Expected runtime (estimate, not measured on H7)

The harness plays 32 duels. On the matched comparison (`TR2-cmp/tr2`, 368 greedy rows) the mean wall time per game was 0.071 s (maximum 0.42 s, total 26.0 s); the whole 4,896-row comparison took 288 s. Estimate for H7: a few seconds to about one minute of play plus start-up. A cap of 10 minutes is more than enough; Saad sets it. This cannot be confirmed without running H7, which is not requested.

## 7. Elements Saad must state in the authorisation (his words; nothing here is his wording)

1. The full 40-hex candidate commit C and freeze commit F, and that `git diff --name-only C F` is the one path `evaluation/heldout/H7.frozen_commit`.
2. The weights path at F and its SHA-256 `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab`; that the file at C hashes to it.
3. The sealed H7 file's SHA-256 (recorded by the orchestrator in `REVIEW_LOG.md`).
4. Approval (or rejection) of the narrow E1 amendment to `tests/test_e1_i_docs.py` (the `H7.frozen_commit` exemption), as an existing-test edit.
5. The SHA-256 of `tools/eval/run_h7.py`, `evaluation/h7_decision.py` and `evaluation/stats.py` at F, and acknowledgement that `run_h7.py` changed after the seal (E2) and that this is disclosed with the incident.
6. The symmetry reading of the reference rule ("wins minus losses at least 0").
7. One claim, one run: a crash, interruption or abort consumes it; no retry, no rerun, no second-claim token, no choosing another candidate on H7's results.
8. Greedy only, baseline-4 only, default paths, the exact command above, seed 0, no other flag.
9. Who runs it, in which clean worktree at F, with the seed key outside the checkout, the runtime cap, and where the output goes; that Saad reads the result himself.
10. The decision rule is the sealed one, unchanged, and the sentence allowed on ACCEPT (section 4).
11. The incident disclosure and the confound disclosure (sections 4 and 5) in the H7 report.
12. What the result does and does not authorise (no deployment or policy replacement by itself).
13. Whether the single claim is spent before the first human playtests (Gate 2 E8): hold H7 until Saad has seen the first rounds, or accept in writing that H7 judges candidate C only. A further training run after H7 would make this candidate no longer final.
14. The freeze after F: nothing that touches the run changes between F and the run; ordinary work continues elsewhere.
