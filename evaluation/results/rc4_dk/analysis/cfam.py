import json
from collections import Counter, defaultdict
base = json.load(open('evaluation/results/rc4_dk/k_base.json')); br = json.load(open('evaluation/results/rc4_dk/k_branch.json'))
KEYS = ("fam", "defender", "jump", "att", "dir", "dist", "press", "off", "seed", "tag")
key = lambda r: json.dumps({k: r.get(k) for k in KEYS}, sort_keys=True)
B = {key(r): r for r in base['rows']}
errs = [r for r in base['rows'] + br['rows'] if 'error' in r]
print('errors', len(errs), 'rows', base['n'], br['n'])
def disp(r):
    s, l = r['kick_start_cell'], r['land_cell']
    if not s or not l: return None
    return (l[2] - s[0][2]) * (1 if r['dir'] == 'RIGHT' else -1)
print('FAMILY C: per case (aggregated over 3 presses x 2 attacker seats = 6 games): jump, dir, tag | kicks base/br | land(offset from kick start, base) | land (branch) | att died by (base) | (branch) | guard/def hit base/br')
for fam in ('c-spikes', 'c-spikes-holes', 'c-gate', 'c-wall', 'c-guard', 'c-downed', 'c-edge'):
    print('##', fam)
    cases = defaultdict(list)
    for r in br['rows']:
        if r['fam'] == fam: cases[(r['jump'], r['dir'], r['tag'])].append(r)
    for k in sorted(cases):
        rs = cases[k]; bs = [B[key(r)] for r in rs]
        kb = sum(x['kicked'] for x in bs); kr = sum(x['kicked'] for x in rs)
        if kr == 0 and kb == 0:
            print(' ', k, 'no flip possible (n=%d)' % len(rs)); continue
        lb = Counter(disp(x) if x['land_cell'] else ('none:' + str(x['att_died'] or x['att_final'][0:1])) for x in bs if x['kicked'])
        lr = Counter(disp(x) if x['land_cell'] else ('none:' + str(x['att_died'] or x['att_final'][0:1])) for x in rs if x['kicked'])
        db = Counter(x['att_died'] for x in bs if x['att_died']); dr = Counter(x['att_died'] for x in rs if x['att_died'])
        hb = sum(x['hit'] or x['guard_hit'] for x in bs); hr = sum(x['hit'] or x['guard_hit'] for x in rs)
        print(' ', k, f'{kb}/{kr}', dict(lb), dict(lr), dict(db), dict(dr), f'{hb}/{hr}')
