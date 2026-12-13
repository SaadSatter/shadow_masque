"""PT-DK-qa5: play.py's form (latch.apply, then air_attack on the original act
unless suppressed) equals KickLatch.apply for every combination."""
import itertools

from web.bridge import KickLatch, air_attack

ACTS = [None, "LUNGE", "THROW", "SWEEP", "KICK", "TAKE", "DRAW", "JUMP", "WAIT"]


def test_play_py_form_equals_apply():
    for act, kick_legal, attack_held, pre in itertools.product(
            ACTS, (False, True), (False, True), (False, True)):
        legal = ["KICK", "WAIT"] if kick_legal else ["WAIT"]
        held = {"attack"} if attack_held else set()
        a, b = KickLatch(), KickLatch()
        if pre:
            a.kicked.add(0)
            b.kicked.add(0)
        ref = a.apply(0, act, legal, held)
        latched = b.apply(0, act, legal, held)
        got = air_attack(act, legal) if latched is not None else None
        assert got == ref, (act, kick_legal, attack_held, pre)
        assert a.kicked == b.kicked
