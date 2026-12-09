import json
from collections import Counter, defaultdict
for name in ('base', 'branch'):
    d = json.load(open(f'evaluation/results/rc4_dk/k_{name}.json'))
    print('==', name, d['pop'])
    t = defaultdict(Counter)
    for r in d['rows']:
        if r['fam'] != 'reach': continue
        k = (r['jump'], r['press'])
        t[k]['n'] += 1
    hit = defaultdict(set); n = Counter(); kicked = Counter()
    tab = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for r in d['rows']:
        if r['fam'] != 'reach': continue
        c = tab[(r['jump'], r['press'])][r['dist']]
        c[1] += r['kicked']; c[0] += r['hit']
    for k in sorted(tab):
        print(k, {dist: f'{v[0]}/{v[1]}' for dist, v in sorted(tab[k].items())})
    # displacement start->land
    disp = defaultdict(Counter)
    for r in d['rows']:
        if r['fam'] == 'reach' and r['kicked'] and r['land_cell']:
            s = r['kick_start_cell'][0]; l = r['land_cell']
            sgn = 1 if r['dir'] == 'RIGHT' else -1
            disp[(r['jump'], r['press'])][((s[2] - (1 if r['dir']=='RIGHT' else 8)) * sgn, (l[2] - s[2]) * sgn)] += 1
    for k in sorted(disp): print(' (start offset from take-off, land offset from start)', k, dict(disp[k]))
    # reach in cells from the take-off cell: land+1
