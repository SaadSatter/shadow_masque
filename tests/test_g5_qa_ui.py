"""G5-QA-UI (new check, 2026-12-17): static guards for the Controls panel (#87) and end screen (#99).

These read the shipped web sources. The browser behaviour is in tests/g5_qa_ui_browser.cjs.
"""
import re
import shutil
import subprocess
from pathlib import Path

import pytest

WEB = Path(__file__).resolve().parent.parent / "web"


def _read(name):
    return (WEB / name).read_text()


def test_controls_panel_is_on_the_hosted_page_and_the_server_lobby():
    for page in ("index.html", "online.html"):
        html = _read(page)
        assert 'id="controls-button"' in html and 'id="controls-panel"' in html, page
        assert 'id="controls-close"' in html and 'id="controls-content"' in html, page
        assert "keys.js" in html, page
    # both fill the panel from the one CONTROLS table
    assert "SMKeys.helpHtml(true)" in _read("lobby.js")
    assert "SMKeys.helpHtml(true)" in _read("online.js")


def test_controls_panel_renders_every_controls_row():
    node = shutil.which("node")
    if node is None:
        pytest.skip("node not available")
    script = (
        "global.window=global;const K=require(process.argv[1]);"
        "const html=K.helpHtml(true);let miss=[];"
        "K.HELP.controls.forEach(r=>{if(!html.includes(r.name.replace(/&/g,'&amp;')))miss.push(r.name)});"
        "if(!K.HELP.controls.length)miss.push('EMPTY');console.log(JSON.stringify(miss));"
    )
    out = subprocess.run([node, "-e", script, str(WEB / "keys.js")], capture_output=True, text=True, timeout=60)
    assert out.returncode == 0, out.stderr
    assert out.stdout.strip() == "[]", out.stdout


def test_end_screen_titles_and_rematch_and_main_menu_are_wired_on_both_pages():
    ui = _read("ui.js")
    for title in ("You Won", "You Lost", "Draw", "Game Over"):
        assert f'"{title}"' in ui
    assert '"Main menu"' in ui and '"Rematch"' in ui
    # the hosted page and the online page each pass a Main menu callback and a rematch callback
    for page in ("main.js", "online.js"):
        src = _read(page)
        assert "SMUi.createRematch" in src, page
        assert "SMUi.rematchView(" in src, page
        assert "window.location.pathname" in src, page
    assert "game.rematch()" in _read("main.js")
    assert 'type: "rematch"' in _read("online.js")
    # the popup only shows for a terminal outcome
    assert re.search(r'outcome\.status !== "terminal"', ui)
