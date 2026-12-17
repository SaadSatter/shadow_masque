"""Build the hosted web page into web/dist/ (T14). Standard library only.

    python3 tools/web/build.py                 # writes web/dist/
    python3 tools/web/build.py --out /tmp/site
    cd web/dist && python3 -m http.server 8000 # then open http://localhost:8000

Writes:

* index.html  web/index.html with the pinned CDN URLs from web/versions.json
* online.html  the online page (T13): no Pyodide, served by `python -m server`
* main.js, keys.js, draw.js, ui.js, online.js  the pages' JavaScript (copied)
* game.zip    the Python the page runs in Pyodide: pop/ (all of it), the
              pygame-free render/ modules the draw list needs, web/bridge.py,
              and web/art.json (the art pack's measured sizes)
* art/        the generated art pack's images, the crimson rival's strips
              (render/webart.py crimson_pixel, as render/dungeon.py recolours
              at load time) and the spike states
* manifest.json  every file above with its SHA-256, the versions, the sheets and
              `build`, an 8-hex-digit hash of the file hashes (shown on the page,
              for the playtest log)

game.zip also holds agents/ (the scripted baseline rival and what it imports:
standard library only; the model providers are not shipped). It is public.

Reproducible: files are written in a fixed order, the zip has fixed
timestamps and permissions, and PNGs are encoded with fixed settings, so the
same inputs give byte-identical output. The hashes are printed.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import io
import json
import shutil
import sys
import zipfile
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agents import modes  # noqa: E402
from render import webart  # noqa: E402

WEB = ROOT / "web"
PACK = ROOT / "assets" / "generated"
DEFAULT_OUT = WEB / "dist"
# render/ modules the draw list imports (no pygame): checked by
# tests/test_web_build.py::test_the_archive_runs_on_its_own.
RENDER_MODULES = ("__init__.py", "anim.py", "genart.py", "versus_view.py", "draw_list.py",
                  "webart.py")
WEB_MODULES = ("__init__.py", "bridge.py", "spike_backed.py")
# The scripted rival the page plays against; stdlib only (tests/test_web_rival.py).
AGENT_MODULES = ("__init__.py", "baseline.py", "macros.py", "versus_baseline.py", "modes.py",
                 "disguise_baseline.py", "weapon_baseline.py", "spike_aware.py")
# T22, INT-I: the trained rival, stdlib inference and the TR-2 weights (policy.RIVAL_*; ppo-run-1 is not bundled). The page loads them through
# agents.modes / make_rl_rival, which refuses a file whose SHA-256 is not the pinned one.
RL_FILES = ("__init__.py", "encoder.py", "policy.py", "weights/ppo-scroll-run-3.json")
TR3_FILES = ("tr3.py",)
PAGE_FILES = ("main.js", "keys.js", "draw.js", "ui.js", "online.js", "lobby.js")
# WEB-PARITY: what the browser-only page needs for the online lobby's picks (AI picker, baseline styles,
# tutorial). Shipped by every build except `tr2`, whose archive stays as it was (it has no sm_playtest).
# The server's own modules are copied byte for byte under web/srv/ (the archive may hold no server/ path,
# tests/test_qa_T22_probes.py); web/browser_play.py runs them in the page.
PICKER_WEB = ("browser_play.py", "fallback_count.py")
PICKER_SERVER = ("__init__.py", "ai_trio.py", "baseline_trio.py", "match.py", "rival.py", "telemetry.py",
                 "trace.py", "tutorial.py", "tutorial_room.py")
PICKER_AGENTS = ("lunge_aware.py", "hold_aware.py", "protected_aware.py")
PICKER_ROOT = ("sm_playtest.py", "sm_tr4.py", "sm_tactics.py", "sm_pressure.py")
# Weights a pick loads, in the order the server loads them (server/ai_trio.py WEIGHTS).
PICKER_WEIGHTS = {
    "ai-aggressive": ("tr4-run-1.json", "tr4-pressure.json", "tr4-throw.json"),
    "ai-average": ("tr4-run-1.json", "tr4-melee.json", "tr4-throw.json"),
    "ai-easy": ("tr3-run-1.json",),
    "baseline-hunter": (), "baseline-skirmisher": (), "baseline-disarmer": (), "tutorial": (),
}
ZIP_TIME = (1980, 1, 1, 0, 0, 0)


def versions() -> dict:
    v = json.loads((WEB / "versions.json").read_text())
    if f"/v{v['pyodide']}/" not in v["pyodide_url"] or f"@{v['phaser']}/" not in v["phaser_url"]:
        raise SystemExit("web/versions.json: a URL does not match its pinned version")
    return v


def python_files(rival: str = "tr3") -> list[tuple[str, bytes]]:
    """`rival` "tr3" (the default, TR3-DEFAULT #306; P02-TR3-BUILD #300) swaps the TR-2 weights for TR-3's,
    adds agents/rl/tr3.py and sm_playtest.py and the `rival.json` marker it reads. "tr2" is the previous
    build, byte for byte: TR-2 weights, no sm_playtest.py, no marker."""
    files = [(f"pop/{p.name}", p.read_bytes()) for p in sorted((ROOT / "pop").glob("*.py"))]
    files += [(f"render/{n}", (ROOT / "render" / n).read_bytes()) for n in RENDER_MODULES]
    files += [(f"web/{n}", (WEB / n).read_bytes()) for n in WEB_MODULES]
    files += [(f"agents/{n}", (ROOT / "agents" / n).read_bytes()) for n in AGENT_MODULES]
    rl_files = RL_FILES
    if rival in ("tr3", "tr4", "tr4-tactics", "tr4-pressure"):
        rl_files = tuple(n for n in RL_FILES if not n.startswith("weights/")) + TR3_FILES
        files.append(("rival.json", json.dumps({"rival": rival}).encode()))
        weights = f"rival_weights/{'tr3' if rival == 'tr3' else 'tr4'}-run-1.json"
        files.append((weights, (ROOT / weights).read_bytes()))
        if rival != "tr3":
            files.append(("sm_tr4.py", (ROOT / "sm_tr4.py").read_bytes()))
        if rival in ("tr4-tactics", "tr4-pressure"):
            melee = "rival_weights/tr4-melee.json" if rival == "tr4-tactics" else "rival_weights/tr4-pressure.json"
            for name in ("sm_tactics.py", melee, "rival_weights/tr4-throw.json"):
                files.append((name, (ROOT / name).read_bytes()))
        if rival == "tr4-pressure":
            files.append(("sm_pressure.py", (ROOT / "sm_pressure.py").read_bytes()))
        files.append(("sm_playtest.py", (ROOT / "sm_playtest.py").read_bytes()))
    elif rival != "tr2":
        raise SystemExit(f"unknown rival {rival!r}: tr2, tr3, tr4, tr4-tactics or tr4-pressure")
    if rival != "tr2":
        files += [(f"web/{n}", (WEB / n).read_bytes()) for n in PICKER_WEB]
        files += [(f"web/srv/{n}", (ROOT / "server" / n).read_bytes()) for n in PICKER_SERVER]
        files += [(f"agents/{n}", (ROOT / "agents" / n).read_bytes()) for n in PICKER_AGENTS]
        files += [(n, (ROOT / n).read_bytes()) for n in PICKER_ROOT]
        seen: dict[str, bytes] = {}
        for n, d in files:                                   # a tr4 build already holds some of these
            seen[n] = d
        files = list(seen.items())
    files += [(f"agents/rl/{n}", (ROOT / "agents" / "rl" / n).read_bytes()) for n in rl_files]
    art = json.dumps(webart.art_meta(PACK), sort_keys=True, separators=(",", ":"))
    files.append(("web/art.json", art.encode()))
    return sorted(files)


def game_zip(files: list[tuple[str, bytes]]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, data in files:
            info = zipfile.ZipInfo(name, date_time=ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            info.create_system = 3
            z.writestr(info, data, compresslevel=9)
    return buf.getvalue()


def art_files() -> list[tuple[str, bytes]]:
    sprites = json.loads((PACK / "sprites.json").read_text())
    out = [("art/tiles.png", (PACK / "tiles" / "platform.png").read_bytes()),
           ("art/spikes.png", webart.spikes_sheet())]
    for name in ("pillar", "torch", "door"):
        out.append((f"art/props/{name}.png", (PACK / "props" / f"{name}.png").read_bytes()))
    for who, strips in sorted(sprites.items()):
        for strip, m in sorted(strips.items()):
            data = (PACK / m["file"]).read_bytes()
            out.append((f"art/{who}/{strip}.png", data))
            if who == "rival":
                out.append((f"art/rival_crimson/{strip}.png", webart.crimson_png(data)))
    return sorted(out)


def online_room_url(origin: str) -> str:
    """The authoritative lobby's HTTPS origin, supplied by the Pages build."""
    if not origin:
        return ""
    url = urlsplit(origin)
    if (url.scheme != "https" or not url.hostname or url.username is not None
            or url.path not in ("", "/") or url.query or url.fragment
            or any(c.isspace() or c == "\\" for c in origin)):
        raise ValueError("online origin must be an HTTPS origin without a path or credentials")
    return f"https://{url.netloc}/?mode=human"


def page(v: dict, name: str = "index.html", room_url: str = "") -> bytes:
    src = (WEB / name).read_text()
    rendered = (src.replace("{{PYODIDE_URL}}", v["pyodide_url"])
                .replace("{{PHASER_URL}}", v["phaser_url"])
                .replace("{{ONLINE_ROOM_URL}}", html.escape(room_url, quote=True)))
    if "{{" in rendered:
        raise SystemExit(f"web/{name}: unknown placeholder left")
    return rendered.encode()


def lazy_files(archive_names: set[str], rival: str) -> tuple[dict[str, list[str]], list[str]]:
    """(picker, lazy): for each pick the weights files it loads, and the ones the archive does not
    hold (written beside the page and fetched only when picked)."""
    if rival == "tr2":
        return {}, []
    picker = {c: [f"rival_weights/{n}" for n in names] for c, names in PICKER_WEIGHTS.items()}
    lazy = sorted({n for names in picker.values() for n in names if n not in archive_names})
    return picker, lazy


def build_hash(file_hashes: dict[str, str]) -> str:
    """Short id of a build: the first 8 hex digits of the hash of every file's hash."""
    text = "".join(f"{h}  {n}\n" for n, h in sorted(file_hashes.items()))
    return hashlib.sha256(text.encode()).hexdigest()[:8]


def build(out: Path = DEFAULT_OUT, rival: str | None = None, *, online_origin: str = "") -> dict:
    """`rival` None follows `SM_RIVAL` (so the online server's page bundles the rival its rooms use)."""
    import os
    rival = rival or os.environ.get("SM_RIVAL") or "tr3"
    room_url = online_room_url(online_origin)
    out = Path(out)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    v = versions()
    files: list[tuple[str, bytes]] = [("index.html", page(v, room_url=room_url)),
                                      ("online.html", page(v, "online.html"))]
    files += [(n, (WEB / n).read_bytes()) for n in PAGE_FILES]
    pyfiles = python_files(rival)
    files.append(("game.zip", game_zip(pyfiles)))
    picker, lazy = lazy_files({n for n, _ in pyfiles}, rival)
    files += [(n, (ROOT / n).read_bytes()) for n in lazy]       # WEB-PARITY: fetched only when picked
    files += art_files()
    for name, data in files:
        p = out / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    import sm_playtest
    if rival in ("tr3", "tr4", "tr4-tactics", "tr4-pressure"):                              # check the pin the page will load
        from agents.rl.policy import WeightsError
        path, expected = ((sm_playtest.TR4_WEIGHTS, sm_playtest.TR4_SHA256) if rival != "tr3"
                          else (sm_playtest.TR3_WEIGHTS, sm_playtest.TR3_SHA256))
        weights_sha = hashlib.sha256(path.read_bytes()).hexdigest()
        if weights_sha != expected:
            raise WeightsError(f"{rival.upper()} weights hash mismatch: file {weights_sha}, expected {expected}")
    else:
        # An imported game may already have selected a different rival.
        # Check the TR-2 weights that this build actually bundles.
        from agents.rl import policy
        flipped = policy.RIVAL_SHA256 in (sm_playtest.TR3_SHA256, sm_playtest.TR4_SHA256)
        saved = (policy.RIVAL_WEIGHTS, policy.RIVAL_SHA256)
        if flipped:
            policy.RIVAL_WEIGHTS, policy.RIVAL_SHA256 = sm_playtest.TR2_WEIGHTS, sm_playtest.TR2_SHA256
        try:
            weights_sha = modes.verify_shipped()   # refuses to build around a wrong file
        finally:
            policy.RIVAL_WEIGHTS, policy.RIVAL_SHA256 = saved
    if rival in ("tr4-tactics", "tr4-pressure"):
        from sm_tactics import load_actor

        melee_path, melee_sha = (
            (sm_playtest.TR4_MELEE_WEIGHTS, sm_playtest.TR4_MELEE_SHA256) if rival == "tr4-tactics"
            else (sm_playtest.TR4_PRESSURE_WEIGHTS, sm_playtest.TR4_PRESSURE_SHA256)
        )
        load_actor(melee_path, melee_sha)
        load_actor(sm_playtest.TR4_THROW_WEIGHTS, sm_playtest.TR4_THROW_SHA256)
    sheets = sorted(n[len("art/"):-len(".png")] for n, _ in files if n.startswith("art/"))
    hashes = {n: hashlib.sha256(d).hexdigest() for n, d in sorted(files)}
    manifest = {
        "build": build_hash(hashes),
        "files": hashes,
        "versions": v,
        "sheets": sheets,
        "modes": modes.manifest_modes(),           # the one mode list both pages read (T22)
        "weights_sha256": weights_sha,
        "picker": picker,                          # WEB-PARITY: pick id -> the weights files it loads
        "lazy_files": lazy,                        # the subset that is not in game.zip
    }
    if lazy:
        import sm_playtest as _pin
        pins = {"rival_weights/" + p.name: sha for p, sha in (
            (_pin.TR3_WEIGHTS, _pin.TR3_SHA256), (_pin.TR4_WEIGHTS, _pin.TR4_SHA256),
            (_pin.TR4_MELEE_WEIGHTS, _pin.TR4_MELEE_SHA256), (_pin.TR4_PRESSURE_WEIGHTS, _pin.TR4_PRESSURE_SHA256),
            (_pin.TR4_THROW_WEIGHTS, _pin.TR4_THROW_SHA256))}
        for n in lazy:
            if hashes[n] != pins[n]:               # refuse to build around a wrong file
                raise SystemExit(f"{n}: SHA-256 {hashes[n]} is not the pinned {pins[n]}")
    if rival in ("tr4-tactics", "tr4-pressure"):
        manifest["melee_weights_sha256"] = melee_sha
        manifest["throw_weights_sha256"] = sm_playtest.TR4_THROW_SHA256
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")
    return manifest


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--rival", choices=("tr2", "tr3", "tr4", "tr4-tactics", "tr4-pressure"), default="tr3",
                    help="the AI rival bundled in game.zip (default tr3, decision #306; tr2 is the previous rival)")
    ap.add_argument("--online-origin", default="", help="HTTPS origin of the multiplayer server")
    args = ap.parse_args(argv)
    m = build(args.out, args.rival, online_origin=args.online_origin)
    for name, digest in m["files"].items():
        print(f"{digest}  {name}")
    whole = hashlib.sha256((args.out / "manifest.json").read_bytes()).hexdigest()
    print(f"{whole}  manifest.json")
    print(f"built {len(m['files'])} files into {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
