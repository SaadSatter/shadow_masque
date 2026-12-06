"""QA re-check of E1-AMD-r2 c1: the exemption read is byte-exact (synthetic repos only)."""
import pytest

from tests.test_e1_amd_r2_qa import _g, led  # noqa: F401  (led is a fixture)
from tests.test_e1_i_docs import frozen_commit_exempt


@pytest.mark.parametrize("fmt,ok", [
    ("{c}\n", True), ("{c}", True), ("{c}\n\n", False), ("{c}\r\n", False), ("{c}\r", False),
    ("{C}\n", False), ("\n{c}\n", False), ("{c}\x00\n", False), ("{c}\n# x\n", False)])
def test_exemption_is_byte_exact(led, fmt, ok):
    tmp, p, seal = led
    p.write_text("x\n")
    _g(tmp, "commit", "-qam", "child")
    child = _g(tmp, "rev-parse", "HEAD")
    (tmp / "H7.frozen_commit").write_bytes(fmt.replace("{C}", child.upper()).replace("{c}", child).encode())
    _g(tmp, "add", "H7.frozen_commit")
    _g(tmp, "commit", "-qm", "f")
    assert frozen_commit_exempt(tmp, seal, "HEAD", "H7.frozen_commit") is ok
