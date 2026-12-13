import sys
sys.path.insert(0, '.')
from evaluation.spec import load_scenario_file, episode_factory
from pop.seats import WaitController
from pop.versus_runner import VersusLimits, VersusRunner
from agents.versus_baseline import make_baseline
from agents.weapon_baseline import make_weapon_baseline
fn, k, sid, seat, opp = sys.argv[1:6]
sc = load_scenario_file(f'evaluation/scenarios/{fn}.json')[k]
o = 'B' if seat == 'A' else 'A'
log = []
ctl = make_weapon_baseline()


def hook(f, v):
    ob = v.observe(seat)
    me = ob['me']
    if f % 60 == 0 or f < 40 and f % 6 == 0:
        log.append((f, me['row'], me['col'], me['facing'], me['armed'], me['posture'], me['hp'],
                    [(s['row'], s['col'], s['flying']) for s in ob['swords']],
                    [(x['kind'], x['row'], x['col'], x['posture'], x['armed']) for x in ob['figures']]))
r = VersusRunner(episode_factory(sc, sid), {seat: ctl, o: make_baseline() if opp == 'b4' else WaitController()},
                 limits=VersusLimits(max_frames=int(sys.argv[6])), threaded=False, on_frame=hook).run(0)
for l in log[:int(sys.argv[7])]:
    print(l)
print([(x['frame'], x['input']) for x in r['traces'][seat] if 'input' in x][:25])
