import json, sys, collections
rows = json.load(open(sys.argv[1]))
key = lambda r: (r['file'], r['start'], r['seat'], r['opp'])
g = collections.defaultdict(dict)
for r in rows:
    g[key(r)][r['ctrl']] = r
print('runs per ctrl', len(g))
for opp in ['standin', 'b4']:
    ks = [k for k in g if k[3] == opp]
    for a, b in [('weap', 'b4'), ('weap', 'disg'), ('disg', 'b4')]:
        dt = sum(g[k][a]['tsha'] != g[k][b]['tsha'] for k in ks)
        df = sum(g[k][a]['fsha'] != g[k][b]['fsha'] for k in ks)
        print(opp, a, 'vs', b, 'trace differs', dt, '/', len(ks), 'final differs', df)
print()
# aggregates by ctrl, opp
for opp in ['standin', 'b4']:
    for c in ['b4', 'disg', 'weap']:
        rs = [r for r in rows if r['ctrl'] == c and r['opp'] == opp]
        s = lambda f: sum(r[f] or 0 for r in rs)
        print(opp, c, 'n', len(rs), 'armed', s('armed'), 'draw', s('draw'), 'throw', s('throw'), 'down', s('down'),
              'sweep', s('sweep'), 'lunge', s('lunge'),
              'hp_o_loss', sum(3 - (r['hp_o'] if r['hp_o'] is not None else 3) for r in rs),
              collections.Counter(r['out'] for r in rs).most_common(5))
print()
print('rows where weap differs from b4 (opp, start, seat): fields')
for k in sorted(g):
    w, b4, d = g[k]['weap'], g[k]['b4'], g[k]['disg']
    if w['tsha'] != b4['tsha']:
        print(k, 'W', {f: w[f] for f in ['out', 'armed', 'throw', 'down', 'sweep', 'lunge', 'draw', 'hp_me', 'hp_o']},
              'B4', {f: b4[f] for f in ['out', 'armed', 'throw', 'down', 'sweep', 'lunge', 'draw', 'hp_me', 'hp_o']})
print()
print('rows where disg differs from b4 count by scenario kind')
c = collections.Counter(); cw = collections.Counter(); tot = collections.Counter()
for k in g:
    tot[k[0], k[1][:2]] += 1
    if g[k]['disg']['tsha'] != g[k]['b4']['tsha']: c[k[0], k[1][:2]] += 1
    if g[k]['weap']['tsha'] != g[k]['b4']['tsha']: cw[k[0], k[1][:2]] += 1
for k in sorted(tot): print(k, 'n', tot[k], 'disg!=b4', c[k], 'weap!=b4', cw[k])
