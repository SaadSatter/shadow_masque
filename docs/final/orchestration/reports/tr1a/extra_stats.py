import json
from collections import Counter
L = [json.loads(l) for l in open('/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-run-03ead03/tools/rl/logs/scroll-run-2/log.jsonl')]
st = [r['steps'] for r in L]
d = [st[0]] + [st[i] - st[i - 1] for i in range(1, len(st))]
print('steps/update first20', sum(d[:20]) / 20, 'last20', sum(d[-20:]) / 20, 'overall', st[-1] / len(L))
el = [r['elapsed_s'] for r in L]
dt = [el[0]] + [el[i] - el[i - 1] for i in range(1, len(el))]
print('s/update first20', sum(dt[:20]) / 20, 'u100-125', sum(dt[100:125]) / 25, 'last20', sum(dt[-20:]) / 20, 'max', max(dt))
# per-update gap spikes
print('elapsed 50,75,100,125,150,200,250', [el[i - 1] for i in (50, 75, 100, 125, 150, 200, 250)])
for o in ('baseline', 'baseline-disguise', 'baseline-weapon', 'snapshot'):
    ns = tu = 0
    n = 0
    mf = []
    for r in L:
        c = r['diag']['stochastic_train']['by_opponent'].get(o)
        if c:
            ns += c['no_rival_sight_time_up']; tu += c['time_up_after_sight'] if 'time_up_after_sight' in c else 0; n += c['n']
    print(o, 'no_sight_time_up', ns, 'after_sight_time_up', tu, 'n', n)
# snapshot-game macro share / wait share first vs last windows
def sh(rows, o):
    c = Counter(); n = 0
    for r in rows:
        x = r['diag']['stochastic_train']['by_opponent'].get(o)
        if x:
            for k, v in x['macro_share'].items():
                c[k] += v * x['n']
            n += x['n']
    return {k: round(v / n, 3) for k, v in sorted(c.items())} if n else None
print('snap last100 macro', sh(L[-100:], 'snapshot'))
print('baseline last100 macro', sh(L[-100:], 'baseline'))
print('snap 26-100 macro', sh(L[25:100], 'snapshot'))
# same position run by opponent last 100
def mm(rows, o, key):
    xs = []
    for r in rows:
        x = r['diag']['stochastic_train']['by_opponent'].get(o)
        if x:
            xs += [x[key]] * x['n']
    return sum(xs) / len(xs) if xs else None
for o in ('baseline', 'snapshot'):
    print(o, 'last100 same_pos_run', mm(L[-100:], o, 'max_same_position_run'), 'same_macro_run', mm(L[-100:], o, 'max_same_macro_run'),
          'mean_frames', mm(L[-100:], o, 'mean_frames'), 'first sight', mm(L[-100:], o, 'mean_first_rival_sight_frame'))
# draw-pair recurrence
c = Counter()
for r in L:
    b = r['diag'].get('broad_greedy_eval')
    if b:
        for p, v in b['by_pair'].items():
            c[p] += v['draws']
print('draw counts per pair over 12 checks', sorted(c.items(), key=lambda x: -x[1]))
cl = Counter()
for r in L:
    b = r['diag'].get('broad_greedy_eval')
    if b:
        for p, v in b['by_pair'].items():
            cl[p] += v['losses']
print('loss counts per pair', sorted(cl.items(), key=lambda x: -x[1]))
for u in (25, 300):
    b = L[u - 1]['diag']['broad_greedy_eval']
    print(u, {k: (v['wins'], v['draws'], v['losses']) for k, v in b['by_pair_slot'].items() if v['draws'] or v['losses']})
# eval greedy8 dips
print('greedy8 draws per window ok')
print('fallbacks total', sum(r['fallbacks'] for r in L), 'policy_errors', sum(r['policy_errors'] for r in L), 'eval_pe', sum(r['eval_policy_errors'] for r in L))
