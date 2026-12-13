"""Probe 4: first divergence of hist vs spk1 inputs; was a spike-step/climb candidate the first differing choice?"""
from __future__ import annotations

from agents import spike_aware
from tests.lurk_spk1_qa_survey import run_one
from tests.test_t44c1_qa import _all_starts

CASES = (("tuning", "B2-c", "A"), ("tuning", "B2-c-B", "B"), ("tuning_ledge", "B2Lb", "A"),
         ("tuning", "I3-b", "A"), ("validation_b", "V7-8", "A"))

if __name__ == "__main__":
    n = {}
    orig = spike_aware.SpikeAwareFieldView._enter

    def spy(self, r, c, facing, how):
        res = orig(self, r, c, facing, how)
        if res[0] == "dead" and self.tile(r, c) == "^" and how in ("step", "climb"):
            n["hit"] = n.get("hit", 0) + 1
        return res
    spike_aware.SpikeAwareFieldView._enter = spy
    for fn, sid, seat in CASES:
        scn = next(k for f, k, i in _all_starts() if (f, i) == (fn, sid))
        n.clear()
        h = run_one(fn, scn, sid, seat, "b4s1", "hist")
        s = run_one(fn, scn, sid, seat, "b4s1", "spk1")
        div = next((i for i, (a, b) in enumerate(zip(h["inputs"], s["inputs"])) if a != b), None)
        print(sid, seat, "first diff idx", div, h["inputs"][div] if div is not None else None,
              s["inputs"][div] if div is not None else None, "spk1 step/climb-onto-spike rejections", n.get("hit", 0))
