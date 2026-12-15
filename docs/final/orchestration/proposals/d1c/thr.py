"""Scratch: log the situation at each THROW of a controller (default baseline-weapon) and the
fate of the next 240 frames. Usage: thr.py file start seat opp(b4|standin) [ctrl]"""
import sys
sys.path.insert(0, '.')
from evaluation.spec import load_scenario_file, episode_factory
from evaluation.controllers import DecoyController
from pop.seats import WaitController
from pop.versus_runner import VersusLimits, VersusRunner
from agents.versus_baseline import make_baseline
from agents.weapon_baseline import make_weapon_baseline


def find(fn, sid):
    for s in load_scenario_file(f'evaluation/scenarios/{fn}.json').values():
        for st in s.starts:
            if st.id == sid:
                return s, st


def run(fn, sid, seat, opp, ctrl=None, quiet=False):
    sc, st = find(fn, sid)
    o = 'B' if seat == 'A' else 'A'
    if opp == 'b4':
        oc = make_baseline()
    else:
        oc = {'wait': WaitController, 'decoy': DecoyController, None: WaitController}[st.other_controller]()
    ev = []
    state = {'last': None}

    def hook(f, v):
        me = v.observe(seat)['me']
        ot = v.observe(o)
        om = ot['me']
        if state['last'] is not None and state['last']['armed'] and not me['armed'] and me['posture'] == 'standing':
            ev.append((f, 'lost-sword', dict(me=(me['row'], me['col'], me['hp']), rival=(om['row'], om['col'], om['hp'], om['armed'], om['posture'], om['stance'], om['facing']))))
        state['last'] = me
    r = VersusRunner(episode_factory(sc, sid), {seat: (ctrl or make_weapon_baseline)(), o: oc},
                     limits=VersusLimits(max_frames=sc.duration_frames), threaded=False, on_frame=hook).run(0)
    tr = [(x['frame'], x['input']) for x in r['traces'][seat] if 'input' in x]
    th = [f for f, x in tr if x == 'THROW']
    return r['outcome']['reason'], th, ev


if __name__ == '__main__':
    fn, sid, seat, opp = sys.argv[1:5]
    print(run(fn, sid, seat, opp))
