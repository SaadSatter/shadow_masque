# Shadow Masque G5: install, run and replay the delivered build

Written 2026-12-17 (task G5-REL). The delivered game-code commit is development `851241a`
(`851241a60ed4f6a1af862d3fec2298d1116ca3f2`); its identity record is in
[`RELEASE_NOTES_G5.md`](RELEASE_NOTES_G5.md). The commands were run on 2026-12-17 from the unpacked
release archive and, for sections 2, 5 and the fallback tests, also from a fresh clone of `851241a`
(both in a scratch folder, not a working checkout). The table at the end says what was and was not run.

> **Status 2026-12-18 (G5-DOCS-SYNC):** `g5-final-v2` is published and is the current release; `g5-final` is superseded. Read "proposed" in the next note as "published".
>
> **Update 2026-12-18 (G5-V2, release `g5-final-v2`).** The successor release includes PR #108. Its game-code
> commit is development `4d6b6ac`; the archive is built from `f1f1adab`: `shadow-masque-f1f1ada-source.tar.gz`
> (SHA-256 `29a3d8caece2ee0a65db2d415d9850d6488d9b331a5ffaf656fbefd19e4334c5`) and `shadow-masque-web-d97d98f3.zip`
> (`e7671f6e0a88cbde364e8bb703c4a56827a59091ca617393b9a5b2678fa014f8`). For that release use these names and the hash
> `d97d98f3` wherever this page says `shadow-masque-851241a-source.tar.gz`, `shadow-masque-web-0378fa32.zip` or `0378fa32`,
> `cd shadow-masque-f1f1ada`, and `--commit f1f1adab`. Everything else is unchanged. The web zip is built with no online
> origin, so its Human vs Human link says no online server is configured and its local play works on its own.
> Online multiplayer needs a running game server: follow the README ("Online play: run your own server") to run your own
> server and Cloudflare Tunnel, or use `--lan` (section 4). The release does not depend on any personal server or temporary endpoint. Checked 2026-12-18 from the unpacked `f1f1adab` archive: the five fallback tests (`5 passed`) and the
> web zip served statically and loaded in Chrome (status `ready`, frames advanced, no console errors, Baseline Hunter).
> The text below is the `g5-final` (`851241a`) version as written on 2026-12-17.

Needs: `git`, Python 3.11 or newer, and [`uv`](https://docs.astral.sh/uv/). Nothing here needs a
network key, an API key or a paid call. The original DOS level files are not needed and are not in the
repository; the game runs without them.

## 1. Get the build

Either the release archive or a clone of the delivered commit.

**From the archive** (built by `tools/release/build_archive.py`, see the release notes for the sums):

```sh
shasum -a 256 -c SHA256SUMS                     # both files report OK
tar xzf shadow-masque-851241a-source.tar.gz
cd shadow-masque-851241a
```

**From the repository:**

```sh
git clone https://github.com/SaadSatter/shadow_masque.git
cd shadow_masque
git checkout 851241a60ed4f6a1af862d3fec2298d1116ca3f2
```

The official course repository holds the same game under `game/` (byte-identical to `851241a`, checked
by the release script). Its folder is `game/`, so the commands below work after `cd game`.

## 2. Check the deterministic core (a seeded duel replays identically)

```sh
uv run --extra train python - <<'PY'
from agents import modes
from agents.versus_baseline import make_baseline
from pop.versus import arena_episode
from pop.versus_runner import VersusRunner, replay
factory = lambda: arena_episode(time_limit_frames=600)
res = VersusRunner(factory, {"A": make_baseline(), "B": modes.make_controller("ai")}).run(0)
print(res["outcome"]["reason"], "replay identical:", replay(factory, res) == res["final_snapshot"])
PY
```

Expected last line: `won:A replay identical: True`. The AI seat is the default rival, TR-3.

## 3. Play locally with the desktop frontend

```sh
uv run --extra play python play.py                  # start menu: AI Model, Baseline, Human vs Human
uv run --extra play python play.py --mode ai        # straight into a duel against the default AI rival (TR-3)
uv run --extra play python play.py --mode baseline  # the scripted Default baseline
```

`SM_RIVAL=tr2 uv run --extra play python play.py` selects the earlier TR-2 policy. The desktop menu
offers the three original modes only; the Tutorial, the AI picker and the Baseline picker are on the
online page and the hosted page (sections 4 and 5).

## 4. Play the full lobby: the local server

```sh
uv run --extra online python -m server --lan            # LAN play; prints the URLs to open
uv run --extra online python -m server --lan --host 127.0.0.1 --port 8765   # this machine only
uv run --extra online python -m server                  # public play via Cloudflare Tunnel (needs `cloudflared`)
```

Without `--lan` the server needs `cloudflared` (`brew install cloudflared`) and prints a public URL.
Open the printed `This machine:` URL in a browser. The lobby offers **Tutorial**, **Controls**,
**AI** (Aggressive, Average, Easy), **Baseline** (Default, Hunter, Skirmisher, Disarmer) and
**Human vs Human** (Create or Join with a room code). The page shows the build hash (`d97d98f3` for the `g5-final-v2` archive; `0378fa32` for `g5-final`). Details:
[`ONLINE_PLAY.md`](ONLINE_PLAY.md), [`GAME_MODES.md`](GAME_MODES.md). To stop the server press Ctrl-C.

## 5. Play in the browser only (no server)

**Deployed page:** <https://saadsatter.github.io/shadow_masque/>. It is rebuilt from development `main`
by `.github/workflows/pages.yml`. Its build hash was `0378fa32` on 2026-12-17 (`g5-final`, game code `851241a`). PR #108 (dev `main` `4d6b6ac`, merged
2026-12-18T00:27Z) is included in `g5-final-v2` (Saad, 2026-12-17, superseding option B); its game code is `f1f1adab`.
The deployed page reports `fc7b14e1`, while the archive and the steps below are built without the repository's online-server
setting and reproduce `d97d98f3`. The documented explanation for the difference is that setting; this was not independently
reproduced (no rebuild was run). Picks are addresses, for example
`?play=ai&choice=ai-aggressive`, `?play=baseline&choice=baseline-hunter`, `?play=tutorial`. The page
needs internet for the pinned Pyodide and Phaser files (CDN) and downloads the TR-4 weights
(about 2.8 MB) only if you pick Aggressive or Average.

**Local build of the same page:**

```sh
python3 tools/web/build.py                      # writes web/dist/ and prints every file's SHA-256
cd web/dist && python3 -m http.server 8000      # then open http://localhost:8000/
```

The page also needs the CDN files, so this needs internet. The `g5-final-v2` archive's `shadow-masque-web-d97d98f3.zip` (`g5-final`: `shadow-masque-web-0378fa32.zip`)
is the same `web/dist` folder, ready to serve (unzip, then `python3 -m http.server` inside it).

## 6. Replay a recorded duel

**An evaluation trace in the desktop viewer** (single-player situation S3, recorded 2026-10-26):

```sh
uv run --extra play python play.py --replay traces/eval/20261026T060347Z-baseline-S3-100.jsonl
```

This opens a window that plays the recorded inputs; close the window to stop. It was started headless
with `SDL_VIDEODRIVER=dummy` and ran without error for 90 seconds, so the open and replay path works; the
picture itself was not looked at.

**A recorded online duel, headless and exact.** The server keeps each duel's input trace (`traces/online/`).
One is committed as SPK-DEATH evidence:

```sh
uv run --extra online python - <<'PY'
import json
from server.trace import replay
trace = json.load(open("docs/final/orchestration/evidence/SPK-DEATH/duel-VEPF-001-seed0.json"))
print(replay(trace))
print("same again:", replay(trace) == replay(trace))
PY
```

Expected: outcome `won:A` after 87 frames, state hash `d7096984b2bd8339b7489710ae2b976ccff787e8838c6376ad83a6c8d0636f5c`, then `same again: True`.
The trace file is part of `851241a` (and so of the archive and official `game/`).

## 7. The tests, and the deterministic fallback

```sh
uv run --frozen --extra online --extra train --extra play pytest -q      # the full suite, about 15 minutes
```

The forced-failure demonstration (a controller that fails or answers late is replaced by a labelled
`WAIT`, `"source": "fallback"`, and play continues) runs in under a second:

```sh
uv run --frozen --extra online --extra train --extra play pytest -q \
  tests/test_versus_runner.py::test_slow_decision_on_injected_clock_is_a_labelled_timeout_fallback \
  tests/test_t22_server.py::test_the_default_budget_is_forty_milliseconds_and_a_slow_ai_seat_is_a_logged_fallback \
  tests/test_t22_modes.py::test_a_policy_error_is_a_labelled_fallback_too \
  tests/test_tr3_default.py::test_pygame_ai_seat_recovers_from_a_tr3_inference_error \
  tests/test_ai3_difficulty.py::test_a_failing_controller_is_a_labelled_fallback_not_a_replacement
```

Expected: `5 passed`. The taxonomy of what "fallback" means is in the table in the README.

## 8. Rebuild the release archive yourself

From a clone that contains the delivered commit:

```sh
python3 tools/release/build_archive.py --commit 851241a --out /path/to/new-empty-folder \
  [--official <official repo URL or checkout> [--allow-doc-drift]]
```

It writes the source archive, the web archive, `SHA256SUMS` and `release.json`, and (with
`--official`) compares the archive file by file with `game/` on official `main`. Two runs give the same hashes.

## What was and was not tested

| Step | Tested 2026-12-17 | How |
| --- | --- | --- |
| Archive checks (`shasum -c`) and unpack | yes | the archive built by the script |
| Section 2 duel replay | yes | from the unpacked archive: `won:A replay identical: True` |
| Section 4 server | yes | from the unpacked archive, `--lan --host 127.0.0.1`: printed the URLs, served the page, build `0378fa32`; the lobby was not clicked through |
| Section 5 local build | yes | `tools/web/build.py` from the unpacked archive, served with `http.server`, `index.html` 200, manifest build `0378fa32`; not opened in a browser (no Pyodide or CDN access was exercised) |
| Section 6 `play.py --replay` | partly | opened and ran 90 s with the dummy video driver, no error; not viewed |
| Section 6 headless replay | yes | the output quoted above |
| Section 7 fallback tests | yes | `5 passed` from the unpacked archive |
| Section 3 `play.py` interactive menu | no | needs a person at a display |
| Public tunnel (`cloudflared`) | no | not installed or run |
