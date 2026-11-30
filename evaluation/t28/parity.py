import sys
sys.path.insert(0, "tests")
import numpy as np
import test_rl_policy as T
from agents.rl.policy import load_net
from agents.rl.encoder import Encoder
from tools.rl import ppo

# the test's own fixture body, called directly
import inspect
fx = [v for k, v in vars(T).items() if k == "weights"][0]
import pathlib, tempfile
params, path, sha = fx.__wrapped__(pathlib.Path(tempfile.mkdtemp()))
net = load_net(path, sha)
worst, n = 0.0, 0
for duel in T._record_duels():
    enc = Encoder()
    for obs, legal in duel:
        x = enc.encode(obs, legal)
        want = ppo.actor_logits(params, np.array([x]))[0]
        got = net.logits(x)
        worst = max(worst, float(np.max(np.abs(want - np.array(got)))))
        n += 1
print("n", n, "worst", worst)
