"""Read-only re-play of the matched greedy games with an extra probe: first decision at which the seat's own
observation holds a figure of kind 'guard'. Verifies each game against the stored row (state_hash, first_sight)."""
import json, sys, time, warnings
sys.path.insert(0, '/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-run-88e9978')
warnings.simplefilter("ignore")
from evaluation import tr2_eval as T
from agents.rl.policy import PolicyMacro

R = '/Users/saadsatter/Classes/AI_Pract_Building_Games/'
CK = {
    'TR1': (R + 'sm-run-03ead03/tools/rl/logs/scroll-run-2/weights.json', 'a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45'),
    'TR2': (R + 'sm-run-88e9978/tools/rl/logs/scroll-run-3/weights.json', '254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab'),
}
LOG = []


class GProbe(T._Probe):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.first_guard = None
        LOG.append(self)

    def choose(self, obs, legal, status):
        if self.first_guard is None and any(f["kind"] == "guard" for f in obs["figures"]):
            self.first_guard = self.clock["f"]
        return super().choose(obs, legal, status)


T._Probe = GProbe
stored = {}
for nm, d in (('TR1', 'tr1'), ('TR2', 'tr2')):
    for b in ('greedy-wait', 'greedy-b4', 'greedy-lurk'):
        for l in open(R + f'sm-xp-runs/TR2-cmp/{d}/{b}.jsonl'):
            r = json.loads(l)
            stored[(nm, r['gid'])] = r
out = []
t0 = time.time()
for nm, (path, sha) in CK.items():
    net, sha = T.load_checkpoint(path, sha)
    for b in sys.argv[1:]:
        for g in T.plan_block(b):
            LOG.clear()
            row = T.play_game(g, net, sha)
            st = stored[(nm, g.gid)]
            ok = row['state_hash'] == st['state_hash'] and row['first_sight'] == st['first_sight'] and row['result'] == st['result']
            out.append({'ck': nm, 'block': b, 'gid': g.gid, 'start': g.cond.start, 'set': g.cond.set, 'seat': g.cond.seat,
                        'result': row['result'], 'first_sight': row['first_sight'], 'first_guard': LOG[-1].first_guard,
                        'verified': ok})
    print(nm, 'done', round(time.time() - t0, 1), 's', flush=True)
json.dump(out, open(R + 'princeofpersia_reconstruction/.claude/worktrees/agent-ab7a9ee30928007f8/docs/final/orchestration/reports/tr2r/guard_probe.json', 'w'))
print('elapsed', round(time.time() - t0, 1), 'all verified', all(o['verified'] for o in out), len(out))
