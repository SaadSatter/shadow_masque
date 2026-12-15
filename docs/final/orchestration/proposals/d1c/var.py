"""Scratch (not production): throw-rule variants for baseline-weapon, run on the 94 dev
conditions (tuning, tuning_ledge, validation_b; seed 0). Never touches heldout/H7.
Usage: var.py out.json   (runs all variants, weapon controller only; baseline-4 comes from rows_c1.json)"""
import sys, json, hashlib
sys.path.insert(0, '.')
from evaluation.spec import load_scenario_file, episode_factory
from evaluation.controllers import DecoyController
from pop.seats import WaitController
from pop.versus_runner import VersusLimits, VersusRunner
from agents.versus_baseline import make_baseline
from agents import weapon_baseline as wb
from agents.macros import MacroController, _facing


class Var(wb.WeaponExecutor):
    # rule parameters, set per variant
    min_hp = 2            # own hearts needed to throw (current: THROW_HP = 2)
    allow_unarmed = True  # throw at an unarmed target
    tmin, tmax = 3, 6
    need_clear_behind = 0  # extra free cells behind the target (beyond _recoverable's one)
    no_other_armed = False  # no other armed standing figure in view
    need_back = False       # target must have its back turned or not face me

    def _can_throw(self, ctx, t, dist, same_row):
        me = ctx.me
        if me["hp"] < self.min_hp:
            return False
        if not self.allow_unarmed and not t["armed"]:
            return False
        if not self.tmin <= dist <= self.tmax:
            return False
        if self.no_other_armed and any(f is not t and f["armed"] and f["posture"] == "standing"
                                       for f in ctx.figures):
            return False
        want = +1 if t["col"] > me["col"] else -1
        if self.need_back and _facing(t["facing"]) == -want:
            return False
        saved = wb.THROW_MIN, wb.THROW_MAX, wb.THROW_HP
        wb.THROW_MIN, wb.THROW_MAX, wb.THROW_HP = self.tmin, self.tmax, 0
        try:
            ok = super()._can_throw(ctx, t, dist, same_row)
        finally:
            wb.THROW_MIN, wb.THROW_MAX, wb.THROW_HP = saved
        return ok


def make(**kw):
    cls = type('V', (Var,), kw)

    def f():
        c = MacroController(wb.WeaponBaseline(6), name='baseline-weapon', kind='scripted', decision_every=6)
        c.executor = cls(6)
        return c
    return f


VARIANTS = {
    'V0-current': {},
    'V1-fullhp': dict(min_hp=3),
    'V2-armed-only': dict(allow_unarmed=False),
    'V3-range5-6': dict(tmin=5),
    'V4-no-other-armed': dict(no_other_armed=True),
    'V5-fullhp+noother': dict(min_hp=3, no_other_armed=True),
    'V6-back-turned': dict(need_back=True),
    'V7-never': dict(tmin=99),
}


def other_for(k):
    return {'wait': WaitController, 'decoy': DecoyController, None: WaitController}[k]()


def run(fac, sc, sid, seat, opp):
    o = 'B' if seat == 'A' else 'A'
    last = {}

    def hook(f, v):
        last['me'] = v.observe(seat)['me']['hp']
        last['o'] = v.observe(o)['me']['hp']
    r = VersusRunner(episode_factory(sc, sid), {seat: fac(), o: opp},
                     limits=VersusLimits(max_frames=sc.duration_frames), threaded=False, on_frame=hook).run(0)
    tr = [(x['frame'], x['input']) for x in r['traces'][seat] if 'input' in x]
    return dict(out=r['outcome']['reason'], throw=sum(1 for _, x in tr if x == 'THROW'),
                hp_me=last['me'], hp_o=last['o'],
                tsha=hashlib.sha256(json.dumps(tr).encode()).hexdigest()[:12])


if __name__ == '__main__':
    rows = []
    names = sys.argv[2:] or list(VARIANTS)
    for fn in ['tuning', 'tuning_ledge', 'validation_b']:
        for k, sc in load_scenario_file(f'evaluation/scenarios/{fn}.json').items():
            for st in sc.starts:
                for seat in ([st.subject] if fn != 'validation_b' else ['A', 'B']):
                    for oppn in ['standin', 'b4']:
                        for vn in names:
                            opp = other_for(st.other_controller) if oppn == 'standin' else make_baseline()
                            r = run(make(**VARIANTS[vn]), sc, st.id, seat, opp)
                            r.update(file=fn, start=st.id, seat=seat, opp=oppn, var=vn)
                            rows.append(r)
    json.dump(rows, open(sys.argv[1], 'w'))
