"""CLI defaults without starting a server or contacting Cloudflare."""
import pytest

from server import __main__ as launcher


@pytest.mark.parametrize("flags, host, lan", [
    ([], "127.0.0.1", False),
    (["--lan"], "0.0.0.0", True),
    (["--host", "127.0.0.2"], "127.0.0.2", False),
])
def test_online_launcher_defaults(monkeypatch, flags, host, lan):
    from agents import modes
    seen = []
    monkeypatch.setattr(launcher.shutil, "which", lambda _: "/bin/cloudflared")
    monkeypatch.setattr(modes, "verify_shipped", lambda: None)
    monkeypatch.setattr(launcher, "serve_forever", lambda args: args)
    monkeypatch.setattr(launcher.asyncio, "run", seen.append)
    assert launcher.main(flags) == 0
    assert seen[0].host == host
    assert seen[0].lan is lan


def test_online_launcher_missing_cloudflared(monkeypatch, capsys):
    monkeypatch.setattr(launcher.shutil, "which", lambda _: None)
    with pytest.raises(SystemExit) as exc:
        launcher.main([])
    assert exc.value.code == 2
    assert "brew install cloudflared" in capsys.readouterr().err


def test_lan_does_not_require_cloudflared(monkeypatch):
    from agents import modes
    monkeypatch.setattr(launcher.shutil, "which", lambda _: None)
    monkeypatch.setattr(modes, "verify_shipped", lambda: None)
    monkeypatch.setattr(launcher, "serve_forever", lambda args: args)
    monkeypatch.setattr(launcher.asyncio, "run", lambda args: None)
    assert launcher.main(["--lan"]) == 0
