"""Guard (CF-c1): no test may launch `python -m server` without --lan, because the default
launcher starts a public cloudflared tunnel and tests must never use the network."""
import re
from pathlib import Path

TESTS = Path(__file__).resolve().parent


def test_every_subprocess_launch_of_the_server_passes_lan():
    bad = []
    for f in sorted(TESTS.glob("test_*.py")):
        if f.name == Path(__file__).name:
            continue
        text = f.read_text()
        for m in re.finditer(r'"-m",\s*"server"', text):
            call = text[m.start(): text.find("]", m.start())]
            if '"--lan"' not in call:
                bad.append(f"{f.name}:{text.count(chr(10), 0, m.start()) + 1}")
    assert not bad, f"server launched without --lan (would exec cloudflared): {bad}"


def test_the_guard_sees_the_known_launch_site():
    text = (TESTS / "test_gate_t13_qa_online.py").read_text()
    assert re.search(r'"-m",\s*"server"', text)
