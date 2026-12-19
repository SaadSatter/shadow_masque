# Prince of Persia mechanics reconstruction

A bounded, authored-room reconstruction inspired by Prince of Persia (1989),
by Jordan Mechner / Broderbund. This audit uses the current headless engine,
not authentic Level 1 or combat. No artwork or graphics installation is needed.
See [scope](docs/GAME_SPEC.md), [rule/source map](docs/RULE_SOURCE_MAP.md),
[source and artwork terms](docs/ASSET_PROVENANCE.md),
[frozen evaluation suite](docs/EVALUATION_SUITE.md), [evaluation](EVALUATION.md),
and [agent team](AGENT-TEAM.md). Original artwork is not licensed by the source
code license; see the provenance document for the stated terms and attribution.

## Final project: Shadow Masque (G2/G3, updated for G4 and G5)

**Current state (G5, updated 2026-12-18; this block wins wherever an older block below differs).** The current release is
`g5-final-v2` (official tag object `3aa7500`, official commit `0f3fc381fd29caadc348ec92ac10554589729fe4`), the corrective
successor of `g5-final` (official `62dd7ea5ffca636a536951bb2c6286975568f03f`); both are published on the course repository's
releases page, and `g5-final` is superseded but unchanged. The game code is development `4d6b6ac` (archive built from
`f1f1adab`); the deployed page https://saadsatter.github.io/shadow_masque/ reported build `fc7b14e1` on 2026-12-18. The
G4 text below (the Gold candidate `gold-end-screen`, TR-3 as "the" AI rival, three modes) is the 2026-12-14 record and is kept
as history. Release identities and checksums: [`docs/final/RELEASE_NOTES_G5.md`](docs/final/RELEASE_NOTES_G5.md) section 0.
Install, play and replay: [`docs/final/G5_REPLAY_AND_INSTALL.md`](docs/final/G5_REPLAY_AND_INSTALL.md). G5 deliverables:
[AAR](docs/final/AAR.md), [Final Playtest Log](docs/final/playtest/FINAL_PLAYTEST_LOG.md), [tracker export](tracker/README.md),
and the [Retrospective](https://github.com/columbia-university-ai-games/final-saadsatter/blob/main/game/docs/retrospective/README.md) (in the course repository). The player now has a Tutorial,
four scripted baselines (Default, Hunter, Skirmisher, Disarmer) and three learned AI styles (Easy = TR-3, Average = TR-4 Tactics,
Aggressive = TR-4 Pressure); TR-3 stays the default AI rival, no claim is made that TR-4 outperforms it, and TR-4 was not
evaluated on the held-out set. Online multiplayer needs your own server (below).

The rest of this file is the midterm's audit quickstart. The final project, a
two-rival versus game built on this engine, is documented in
[`docs/final/`](docs/final/README.md): [GDD](docs/final/GDD.md),
[Configuration](docs/final/CONFIGURATION.md), [scope lock (approved 2026-11-27, #127)](docs/final/SCOPE_LOCK.md),
[tracker](docs/final/TRACKER.md), [playtest log](docs/final/playtest/LOG.md),
the [release alignment plan](docs/final/RELEASE_ALIGNMENT.md),
and the agent team in [`docs/final/orchestration/`](docs/final/orchestration/README.md).

**The AI rival (G4, 2026-12-12).** "AI Model (trained)" is **TR-3**, a small PPO policy we trained
(weights `rival_weights/tr3-run-1.json`, SHA-256 `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`)
(the default since decision #306: `sm_playtest.py:31` `DEFAULT = "tr3"`; `SM_RIVAL=tr2` selects TR-2).
**TR-3 failed two of its nine frozen evaluation criteria** (C1: 146 wins against 148; C5: 186 time-up draws against a cap of 71)
and is shipped by Saad's documented exception (decision #300), not as a pass. TR-2 stays selectable as the immutable alternative policy
(the deterministic failed-decision fallback is the labelled `WAIT`, not TR-2), and the scripted baseline is a selectable mode. No held-out (H7) result and no live-model trial exist. The rival makes
no paid call.

Play the released browser build: <https://saadsatter.github.io/shadow_masque/> (G5 build; see the current-state block above)

Launch and replay (details in [`GAME_MODES.md`](docs/final/GAME_MODES.md),
[`ONLINE_PLAY.md`](docs/final/ONLINE_PLAY.md), [`VERSUS_RUNNER.md`](docs/final/VERSUS_RUNNER.md)):

```sh
uv run --extra play python play.py                  # start menu: AI Model, Baseline, Human vs Human
uv run --extra online python -m server               # public online play via Cloudflare Tunnel; prints the URL to share
SM_RIVAL=tr2 uv run --extra play python play.py      # TR-2 instead of the default rival (TR-3); the scripted baseline is a menu mode
uv run --extra play python play.py --replay traces/eval/20261026T060347Z-baseline-S3-100.jsonl   # replay a recorded single-player trace
uv run --extra train python - <<'PY'                 # replay a seeded duel from its recorded inputs: prints "replay identical: True"
from agents import modes
from agents.versus_baseline import make_baseline
from pop.versus import arena_episode
from pop.versus_runner import VersusRunner, replay
factory = lambda: arena_episode(time_limit_frames=600)
res = VersusRunner(factory, {"A": make_baseline(), "B": modes.make_controller("ai")}).run(0)
print(res["outcome"]["reason"], "replay identical:", replay(factory, res) == res["final_snapshot"])
PY
uv run --frozen --extra online --extra train --extra play pytest -q   # the full test suite
```

**Online play: run your own server.** Online multiplayer needs a running game server; nothing is hosted for you. Steps (facts from [`docs/final/ONLINE_PLAY.md`](docs/final/ONLINE_PLAY.md)):

1. Install `cloudflared` once (`brew install cloudflared` on macOS; see Cloudflare's documentation for other systems). No Cloudflare account is needed.
2. Run `uv run --extra online python -m server`. It starts the server on localhost, opens a temporary Cloudflare Tunnel and prints a public HTTPS URL to share. Each restart prints a new URL; Ctrl-C stops both processes.
3. On the same Wi-Fi you can skip the tunnel: `uv run --extra online python -m server --lan`.

The browser build in the release archive has no online server configured, so its local modes (Tutorial, Baseline, AI Model) work on their own. Details, options and limits: [`docs/final/ONLINE_PLAY.md`](docs/final/ONLINE_PLAY.md).

**Fallback taxonomy (G4-DOCS, 2026-12-12; one table, the same text in the GDD, Configuration, RL policy, game modes and README).** The word "fallback" names seven different things. Rows 1, 2 and 5 are choices someone makes; row 3 is the only runtime fallback; row 4 is a refusal, not a fallback.

| # | What it is | When and what happens | Label, limit and locator | G4 role |
|---|---|---|---|---|
| 1 | **Trained rival** (mode `ai`, "AI Model (trained)") | The rival a player gets. TR-3 (`rival_weights/tr3-run-1.json`, SHA-256 `7723bcee...7ab`, greedy) is the default (decision #306): `sm_playtest.py:31` `DEFAULT = "tr3"`, installed by `play.py:611-612`, `server/__main__.py:164-166` and `web/__init__.py:8`, and bundled by `tools/web/build.py:141,191`. TR-3 failed its frozen evaluation (REJECT: C1 146 wins against 148, C5 186 time-up draws against a cap of 71) and ships by Saad's documented exception (#300, #302), not as a pass | Loaded by SHA-256 only: `agents/modes.py` `make_controller`, `agents/rl/tr3.py:186` `load_net_tr3`, `sm_playtest.py:52-68` `_tr3_rival` | The graded rival. Not a fallback |
| 2 | **Scripted baseline** as a chosen rival mode (mode `baseline`, "Baseline (scripted)") | A player or operator picks it; it is never substituted by itself. Decision #217 names it the rollback rival | `agents/versus_baseline.py` `make_baseline`, `kind: scripted`, listed in `agents/modes.py` | Selectable mode and manual rollback. Not the demonstration |
| 3 | **Model-unavailable, inference-error or too-slow fallback** | The seat's controller raises, answers illegally or answers late. Evaluation runner: that decision is replaced by `WAIT` with `"source": "fallback"` after 5.0 s, counted per seat; a seat over `max_fallbacks` ends the run as "aborted", never dropped. Game seat (pygame, page): no input for that decision, logged `{"source": "fallback", "reason": ...}`. Online: a 0.04 s answer budget, a late answer is no input, counted in `slow`, kept in the server trace and never sent to a client. Inside the policy an exception returns `WAIT` and counts one `policy_error` | `pop/versus_runner.py:48` `FALLBACK_ACTION = "WAIT"`, `:50` `DEFAULT_TIMEOUT_S = 5.0`, `:70` `max_fallbacks`; `server/rival.py:18` `DEFAULT_BUDGET_S = 0.04`; `agents/modes.py:207-242` `_answer` and `fallback_log`; `agents/rl/policy.py:148-152` and `agents/rl/tr3.py:229-233` | **The G4 "deterministic fallback" demonstration** (command below) |
| 4 | **Weights unavailable or wrong** | A missing file or a wrong SHA-256 raises `WeightsError`: the game, the server (exit 2) and the web build refuse to start. There is no quiet switch to the baseline or to TR-2 | `agents/rl/policy.py:91` `load_net`; `server/__main__.py:119-124`; `tools/web/build.py` | Fail-closed, by design. Not a fallback |
| 5 | **The immutable, selectable alternative policy (TR-2)** (decision #300) | TR-2 (`agents/rl/weights/ppo-scroll-run-3.json`, SHA-256 `254690a8...6ebab`, 8 macros plus the masked `RIG_TRAP`) stays byte-identical and selectable. An operator chooses it (`SM_RIVAL=tr2`, read by `sm_playtest.py:40-49` `active_rival`) or rebuilds the page with `python tools/web/build.py --rival tr2` (`tools/web/build.py:191`); it is not switched on inside a running duel | `agents/rl/policy.py:41-42` `RIVAL_WEIGHTS`, `RIVAL_SHA256`; pinned by `tests/test_int_i_pin.py` | Rollback if TR-3 must be withdrawn. Not the demonstration |
| 6 | **Legacy midterm LLM runner** (`play.py --watch model-history --live`, `evaluate.py --live`) | A timed-out, failed or unparseable model call is replaced by `WAIT` with `"source": "fallback"`. The midterm text said "scripted-baseline action" and "5 s"; the code says `WAIT` and 20 s | `pop/runner.py:37` `DEFAULT_CALL_TIMEOUT_S = 20.0`, `:38` `FALLBACK_ACTION = "WAIT"`; provider client 15.0 s and 0 retries (`agents/providers.py:97,106`) | Not the final rival. No live-model trial exists in G4 |
| 7 | **Release-level rollback** (not game code) | The previous official snapshot (official `main` 939a445, the G2/G3 build) if the G4 push must be withdrawn (#217) | `docs/final/RELEASE_ALIGNMENT.md` | A repository state, not a runtime behaviour |

**Which row satisfies the G4 "deterministic fallback" demonstration:** row 3, the labelled `WAIT` fallback. Forced failure, no network, no key, no paid call, and no tight timing bound (an injected clock for the runner; wide margins elsewhere):

```sh
uv run --frozen --extra online --extra train --extra play pytest -q \
  tests/test_versus_runner.py::test_slow_decision_on_injected_clock_is_a_labelled_timeout_fallback \
  tests/test_t22_server.py::test_the_default_budget_is_forty_milliseconds_and_a_slow_ai_seat_is_a_logged_fallback \
  tests/test_t22_modes.py::test_a_policy_error_is_a_labelled_fallback_too \
  "tests/test_qa_T22_probes.py::test_server_ai_seat_gets_only_seat_b_and_a_slow_policy_is_a_logged_fallback_never_sent" \
  tests/test_tr3_default.py::test_pygame_ai_seat_recovers_from_a_tr3_inference_error \
  tests/test_qa_FB_COUNT_c1.py::test_f1_seat_rival_unique_failed_decisions_is_one \
  tests/test_qa_FB_COUNT_c1.py::test_f1_server_trace_failed_decisions_is_one_and_log_keeps_both
```

The first test forces a 6 s decision against the 5.0 s limit and checks every answer is `WAIT`, `"source": "fallback"`, reason `timeout`. The second forces an online seat that sleeps 0.5 s against a 0.01 s budget and checks the fallbacks are logged and never sent to the client. The third forces a policy error in the game seat. The fourth (`tests/test_qa_T22_probes.py`, the "slow policy" probe) blocks the policy and checks that the tick never waits for it. On this base that probe has no wall-clock bound (T28-fix4 item 3, comment at the test); the timing failure the G4-AUDIT-2 report saw (`worst advance() 0.153 s vs 0.15 s`) was on `main` e6e22d9, which has the older version. The game-seat policy-error test builds the default rival, so it exercises TR-3 (`sm_playtest.py:31`). `tests/test_tr3_default.py` adds forced-failure tests for the TR-3 rival at the pygame seat, the online server seat and the versus runner. One failed decision is one counted fallback in every front end: `trace["fallbacks"]` lists diagnostic entries (about 2 per failed TR-3 decision: `controller_failed_no_input` and `policy_error`), and `trace["failed_decisions"]` is the count of failed decisions (`web/fallback_count.py`, `server/match.py`, `play.py:414-415`). The TR-3 policy error path itself is `agents/rl/tr3.py:229-233`.

Trap key (local play, `play.py ARENA --versus` and against an AI): seat A rigs a trap with
**E**, seat B with **;**. It sends the same `RIG` as an AI seat, with the same limits: 4 traps per
rival, standing and free, on a plain floor cell ahead (see [`VERSUS_SPEC.md`](docs/final/VERSUS_SPEC.md)).

Art and rights: [`docs/ASSET_PROVENANCE.md`](docs/ASSET_PROVENANCE.md) and
[`docs/final/ART_PROVENANCE.md`](docs/final/ART_PROVENANCE.md). *Prince of
Persia* is Ubisoft's franchise; the reference source's README grants no rights in it.

## G4 deliverables (links)

Every artifact the G4 gate asks for, with one link each. Nothing here says Gold is approved; the build is the Gold *candidate* until the instructor decides. The TR-3 evaluation report and results came in unchanged from `gate/TR3-EVAL` f511ea5.

**How the repositories, tags and the deployed build relate (updated 2026-12-14).**

- **Current Gold candidate: `gold-end-screen`** (development tag on `2841d2a9f79fac4a93847b04fe07434448648bba`, release https://github.com/SaadSatter/shadow_masque/releases/tag/gold-end-screen; official tag `gold-end-screen` in the course repository; chosen by Saad 2026-12-14): `gold-controls-panel` plus an end-of-duel popup (You Won, You Lost or Draw) with equal-size Rematch and Main menu buttons, on the online and hosted pages (PR #99); gameplay, AI, TR-3 weights, `game.zip` and evaluation configuration are unchanged. Identity record: [`docs/final/RELEASE_ALIGNMENT.md`](docs/final/RELEASE_ALIGNMENT.md), "Gold candidate: gold-end-screen".
- **Previous Gold candidate: `gold-controls-panel`** (development tag on `c19f5004f76c183b127e99c331769c67a5fbc2c2`, release https://github.com/SaadSatter/shadow_masque/releases/tag/gold-controls-panel; official tag `gold-controls-panel` in the course repository). It adds the in-game Controls panel to the original Gold build; gameplay, AI, weights and evaluation configuration are unchanged. Identity record: [`docs/final/RELEASE_ALIGNMENT.md`](docs/final/RELEASE_ALIGNMENT.md), "Successor Gold candidate".

- **Development `gold`** (tag on `eb997e601fb676e5cc77caccb87e4e5129586c1c`, in this repository) is the original Gold build, kept unchanged as history: the exact build whose `game.zip`, `SHA256SUMS` and source archive are on the development release. The tag never moves.
- **Official `gold`** (tag on `f5c2cc064372c4e64ae502b97bb06498396e8bf8`, in the course repository) is the same build copied into the official repository's `game/` folder. It never moves.
- **Official `main`** is what the course grades (the assignment grades the last push to official `main` before the deadline). It holds the same runtime code, assets, weights, evaluation results and release archives as `gold-controls-panel`, plus later **documentation-only** corrections to the GDD, Configuration Document, Playtest Log, tracker, Risk Register, README and agent files. It is therefore not byte-identical to that tag; it differs only in the documentation files listed in [`docs/final/G4_DOC_ALLOWLIST.md`](docs/final/G4_DOC_ALLOWLIST.md) and [`docs/final/RELEASE_ALIGNMENT.md`](docs/final/RELEASE_ALIGNMENT.md).
- **Superseded again 2026-12-18 (G5-DOCS-SYNC).** `g5-final` and `g5-final-v2` are now published (official tags on `62dd7ea` and `0f3fc38`); the next bullet's "proposed final release" and "nothing is tagged yet" are out of date. The current release is `g5-final-v2`, and the live page reports build `fc7b14e1` (see the current-state block at the top of this section). The next bullet is the 2026-12-17 record.
- **Superseded 2026-12-17 (G5-REL).** The bullets of this list name the 2026-12-14 state (current candidate `gold-end-screen`). The deployed build is now the web build of development `851241a` (the delivered game-code commit; build `0378fa32`, with the Tutorial, the Baseline and AI pickers and the spike-death fix); the proposed final release `g5-final` is described in [`docs/final/RELEASE_NOTES_G5.md`](docs/final/RELEASE_NOTES_G5.md) and nothing is tagged yet. Official `main` `game/` is byte-identical to `851241a` (official `291978a`, checked 2026-12-17), so "same runtime code as `gold-controls-panel`" below is no longer true of it. `gold`, `gold-controls-panel` and `gold-end-screen` are unchanged. Install and replay: [`docs/final/G5_REPLAY_AND_INSTALL.md`](docs/final/G5_REPLAY_AND_INSTALL.md).
- **The deployed build** at https://saadsatter.github.io/shadow_masque/ is the web build of `gold-end-screen` (build `37566ffd`, same `game.zip` and weights as the release). The Pages workflow rebuilds from `main` on each push; documentation-only commits leave the build manifest and `game.zip` unchanged, so the build hash stays `1023d542`. (The original Gold web build was `140aa513`.)
- **CI before merge.** Development `main` requires the `pytest (Python 3.11)`, `pytest (Python 3.12)` and `smoke` checks to pass before a pull request can merge (branch protection, administrators included, enabled 2026-12-14). Official `main` is course-owned: its ruleset `protect-main` (deletion and force-push only) is controlled by course staff. Our official merges were made only after official CI passed, but that repository does not enforce it.

Links to documentation in this table name files on `main`, which carry the corrections; links to the build, `game.zip` and the release name the `gold-end-screen` tag (the original `gold` tag is kept as history).

| Deliverable | Where |
| --- | --- |
| Final GDD and Configuration (dated G4 blocks) | [`docs/final/GDD.md`](docs/final/GDD.md), [`docs/final/CONFIGURATION.md`](docs/final/CONFIGURATION.md) |
| Release plan, build-identity check, rollback | [`docs/final/RELEASE_ALIGNMENT.md`](docs/final/RELEASE_ALIGNMENT.md) |
| Deterministic fallback (taxonomy and the one command) | the table above in this README; also [`docs/final/RL_POLICY.md`](docs/final/RL_POLICY.md), [`docs/final/GAME_MODES.md`](docs/final/GAME_MODES.md) |
| Launch, online play and replay | the quick-start block above; [`docs/final/ONLINE_PLAY.md`](docs/final/ONLINE_PLAY.md); [`docs/final/WEB_BUILD.md`](docs/final/WEB_BUILD.md) |
| AI rival (TR-3; alternative policy TR-2) and its evaluation | [`docs/final/RL_POLICY.md`](docs/final/RL_POLICY.md); TR-3 evaluation report [`TR3-EVAL.md`](docs/final/orchestration/reports/TR3-EVAL.md) (verdict REJECT) and results [`evaluation/results/TR3-EVAL/`](evaluation/results/TR3-EVAL/); the exception, [`DECISION-292`](docs/final/orchestration/DECISION-292-TR3-2026-12-09.md) and [`DECISION-293`](docs/final/orchestration/DECISION-293-TR3-FREEZE-2026-12-10.md) (both are in tag `gold`) |
| CI | [`.github/workflows/ci.yml`](.github/workflows/ci.yml), [`.github/workflows/web-smoke.yml`](.github/workflows/web-smoke.yml); the run on the current candidate `gold-end-screen`: https://github.com/SaadSatter/shadow_masque/actions/runs/49436636849 (PR #99 head a02058f, Python 3.11 and 3.12, each 4746 passed, 72 skipped, 49 xfailed); the previous candidate: https://github.com/SaadSatter/shadow_masque/actions/runs/49211981243 (push on c19f500, Python 3.11 and 3.12, each 4746 passed, 72 skipped, 49 xfailed); original Gold: https://github.com/SaadSatter/shadow_masque/actions/runs/49094967543 (eb997e6, 4745 passed) |
| Playtest log, protocol, consent, questionnaire | [`docs/final/playtest/LOG.md`](docs/final/playtest/LOG.md), [`PROTOCOL.md`](docs/final/playtest/PROTOCOL.md), [`CONSENT.md`](docs/final/playtest/CONSENT.md), [`QUESTIONNAIRE.md`](docs/final/playtest/QUESTIONNAIRE.md) |
| P03 release verification playtest (Saad's own record; Controls-panel build) | [`docs/final/orchestration/PLAYTEST-P03-2026-12-13.md`](docs/final/orchestration/PLAYTEST-P03-2026-12-13.md); [`docs/final/playtest/LOG.md`](docs/final/playtest/LOG.md) section 12 |
| P04 comparative playtest (trained rival vs the spike-aware scripted baseline `baseline-4-spk1`; Saad's record; session 2026-12-14 about 01:00 ET on Gold plus a local baseline-selection change, per Saad) | [`docs/final/orchestration/PLAYTEST-P04-COMPARATIVE.md`](docs/final/orchestration/PLAYTEST-P04-COMPARATIVE.md); [`docs/final/playtest/LOG.md`](docs/final/playtest/LOG.md) section 13 |
| P02 release playtest record (Saad's own), and the P02 section of the log | [`docs/final/orchestration/PLAYTEST-P02-2026-12-11.md`](docs/final/orchestration/PLAYTEST-P02-2026-12-11.md); [`docs/final/playtest/LOG.md`](docs/final/playtest/LOG.md) section 11 |
| G4 evaluation summary and release triage | [`docs/final/evaluation/G4_EVALUATION_SUMMARY.md`](docs/final/evaluation/G4_EVALUATION_SUMMARY.md), [`docs/final/G4_RELEASE_TRIAGE.md`](docs/final/G4_RELEASE_TRIAGE.md) |
| Tracker, weekly PPP, project plan, risk register | [`docs/final/TRACKER.md`](docs/final/TRACKER.md) ([weekly PPP](docs/final/TRACKER.md#weekly-ppp-progress-plans-problems)), [`docs/final/PROJECT_PLAN.md`](docs/final/PROJECT_PLAN.md) |
| Production agents, coverage map, origin notes, handoff chain, R-C revision | [`AGENT-TEAM.md`](AGENT-TEAM.md); the signed review packet (#324, #325) `docs/final/orchestration/drafts/G4-SAAD-REVIEW-PACKET.md`; R-C applied 2026-12-12 in commits [83f0cad](https://github.com/SaadSatter/shadow_masque/commit/83f0cad) and [8a38361](https://github.com/SaadSatter/shadow_masque/commit/8a38361); the T43 chain in [`docs/final/orchestration/reports/`](docs/final/orchestration/reports/) (`T43-*.md`) |
| G4 recording (3 to 5 minutes) | https://drive.google.com/file/d/1_gwvtK0WjOVG-nEIIx6-ocDjHIHoKfNI/view?usp=drive_link |
| Recording script and shot list | [`docs/final/G4_RECORDING_SCRIPT.md`](docs/final/G4_RECORDING_SCRIPT.md) |
| Discussion post draft (the eight links) | [`docs/final/G4_DISCUSSION_POST.md`](docs/final/G4_DISCUSSION_POST.md) |
| Accepted defects and limits | the "Known limitations" parts of the dated G4 block in [`docs/final/GDD.md`](docs/final/GDD.md) |
| Rule source map | [`docs/RULE_SOURCE_MAP.md`](docs/RULE_SOURCE_MAP.md) |
| Art and rights | [`docs/ASSET_PROVENANCE.md`](docs/ASSET_PROVENANCE.md), [`docs/final/ART_PROVENANCE.md`](docs/final/ART_PROVENANCE.md) |
| Gold candidate tag, `game.zip`, `SHA256SUMS`, release note | https://github.com/SaadSatter/shadow_masque/releases/tag/gold-end-screen (official tag: https://github.com/columbia-university-ai-games/final-saadsatter/releases/tag/gold-end-screen; previous candidate `gold-controls-panel`); original Gold: https://github.com/SaadSatter/shadow_masque/releases/tag/gold (official tag `gold`: https://github.com/columbia-university-ai-games/final-saadsatter/releases/tag/gold; the official repository has the tag, no release object); outcome in `RELEASE_ALIGNMENT.md` "Outcome 2026-12-13" |
| Official repository and the Gate decisions issue | https://github.com/columbia-university-ai-games/final-saadsatter and its issue #1 |

## Week 7 Pair Audit — 8-Minute Quickstart

**Owner remains silent. Auditor copies the blocks in order.** Use macOS/Linux
bash or zsh. Prerequisites: Git, Python 3.11 or 3.12, `uv` on PATH, network
access to GitHub/PyPI/Anthropic, authorized course-repository access, and an
Anthropic API key with API credits (a chat subscription is insufficient).
Install Git/Python/uv before the timed audit. No Pygame, original artwork,
manual Python edits, or GitHub CLI is required. Installation time depends on
network speed; prepare the environment before the eight-minute timer.

**Directory:** start in the parent directory where you want a new course clone.
Use a new destination name if `game-dev-f26-pair-audit` already exists.

```sh
git clone --single-branch --branch saadsatter/midterm https://github.com/columbia-university-ai-games/game-dev-f26.git game-dev-f26-pair-audit
cd game-dev-f26-pair-audit/midterms/saadsatter
export UV_CACHE_DIR="${TMPDIR:-/tmp}/pop-pair-audit-uv"
uv sync --frozen --extra model --python 3.12
```

**Every remaining shell block runs from `midterms/saadsatter/`**, including CI
commands. In the personal development clone, use its repository root instead.
Expected: dependency installation succeeds, including `anthropic` and `pytest`.

Before the timer, load the key in this same shell. This prompt hides typing,
does not put the key in shell history, and never prints its value:

```sh
set +x
export ANTHROPIC_API_KEY="$(uv run --frozen python -c 'import getpass; print(getpass.getpass("Anthropic API key (hidden): "))')"
uv run --frozen python -c 'from agents.providers import check_credentials; check_credentials("anthropic"); print("Credential present; value not displayed (not an authentication test)")'
```

Do not paste credentials into chat, source files, recordings, or the README.
Do not run `env`, `printenv`, or shell tracing during the audit.

### Minutes 0–3: five operations on S1, seed 0

S1 is a declared tuning scenario; the room layout and rules are unchanged.
This single process keeps state between commands. Copy the entire block:

```sh
uv run --frozen python audit.py --scenario S1 <<'AUDIT'
reset 0
observe
legal_actions
step NOT_AN_ACTION
step RIGHT
outcome
step RIGHT
step JUMP_RIGHT
step RIGHT
step RIGHT
step RIGHT
step RIGHT
step RIGHT
step RIGHT
step RUN_JUMP_RIGHT
step RIGHT
step UP
outcome
quit
AUDIT
```

Expected JSON, in order:

- `reset`: initial observation; `observe`: current room tiles, kid/HUD and
  visible mechanisms only. No other rooms, answer key, or engine internals.
- `legal_actions`: list containing `RIGHT`, `WAIT`, and other current actions.
- Illegal action: `accepted: false`, `error: "unknown action"`,
  `observation_unchanged: true`, `frames_unchanged: true`.
  World state, action count, and time do not advance. **The existing interface
  does increment its invalid-action counter**; five consecutive refusals end
  the episode. “Unchanged” means game state, not refusal bookkeeping.
- First `RIGHT`: `accepted: true`; intermediate outcome `status: "ongoing"`.
- Final outcome: `status: "terminal"`, `reason: "won"`, `score: 1`,
  `actions: 12`, `invalid_actions: 1`.

For interactive exploration, run `uv run --frozen python audit.py --scenario S1`
and type the same operation names. `reset 0` restarts; `quit` exits. `--scenario`
also accepts S2 or S3. Routes above are human test instructions only, never
passed to the model or baseline.

### Minutes 3–4: complete heuristic baseline episode

```sh
uv run --frozen python audit.py --scenario S1 --episode baseline
```

Expected: terminal `won`, score 1, zero model calls, a printed JSONL path in
`traces/audit/` ending `-baseline-S1-0.jsonl`. This is the real heuristic
baseline through the episode runner, not a replay of the route above.

### Minutes 4–6: short live Anthropic episode and saved trace

```sh
uv run --frozen python audit.py --scenario S1 --episode live
```

This makes **up to four paid calls** to `claude-haiku-4-5`, up to 400 output
tokens per call, with an eight-second runner timeout per call and SDK retries
disabled. Usually a few cents or less; not a dollar-denominated spending cap.
A timed-out request may still be billed. This is an audit smoke episode, not a
final-suite result. It ends on death/win or the existing `call_limit`; a win is
not required. Expect `status: "terminal"`, `calls` at most 4, and a trace path
ending `-model-history-S1-0.jsonl`. Output includes tokens and estimated cost.

```sh
uv run --frozen python - <<'PY'
import json
from pathlib import Path
paths = sorted(Path('traces/audit').glob('*-model-history-S1-0.jsonl'))
if not paths:
    raise SystemExit('No live audit trace: run the live command successfully first.')
p = paths[-1]
rows = [json.loads(line) for line in p.read_text().splitlines()]
print('Saved trace:', p)
print('Header:', json.dumps(rows[0], sort_keys=True))
print('Recorded step rows:', len(rows) - 1)
PY
```

The header records outcome, usage, calls and failures; subsequent lines record
actions, sources and model replies. A missing key stops before any episode.
Auth/network/rate-limit errors can produce labeled fallbacks: **all failed
calls are not proof of live gameplay** (the CLI exits nonzero in that case).
Fix credentials/access and retry; never present a fake or old trace as this run.

### Minutes 6–8: latest course CI and regression checks

Open [PR #57](https://github.com/columbia-university-ai-games/game-dev-f26/pull/57)
and the [midterm-saadsatter workflow](https://github.com/columbia-university-ai-games/game-dev-f26/actions/workflows/midterm-saadsatter.yml).
Choose the newest run for `saadsatter/midterm`, confirm its commit equals the
PR head, and inspect **saadsatter deterministic checks (Python 3.11/3.12)**.
Both must be green. Older green runs do not verify a newer commit. The course
starter and Minigame tests are separate checks.

```sh
uv run --frozen pytest -q tests/test_audit.py tests/test_regressions.py tests/test_trace_replay.py
```

Expected: all pass. Full deterministic suite: `uv run --frozen pytest -q`.
The offline provider SDK test runs with the installed `model` extra; other
optional artwork tests may skip in the personal clone without bundled images.

**Known S3 crash:** fixed in development commit
[f9c2c14bb543b8b084da2ae087fd0126b23a791f](https://github.com/SaadSatter/princeofpersia_reconstruction/commit/f9c2c14bb543b8b084da2ae087fd0126b23a791f).
A loose ledge falling during `UP` previously caused `_enter(None)` / TypeError;
climbing down could leave the kid hanging in air. Regression tests cover both.
The audit transfer includes that existing fix; it changes no frozen scenarios
or historical results. S1 is used to keep the timed demonstration short.

**Unrelated red check:** “Minigame submission boundaries” rejects the required
root midterm workflow. Trusted base [scripts/minigames.py lines 25–27](https://github.com/columbia-university-ai-games/game-dev-f26/blob/66f051b20fea7c341eab4c5bc6c5845128309500/scripts/minigames.py#L25-L27)
protect `.github/`; [lines 163–174](https://github.com/columbia-university-ai-games/game-dev-f26/blob/66f051b20fea7c341eab4c5bc6c5845128309500/scripts/minigames.py#L163-L174)
reject protected changes for non-maintainers even outside the Minigame lab.
The midterm brief explicitly requires `.github/workflows/midterm-saadsatter.yml`.
Course staff must reconcile this policy conflict. No bypass is included.

## After the pair audit

Generated audit traces live separately in `traces/audit/`; preserve the useful
trace for evidence, without editing `traces/eval/` or old live trials. This is
not yet a finished submission: final model comparisons, student-authored log
and limitations, independent review, peer notes and recording remain required.
