"""QA probes for CF-c1: the cloudflared guard is not bypassable by other argv shapes, and the
tunnel exit/shutdown paths work against a fake process (no network, no real cloudflared)."""
import ast
import asyncio
import re
from pathlib import Path
from types import SimpleNamespace

import pytest

TESTS = Path(__file__).resolve().parent
SELF = Path(__file__).name


def _argvs():
    """Every list literal in a test file that names the server module (any argv shape)."""
    for f in sorted(TESTS.glob("*.py")):
        if f.name in (SELF, "test_no_cloudflared_in_suite.py"):
            continue
        tree = ast.parse(f.read_text())
        for n in ast.walk(tree):
            if isinstance(n, (ast.List, ast.Tuple)):
                strs = [e.value for e in n.elts if isinstance(e, ast.Constant) and isinstance(e.value, str)]
                launch = any(a == "-m" and b in ("server", "server.__main__")
                             for a, b in zip(strs, strs[1:]))
                if launch or any(s in ("server.__main__", "-mserver") or re.fullmatch(r"-m\s*server", s)
                                 for s in strs):
                    yield f.name, n.lineno, strs


def test_every_argv_naming_the_server_module_passes_lan_ast_scan():
    bad = [(f, ln) for f, ln, strs in _argvs() if "--lan" not in strs]
    assert not bad, bad


def test_no_test_shells_out_to_the_server_or_cloudflared_by_string():
    pat = re.compile(r"(-m\s+server|cloudflared tunnel|runpy|os\.system|shell=True)")
    hits = []
    for f in sorted(TESTS.glob("*.py")):
        if f.name in (SELF, "test_no_cloudflared_in_suite.py"):
            continue
        for i, line in enumerate(f.read_text().splitlines(), 1):
            if pat.search(line) and not line.lstrip().startswith(("#", '"""')):
                hits.append(f"{f.name}:{i}: {line.strip()[:80]}")
    # docstring mentions are fine; any real launch shows as a call line
    assert not [h for h in hits if "subprocess" in h or "os.system" in h or "shell=True" in h], hits


websockets = pytest.importorskip("websockets")


class FakeProc:
    def __init__(self, exit_now=False, stubborn=False):
        self.returncode = 0 if False else None
        self.terminated = self.killed = False
        self._ev = asyncio.Event()
        self.stubborn = stubborn
        if exit_now:
            self._ev.set()

    async def wait(self):
        await self._ev.wait()
        self.returncode = 0
        return 0

    def terminate(self):
        self.terminated = True
        if not self.stubborn:
            self._ev.set()

    def kill(self):
        self.killed = True
        self._ev.set()


def _run(monkeypatch, proc, ticks, host="127.0.0.1"):
    from server import __main__ as m
    import server.app as app
    calls = []
    closed = []

    class FakeServer:
        def __init__(self, match, site_dir=None, match_factory=None): pass
        async def start(self, host, port):
            return SimpleNamespace(sockets=[SimpleNamespace(getsockname=lambda: ("x", 4321))],
                                   close=lambda: closed.append(1),
                                   wait_closed=lambda: asyncio.sleep(0))
        async def run_ticks(self): await ticks()

    async def fake_exec(*argv, **kw):
        calls.append(argv)
        return proc

    monkeypatch.setattr(app, "OnlineServer", FakeServer)
    monkeypatch.setattr(m.asyncio, "create_subprocess_exec", fake_exec)
    ns = SimpleNamespace(trace_dir=None, rival="none", seed=0, neutral=False, playtest=False,
                         telemetry_dir="x", host=host, port=0, lan=False)
    return m, ns, calls, closed


def test_tunnel_is_terminated_when_serving_is_cancelled(monkeypatch):
    proc = FakeProc()

    async def ticks(): raise asyncio.CancelledError

    m, ns, calls, closed = _run(monkeypatch, proc, ticks, host="0.0.0.0")
    with pytest.raises(asyncio.CancelledError):
        asyncio.run(m.serve_forever(ns))
    assert calls == [("cloudflared", "tunnel", "--url", "http://127.0.0.1:4321")]  # 0.0.0.0 -> loopback origin
    assert proc.terminated and closed


def test_tunnel_dying_raises_and_closes_server(monkeypatch):
    proc = FakeProc(exit_now=True)

    async def ticks(): await asyncio.sleep(30)

    m, ns, calls, closed = _run(monkeypatch, proc, ticks)
    with pytest.raises(RuntimeError, match="Cloudflare Tunnel stopped"):
        asyncio.run(asyncio.wait_for(m.serve_forever(ns), 10))
    assert closed and not proc.terminated  # already exited: no terminate of a dead process


def test_stubborn_tunnel_is_killed_after_timeout(monkeypatch):
    proc = FakeProc(stubborn=True)

    async def ticks(): raise asyncio.CancelledError

    m, ns, calls, closed = _run(monkeypatch, proc, ticks)
    real = asyncio.wait_for

    async def fast(aw, timeout):
        return await real(aw, 0.05)

    monkeypatch.setattr(m.asyncio, "wait_for", fast)
    with pytest.raises(asyncio.CancelledError):
        asyncio.run(m.serve_forever(ns))
    assert proc.terminated and proc.killed and closed


def test_ipv6_origin_is_bracketed(monkeypatch):
    proc = FakeProc()

    async def ticks(): raise asyncio.CancelledError

    m, ns, calls, closed = _run(monkeypatch, proc, ticks, host="::1")
    with pytest.raises(asyncio.CancelledError):
        asyncio.run(m.serve_forever(ns))
    assert calls[0][-1] == "http://[::1]:4321"
