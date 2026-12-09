import json, sys
from collections import Counter, defaultdict
base = json.load(open('evaluation/results/rc4_dk/k_base.json'))
br = json.load(open('evaluation/results/rc4_dk/k_branch.json'))
print(base['pop'], br['pop'], base['n'], br['n'])
KEYS = ("fam", "defender", "jump", "att", "dir", "dist", "press", "off", "seed", "tag")
def key(r): return json.dumps({k: r.get(k) for k in KEYS}, sort_keys=True)
B = {key(r): r for r in base['rows']}
errs = [r for r in br['rows'] if 'error' in r] + [r for r in base['rows'] if 'error' in r]
print('errors', len(errs), errs[:2])

def agg(rows, groupby):
    out = defaultdict(Counter)
    for r in rows:
        if 'error' in r: continue
        g = groupby(r); c = out[g]
        c['n'] += 1; c['jumped'] += r['jumped']; c['kicked'] += r['kicked']; c['hit'] += r['hit']
        c['disarm'] += r['def_disarmed']; c['att_dies_in_window'] += bool(r['att_died'])
        c['fallbacks'] += r['def_fallbacks']
    return out
# family a by defender x jump
for name, rows in (('BASE', base['rows']), ('BRANCH', br['rows'])):
    print('==', name, 'family a: defender, jump  n jumped kicked hit disarm att_died fallbacks')
    a = agg([r for r in rows if r['fam'] == 'a'], lambda r: (r['defender'], r['jump']))
    for k in sorted(a): print(k, dict(a[k]))
    print('-- by press (kicked/hit)')
    a = agg([r for r in rows if r['fam'] == 'a'], lambda r: (r['jump'], r['press']))
    for k in sorted(a): print(k, dict(a[k]))
    print('-- by dist x jump (hit/kicked)')
    a = agg([r for r in rows if r['fam'] == 'a' and r['kicked']], lambda r: (r['jump'], r['dist']))
    for k in sorted(a): print(k, dict(a[k]))
    print('-- by att seat/dir')
    a = agg([r for r in rows if r['fam'] == 'a' and r['kicked']], lambda r: (r['att'], r['dir']))
    for k in sorted(a): print(k, dict(a[k]))
# land cell displacement from kick start (branch vs base), family a kicked
def disp(r):
    s, l = r['kick_start_cell'], r['land_cell']
    if not s or not l: return None
    return (l[2]-s[0][2]) * (1 if r['dir']=='RIGHT' else -1)
for name, rows in (('BASE', base['rows']), ('BRANCH', br['rows'])):
    c = Counter();
    for r in rows:
        if r['fam']=='a' and r['kicked']:
            c[(r['jump'], r['press'], disp(r))]+=1
    print(name, 'forward displacement from kick start cell to landing (jump,press,cells):')
    for k in sorted(c, key=str): print(' ', k, c[k])
# per defender hit rate at reach per dist for each defender (branch)
for name, rows in (('BASE', base['rows']), ('BRANCH', br['rows'])):
    a = agg([r for r in rows if r['fam']=='a' and r['kicked']], lambda r: (r['defender'], r['jump']))
    print(name, 'hit by defender (kicked):', {k: (v['hit'], v['kicked']) for k, v in sorted(a.items())})
# changed vs base
ch = Counter(); tot = Counter()
for r in br['rows']:
    b = B[key(r)]
    g = (r['fam'], r.get('defender') if r['fam']=='a' else '')
    tot[g] += 1
    if b['state_hash'] != r['state_hash']: ch[g] += 1
print('rows with different final state base->branch:', {g: (ch[g], tot[g]) for g in sorted(tot)})
# non-kick rows (kicked False in both) that changed:
nk = [(r['fam'],r.get('defender')) for r in br['rows'] if not r['kicked'] and not B[key(r)]['kicked'] and B[key(r)]['state_hash']!=r['state_hash']]
print('changed rows where no kick in either:', len(nk), Counter(nk))
# family c
for fam in ('c-spikes','c-gate','c-wall','c-guard','c-downed','c-edge'):
    print('##', fam)
    for name, rows in (('BASE', base['rows']), ('BRANCH', br['rows'])):
        a = agg([r for r in rows if r['fam']==fam], lambda r: (r['jump']))
        print(' ', name, {k: dict(v) for k, v in a.items()})
        died = Counter();
        for r in rows:
            if r['fam']==fam and r['kicked'] and r['att_died'] : died[str(r['att_died'])]+=1
        print('   att terminal within kick window:', dict(died))
