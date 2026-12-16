# Spike-safe playable baseline — scoped audit, 2026-12-14

Builder/auditor: Oz session `01a272e3-23d0-72d0-a30b-b0d6529ad9f6`.
Branch `fix/default-spike-safe-baseline`, base `967f9d9`. Not independent review.

## Scope

Read the project rules and final-project requirements/configuration context,
existing baseline and spike-aware planner, shared mode factories, desktop
selection, browser bridge, packaging, server match/mode/rival adapters and
relevant tests. The `game-rules-audit` skill was loaded by name.

The change selects existing `baseline-4-spk1` in playable Baseline modes.
It does not change physics, observation fields, legal actions, trained models,
the historical scripted factories, or any held-out protocol/ledger. The default
mode label remains `Baseline (scripted)`; its controller identifies itself as
`baseline-4-spk1`.

## Checks

This is a change-scoped audit, not a fresh certification of every inherited
subsystem. NOT CHECKED is used for unchanged areas not separately re-audited,
rather than claiming an implemented system is missing.

| Checks | Status | Evidence / limitation |
| --- | --- | --- |
| A1–A3 five-operation interface | PASS for change boundary | No interface/engine changes. Runtime selection still constructs the existing controller and VersusEpisode path. |
| B1–B4 observations/legal feedback | PASS for change boundary | No observation, legal-list or result fields added. Only the controller selected by the frontend changes. |
| B5 legacy LLM prompt | NOT CHECKED separately | Legacy prompt/provider adapters unchanged; no paid call made. |
| B6 baseline information | PASS | Existing spike-aware planner consumes the same per-seat observation/legal tuple as the historical baseline. No engine reference or hidden state is passed by the selector. |
| C1–C4 illegal/terminal actions | PASS for change boundary | Shared wrappers and validation unchanged; focused web/room tests include legality and fallback checks. No new engine fuzzing performed. |
| D1–D2 episode/call limits | NOT CHECKED separately | No runner limits or provider-call behavior changed. |
| D3 timeouts and fallback labels | PASS for change boundary | Shared ModeRival and TimeLimitedRival retained; selection occurs before the fresh controller's first decision. Existing fallback tests passed in the focused run. |
| D4 trace content | PASS for change boundary | No trace schema changes. Generic mode id stays `baseline`; build hash and actual controller name distinguish the revised runtime. |
| D5 state ownership | PASS | Runtime helper chooses a controller only. Server/runner still owns the episode. |
| E1 shared physics | PASS | Route tests run the real engine for both seats; no alternate agent physics introduced. |
| E2 headless engine | PASS for change boundary | No engine imports or files changed; browser archive checks run without pygame/numpy/provider SDKs. |
| E3 action duration | PASS for change boundary | Existing versioned executor reused; no new action/cadence rule. |
| E4 determinism | PASS, focused coverage | Existing deterministic menu/bridge/rematch checks passed; new factories create independent controllers. |
| F1–F2 rule map | PASS | No rule/evidence-label change. Existing R-V-PT6a and spike-aware planner correction retained. |
| G1 seat enforcement | PASS, focused coverage | Desktop/server/bridge tests keep seat identity and legal tuple boundaries. |
| G2–G3 disguise/trap secrecy | PASS for change boundary | No changed identity, trap or observation logic; no new exhaustive swap enumeration. |
| G4 independent controller state | PASS | New test checks fresh controller and policy state per game. |
| G5 simultaneous stepping | PASS for change boundary | Engine untouched; both-seat spike-route regressions pass. |
| G6 per-seat limits/fallbacks | PASS, focused coverage | No budget/cadence change; new known-route checks have zero controller fallbacks. |
| H1–H2 authoritative online state | PASS for change boundary | No outgoing payload changes. Real preview sent 48 state messages with only seat A's allowed payload keys. |
| H3 input validation | PASS, focused coverage | Existing room/bridge input tests passed; no input handler change. |
| H4 server-side rival | PASS | Server baseline room wraps the new runtime controller in the existing TimeLimitedRival. |
| H5 keys/original assets | PASS for change boundary | Only the existing stdlib spike-aware module is added to game.zip; no provider SDK, key or original asset added. |
| H6 disconnect/rematch | PASS, focused coverage | Existing focused server/rematch tests passed. No new two-machine test. |
| H7 offline tests | PASS for new coverage | New tests use no external network/provider; preview check uses localhost only. |

## Verified results

- New regression file first failed at collection because the selector did not
  exist. Intermediate wiring exposed four positional-argument spy failures and
  one browser import-allowlist failure. Corrected the wiring and consolidated
  the selector into the existing bridge; no existing tests were weakened.
- Latest focused command (`uv run pytest -q` on the new default tests plus
  web/build/room/pygame/mode/spike-aware checks and three updated default-name
  assertions): **209 passed, 3 skipped**, 44.55 s.
- Full `uv run pytest -q`: **6 failed, 4658 passed, 72 skipped, 49 xfailed**,
  1143.20 s. Three obsolete default-name expectations were updated to the
  requested version and passed in the focused rerun. The other three are
  unchanged evaluation-ledger clean-tree guards refusing this uncommitted
  checkout. Full suite was not rerun after those three name-only test edits;
  no green full-suite result is claimed.
- New tests cover run and careful-step spike rejection, eight real-engine
  route/seat cases, desktop and server selection, both honest/legacy browser
  paths, independent controllers, unchanged AI selection and standalone TR2/TR3
  archives.
- Local preview `http://127.0.0.1:8795/`: HTTP 200, Baseline room WebSocket
  produced 48 correctly scoped state messages and the expected honest label.
  This is protocol verification, not a rendered browser/human playtest.
- Running trainer checked separately at 06:50:13 UTC: frozen manifest still
  matches, 420 updates / 6720 episodes, zero policy errors/fallbacks.

## Findings

- [note] `agents/spike_aware.py:41` — this version refuses known spike landings,
  including careful steps and climbs. It is not immunity: combat knockback,
  forced movement or incomplete observations can still cause a spike death.
- [note] Runtime selection intentionally differs from the historical
  `agents.modes.make_controller("baseline")` factory. Training/evaluation recipes
  remain reproducible and are not silently relabelled as spike-aware.
- [note] Three evaluation-ledger tests require a committed clean checkout and
  remain blocked here. Their guard and assertions were not changed; see session 32.
- [note] Work is isolated in `../sm-spike-safe-baseline`; the training worktree
  and existing game servers are untouched. The preview is not a production
  deployment or merge.

No blocking finding identified in the change scope. Saad decides acceptance.
No independent review, paid calls, held-out comparison, commit or merge.
