# Session 33 — TR-4 five-opponent RL rival

| Field | Value |
| --- | --- |
| Tool and role | Codex GPT-6, implementation and measurement under AGENTS.md |
| Session | `01a27c4d-be7f-75b0-af0e-2c5b837e5855` |
| Date | 2026-12-16 UTC |
| Branch and base | `training/tr4-five-opponent-rl`, `f5b339b` |
| Review | Builder's own checks |
| Session URL | None. Local session with no shareable URL. |

Saad asked for an “AI Trained RL model for shadow_masque that can beat the 4
major baseline opponents and previous TR3 model” on a new branch.

- Identified the four spike-aware baselines from the frozen TR-3 protocol. The
  existing five-hour actor's 320 development games included 61 timeouts
  against Lurk and 57 against TR-3.
- Fine-tuned locally for 40 PPO updates and 800 duels with 110,166 macro
  decisions. Selected update 20 using development results. The exported actor
  has new weights, with an observation-based search and close-combat controller.
- Verified majority wins against all five opponents in each of two matrices.
  The separate-start fixture used 24 start pairs disjoint from training
  pairs. The 800 benchmark episodes finished with zero aborts or fallbacks.
  The result covers the integrated controller. [Training and evaluation](../final/evaluation/tr4/README.md)
- Made TR-4 opt-in for desktop and LAN through the existing hash-checked AI
  selector. Verified pygame startup with a dummy video driver and a generated
  screenshot, plus a standard-runner duel through the runtime factory.
- Applied `evaluate-rival`, `game-rules-audit`, and `session-evidence`.
  The redacting extractor recorded 43 earlier transcripts outside this
  repository. [Scoped builder review](../audits/AUDIT-2026-12-16-tr4.md)

## Verification

- The focused regression run returned 124 passed. It covered the new TR-4
  factory, TR-3 compatibility, versus runner, online payload boundaries,
  trap visibility, scrolling view, and determinism.
- The loopback rerun of 46 online, runtime, and browser build checks
  returned 44 passed, 1 skipped, and 1 expected failure.
- After relocating the trainer outside the frozen protocol tree, the three
  targeted protocol and training-isolation guards passed. Five replayed
  matchups reproduced the recorded decision-trace and final-state hashes.
- Built both existing browser variants with TR-4 selected in the build
  process and confirmed each manifest's expected weights pin.
- Runtime smoke over 165 TR-4 decisions after the benchmark workers finished:
  0.68 ms median, 3.53 ms p95, 4.31 ms maximum, and zero fallbacks. This
  measured controller calls in one scripted duel.
- The first required `uv run pytest -q` encountered loopback bind refusals in
  the default sandbox and a dirty-tree refusal in the evaluation ledger. It
  also exposed a trainer location/import regression that was fixed and
  verified with targeted reruns. The first full run was interrupted with
  exit 130 after those failures. The full suite did not complete.
- The documentation scan covered 1,113 text files with zero findings.

## Playable roster correction

Saad identified the intended four scripted opponents as Default, Hunter,
Skirmisher, and Disarmer. Verified their runtime factories in the web bridge
and server, added the playable roster as the evaluator's default, and retained
the historical roster for reproducibility. Benchmarked the same frozen
checkpoint against the intended four plus TR-3 on both start matrices.
All 800 matches finished with zero fallback or reset errors. Separate-start
wins were 74, 79, 72, 84, and 54 of 96 respectively. The TR-3 trace hashes
matched the earlier runs. [Corrected benchmark](../final/evaluation/tr4/README.md)
The BL3, TR-4, and frozen-manifest regression run passed 51 tests. The
playable-roster factory test and deterministic TR-4 seat test passed together
in a final two-test run. The updated evidence scan found zero secrets.

## Added Lurk

Saad asked to add Lurk to the comparison. The default evaluation roster now
also includes `baseline-lurk-spk1`. The extended run finished 960 duels with
zero aborts, fallbacks, or reset errors. TR-4 beat all six opponents on each
matrix and won 52 of 96 against Lurk on the separate starts. Every extended
trace and final-state hash matched the corresponding previous playable or
historical matchup. Four targeted roster, runtime, and protocol tests passed.
[Six-opponent benchmark](../final/evaluation/tr4/README.md)

## Playtest sword throw

Saad reported that TR-4 stood across spikes without using a clear sword
throw. Reproduced the decision with the target four cells away. The
controller now considers a throw over intervening spikes against a visible
rival when the shot cannot be deflected and the sword can land on
recoverable ground. The regression failed before the fix and passed
after it. The test also checks a matching stance and a barred gate.
Reopened the desktop playtest with the new controller.
The arena regression also verified that the throw hits over spikes, reducing
the opponent from three hearts to two. All four TR-4 tests passed. The 576-game
separate-start benchmark reproduced every pre-fix decision-trace hash and
the same outcomes. The full pytest rerun was stopped before completion.

## Tactical fighter follow-up

Saad reported that the revised playtest rival was too easy to kill and rarely
threw strategically. Ran frozen-TR-4 and snapshot self-play alongside the
stronger scripted rivals. The final melee PPO checkpoint follows 35 updates,
980 episodes, and 8,449 combat decisions. A separate throw policy uses observed
features and paired rollout return differences. The two models load by pinned
SHA-256, alongside the existing TR-4 navigation actor.

Against current TR-4 the tactical build won 14, drew 24, and lost 2 of 40
close-start games. Against Skirmisher it landed 12 throws and rearmed six
times. These development starts were used in training. Rebuilt and opened an
opt-in web preview on localhost:8798. The manifest identified both learned
checkpoints. [Training and benchmark evidence](../final/evaluation/tr4/tactics/README.md)

The accelerated separate-start evaluation completed 192 games. The tactical
rival went 54–36–6 against frozen TR-4 and 78–0–18 against Skirmisher. It
landed 30 of 36 throws and rearmed 12 times against Skirmisher. There were
zero aborts and fallbacks. Stopped the larger standard-library benchmark and
the full pytest run before completion. Seven targeted tests passed, and
one TR-3 timing failure passed on an isolated rerun. The served build
`e369e9b9` passed a localhost WebSocket AI-room and own-seat payload smoke.

## Draw reduction follow-up

Saad requested fewer draws and more definitive wins against evasive play.
Built a configurable sparring rival that maintains a small gap and a pursuit
controller that limits repeated inputs in pinned positions. Trained a new
checkpoint through two runs of 600 and 500 games, with a −0.85 draw reward
and frozen Tactics and rolling self-play in the mixture.

On arena starts excluded from training, the chosen checkpoint won 44 of 96
against prior Tactics and 76 of 96 against the three-cell evader. Timeouts
fell from 88 to 4 and 18 to 0 respectively. Of 88 prior timeouts against
Tactics, 40 became wins, 12 losses, 32 double KOs and 4 remained timeouts.
The standard-library controller matched all 24 sampled benchmark traces.
The focused suite returned 25 passed and 1 skipped. Opened local build
`79ee9072` on port 8799 and verified an actual AI room's seat-A state.
[Training logs and matches](../final/evaluation/tr4/pressure/README.md)
The full pytest invocation was interrupted with exit 130 before completion.
The final evidence scan covered 1,132 text files with zero findings.
