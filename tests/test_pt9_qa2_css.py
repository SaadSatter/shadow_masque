"""PT-9-qa2: static guards for the #260 layout rules (QA). No browser."""
import re
from pathlib import Path

WEB = Path(__file__).resolve().parents[1] / "web"


def test_canvas_capped_to_viewport_not_clipped_and_not_shrunk_by_default():
    for name in ("index.html", "online.html"):
        css = (WEB / name).read_text()
        m = re.search(r"#stage canvas\s*\{([^}]*)\}", css)
        assert m, name
        body = m.group(1)
        assert "max-width: calc(100vw - 32px)" in body, name
        assert "height: auto" in body, name
        assert not re.search(r"(?<!max-)(?<!min-)width:\s*\d+px", body), name  # no fixed width


def test_help_table_cells_wrap_not_nowrap():
    for name in ("index.html", "online.html"):
        css = (WEB / name).read_text()
        assert "nowrap" not in css, name
        assert re.search(r"#help th, #help td\s*\{\s*overflow-wrap: anywhere", css), name
