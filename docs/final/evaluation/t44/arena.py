import sys, random
sys.path.insert(0, '.')
from pop import versus
from pop.versus import arena_episode
from pop.seats import WaitController
from pop.versus_runner import VersusLimits, VersusRunner
from agents.versus_baseline import make_baseline
from agents.weapon_baseline import make_weapon_baseline
from agents.disguise_baseline import make_disguise_baseline
from evaluation.spec import load_scenario_file, episode_factory

calls = {'n': 0}
orig = versus.Duel.drop_sword


def counting(self, r, behind):
    calls['n'] += 1
    return orig(self, r, behind)


versus.Duel.drop_sword = counting


class RandomCtl:
    """Seeded-random legal-input controller (uses its own Random, not the engine's)."""
    kind = 'scripted'
    name = 'rand'

    def __init__(self, s):
        self.r = random.Random(s)

    def decide(self, obs, legal):
        return self.r.choice(sorted(legal))

    def reset(self):
        pass


def go(mk, seed, epf=None):
    calls['n'] = 0
    ep = epf or (lambda: arena_episode(seed))
    r = VersusRunner(ep, {'A': mk[0](), 'B': mk[1]()}, limits=VersusLimits(max_frames=3600), threaded=False).run(seed)
    return r['final_snapshot_sha256'][:10], r['outcome']['reason'], calls['n']


pairs = {'b4/b4': (make_baseline, make_baseline), 'weap/b4': (make_weapon_baseline, make_baseline),
         'weap/weap': (make_weapon_baseline, make_weapon_baseline), 'disg/b4': (make_disguise_baseline, make_baseline),
         'wait/wait': (WaitController, WaitController)}
for n, mk in pairs.items():
    out = [go(mk, s) for s in range(6)]
    print('arena', n, 'distinct hashes', len({o[0] for o in out}), out[0], 'drops', [o[2] for o in out])
# does the snapshot even carry the seed? random controllers with the same controller seed across engine seeds
out = [go((lambda: RandomCtl(7), lambda: RandomCtl(8)), s) for s in range(6)]
print('arena rand(7)/rand(8) fixed ctrl seeds, engine seeds 0-5: distinct', len({o[0] for o in out}), out)
# a start where a sword is knocked away: engine seed should matter via R-V07
sc = load_scenario_file('evaluation/scenarios/tuning.json')['F5']
for sid in ['F5-c', 'F5-a']:
    out = [go((make_baseline, make_baseline), s, episode_factory(sc, sid)) for s in range(8)]
    print('scenario', sid, 'b4/b4 distinct', len({o[0] for o in out}), [o[2] for o in out])
sc = load_scenario_file('evaluation/scenarios/validation_b.json')['V7']
for sid in ['V7-4', 'V7-5']:
    out = [go((make_weapon_baseline, make_baseline), s, episode_factory(sc, sid)) for s in range(8)]
    print('scenario', sid, 'weap/b4 distinct', len({o[0] for o in out}), [o[2] for o in out])
