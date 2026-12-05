"""QA (CI-T-c1): the portable canonical form absorbs ulp noise but keeps discrete fields exact."""
import numpy as np
from _m3_portable import canon, round_floats


def _ep(**o):
    d = {"actions": [1, 2, 3], "rewards": [0.0, 0.5, -1.0], "frames": 120,
         "features": np.arange(6, dtype=np.float32).reshape(2, 3),
         "logps": np.array([-0.5, -1.25], dtype=np.float64),
         "values": np.array([0.1, 0.2], dtype=np.float32),
         "params": {"w": np.array([0.3, -0.4])}}
    d.update(o)
    return d


def test_ulp_noise_in_network_floats_is_absorbed():
    a = _ep()
    b = _ep(logps=a["logps"] * (1 + 1e-15), values=a["values"] + np.float32(1e-9),
            params={"w": a["params"]["w"] + 1e-12})
    assert canon(a) == canon(b)


def test_signed_zero_folded():
    assert canon(_ep(logps=np.array([0.0, -0.0]))) == canon(_ep(logps=np.array([0.0, 0.0])))


def test_real_network_change_detected():
    a = _ep()
    assert canon(a) != canon(_ep(values=a["values"] + np.float32(1e-3)))
    assert canon(a) != canon(_ep(params={"w": a["params"]["w"] + 1e-4}))


def test_discrete_and_unrounded_floats_stay_bit_exact():
    a = _ep()
    assert canon(a) != canon(_ep(actions=[1, 2, 4]))
    assert canon(a) != canon(_ep(frames=121))
    assert canon(a) != canon(_ep(rewards=[0.0, 0.5, -1.0 + 1e-12]))
    f = a["features"].copy()
    f[0, 0] = np.nextafter(f[0, 0], np.float32(1))
    assert canon(a) != canon(_ep(features=f))


def test_round_floats_only_touches_floats():
    r = round_floats({"a": [1, 2.00000000001, "x", True], "b": {"c": 0.1234567891}})
    assert r == {"a": [1, 2.0, "x", True], "b": {"c": 0.123457}}
