# Session 32 — Spike-aware playable Baseline default

| Field | Value |
| --- | --- |
| Tool / role | Oz in Warp, implementation under AGENTS.md |
| Session | `01a272e3-23d0-72d0-a30b-b0d6529ad9f6`, continuation of S31 |
| Date | 2026-12-14 UTC |
| Model setting | auto |
| Branch / base | `fix/default-spike-safe-baseline` / `967f9d9` |
| Worktree | `sm-spike-safe-baseline`, sibling of the original and training checkouts |
| Independent review | No; tests and audit are the builder's checks |
| Session URL | None. No shareable session URL was created. |

Saad: “switch the default baseline to [the] version … that avoids spikes …
even when moving carefully … the current default keeps dying to spikes”.

- Isolated the change from the five-hour running trainer in a new branch/worktree.
  Selected the existing `baseline-4-spk1`, whose planner rejects careful steps
  and climbs onto known spikes. No new physics or invulnerability.
- Added playable controller selectors to `web/bridge.py` and used the same
  choice for desktop mode selection. Server matches already go through the
  bridge. Honest labels, cadence, per-seat boundary and fallback wrappers remain.
- Added `agents/spike_aware.py` to hosted Python archives for both TR2 and TR3
  builds. No numpy, pygame or provider SDK needed in the extracted archive.
- Left all files under `agents/`, `pop/`, `tools/rl/`, model weights and frozen
  evaluation protocols unchanged. Historical baseline factories and the ongoing
  trainer's opponent mixture are deliberately unchanged.
- Added regression coverage for default selection, careful-step rejection,
  known spike routes in both seats, desktop/server construction, fresh state
  and isolated packaged games.
- Started a separate localhost preview at `http://127.0.0.1:8795/`
  (locked-environment process PID 44644). Existing servers were not restarted.
  Only the temporary preview's initial system-Python launch was replaced with
  its locked virtual-environment launch.
- Loaded `game-rules-audit` and `session-evidence`; wrote the scoped builder
  audit `docs/audits/AUDIT-2026-12-14-spike-safe-default.md`.

## Verified checks

The new tests failed at collection before the selector existed. Intermediate
wiring produced four argument-contract failures in existing pygame spies,
then one static browser import-allowlist failure. The final implementation
uses the existing bridge; no existing test assertions were relaxed.

Latest focused run:
`uv run pytest -q tests/test_runtime_spike_default.py tests/test_web_rival.py
tests/test_t22_modes.py tests/test_web_build.py tests/test_t22_server.py
tests/test_t22_pygame.py tests/test_pt6b_spike_aware.py
tests/test_t22fix1_modes.py tests/test_t22fix1_server_play.py
tests/test_t22fix2_overlap.py tests/test_web_bridge.py`, plus the three
default-name checks in `test_gate_t13_qa_online.py`,
`test_t43_baseline_disguise.py` and `test_t44_baseline_weapon.py`,
returned **209 passed, 3 skipped in 44.55 s**.

Full `uv run pytest -q` returned **6 failed, 4658 passed, 72 skipped,
49 xfailed** in 1143.20 s. Three failures asserted the previous default's
`versus-baseline` name; updated only those expected runtime names to
`baseline-4-spk1` and verified all three in the focused rerun above. The other
three were existing clean-checkout refusals in the evaluation ledger tests:
`test_eval_suite.py::test_a_real_heldout_run_is_claimed_once_per_frozen_policy`,
`test_qa_T08_probes.py::test_the_ledger_is_not_bypassed_by_seed_key_scenario_subset_trials_or_seed_base`,
and `test_qa_T08_probes.py::test_the_ledger_line_is_written_before_the_first_trial`.
The first was reproduced separately with the explicit clean-tree error.
No guard was bypassed, no frozen evaluation assertion changed, and no commit
was made to manufacture a clean-tree result. The full suite was not rerun after
the three expected-name edits; it is not claimed green.

Preview checks: HTTP **200**. A real localhost WebSocket Baseline room returned
**48** state messages, all for seat A and limited to allowed payload fields;
label `Baseline (scripted)`. No graphical browser or human playtest is claimed.

At **06:50:13 UTC**, verified the active training worktree's source/config/
dependency fingerprint against its saved manifest: **match**. Progress was
**420 updates / 6720 episodes**, **zero policy errors/fallbacks**, no final
summary yet. This change neither restarted nor modified that training run.

## Evidence and limits

The redacting extractor wrote 41 Claude/Codex transcript records outside Git,
excluding this run. It does not support the current Oz transcript; this record
uses this conversation's actual user messages/tool results, not an invented
transcript link. Number 32 avoids collisions with other checkout records.

Secret scanner: **615 text files, 0 findings** before final result/index edits.
`git diff --check` and Python `compileall` passed. Verified no changes under
`agents/`, `pop/`, `tools/rl/` or `evaluation/`.
No commit, PR, merge, production deployment, paid call, held-out comparison,
strength claim or independent review. Spike-aware planning cannot prevent a
combatant being knocked onto spikes.

Final check at **07:11:00 UTC**: trainer still running with a matching frozen
manifest, **536 updates / 8576 episodes**, **zero errors/fallbacks**; preview
PID 44644 still active. Final evidence scan again returned **615 text files,
0 findings** and diff hygiene passed.

## Main/Controls follow-up — 2026-12-14, approximately 07:25–07:28 UTC

Saad asked to update local main to match origin and rerun the webview.
Fetched origin; preserved main's nine dirty/untracked files in a byte-verified
external backup and named stash `before-main-controls-sync-2026-12-14`
(`c96870e6d4d40ec83d8bb106dfb261802815c21d`). Fast-forwarded main from
`daf250d` to `4f7fad7da8451d1e11e866407aa19aace6b92d15`; verified clean and equal
to origin/main. No merge commit or new authored commit.

Stopped only preview PID 44644 and relaunched port 8795 from updated main
with `--lan --host 127.0.0.1 --rival baseline`, PID 56655. Opened the local URL.
Verified HTTP 200 and actual served `controls-button` / `controls-panel` markup
and JavaScript handler. `tests/test_online_controls_panel.py`: **1 passed**.
No graphical click-through or full-suite rerun claimed for the Git sync.

This is a pure-main preview: its controller remains `versus-baseline`;
the spike-safe change stays on this isolated fix branch, not silently merged.
Training still matched its frozen manifest at the final check: 622 updates,
9952 episodes, zero policy errors/fallbacks. Main was left clean; this addendum
is deliberately recorded only in the fix worktree.
