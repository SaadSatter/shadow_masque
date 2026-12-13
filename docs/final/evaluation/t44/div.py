import sys, json, hashlib, time
sys.path.insert(0, '.')
from evaluation.spec import load_scenario_file, episode_factory
from evaluation.controllers import DecoyController
from pop.seats import WaitController
from pop.versus_runner import VersusLimits, VersusRunner
from agents.versus_baseline import make_baseline
from agents.disguise_baseline import make_disguise_baseline
from agents.weapon_baseline import make_weapon_baseline

CT = {'b4': make_baseline, 'disg': make_disguise_baseline, 'weap': make_weapon_baseline}


def other_for(k):
    return {'wait': WaitController, 'decoy': DecoyController, None: WaitController}[k]()


def run(fac, sc, sid, seat, opp):
    o = 'B' if seat == 'A' else 'A'
    ctrls = {seat: fac(), o: opp}
    m = {'armed': 0}
    last = {}

    def hook(f, v):
        ob = v.observe(seat)
        m['armed'] += bool(ob['me']['armed'])
        last['me'] = ob['me']['hp']
        last['o'] = v.observe(o)['me']['hp']
    r = VersusRunner(episode_factory(sc, sid), ctrls, limits=VersusLimits(max_frames=sc.duration_frames),
                     threaded=False, on_frame=hook).run(0)
    tr = [(x['frame'], x['input']) for x in r['traces'][seat] if 'input' in x]
    c = lambda a: sum(1 for _, x in tr if x == a)
    return dict(out=r['outcome']['reason'], armed=m['armed'], throw=c('THROW'), down=c('DOWN'),
                sweep=c('SWEEP'), lunge=c('LUNGE'), draw=c('DRAW'),
                first_draw=next((f for f, x in tr if x == 'DRAW'), None),
                hp_me=last.get('me'), hp_o=last.get('o'),
                tsha=hashlib.sha256(json.dumps(tr).encode()).hexdigest()[:12],
                fsha=r['final_snapshot_sha256'][:12], n=len(tr))


rows = []
t = time.time()
for fn in ['tuning', 'tuning_ledge', 'validation_b']:
    scs = load_scenario_file(f'evaluation/scenarios/{fn}.json')
    for k, sc in scs.items():
        for st in sc.starts:
            seats = [st.subject] if fn != 'validation_b' else ['A', 'B']
            for seat in seats:
                for oppn in ['standin', 'b4']:
                    for cn, fac in CT.items():
                        opp = other_for(st.other_controller) if oppn == 'standin' else make_baseline()
                        r = run(fac, sc, st.id, seat, opp)
                        r.update(file=fn, scn=k, start=st.id, seat=seat, opp=oppn, ctrl=cn)
                        rows.append(r)
    print(fn, time.time() - t, flush=True)
json.dump(rows, open(sys.argv[1], 'w'))
