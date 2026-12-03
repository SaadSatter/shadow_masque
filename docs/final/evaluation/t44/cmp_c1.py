"""Old (c4d56d6) vs new (89b43cb) comparison of the 282-run diversity rows. Usage: python cmp_c1.py rows.json rows_c1.json"""
import json, collections, sys
o = json.load(open(sys.argv[1])); n = json.load(open(sys.argv[2]))
k = lambda r: (r['file'], r['start'], r['seat'], r['opp'], r['ctrl'])
O = {k(r): r for r in o}; N = {k(r): r for r in n}
print('non-weap rows identical:', all(O[x]['tsha'] == N[x]['tsha'] and O[x]['fsha'] == N[x]['fsha'] for x in O if x[4] != 'weap'))
ch = [x for x in O if x[4] == 'weap' and O[x]['tsha'] != N[x]['tsha']]
print('weap rows changed', len(ch))
for x in sorted(ch):
    a, b = O[x], N[x]
    print(x[:4], 'armed', a['armed'], '->', b['armed'], 'throw', a['throw'], '->', b['throw'], 'sweep', a['sweep'], '->', b['sweep'],
          a['out'], a['hp_me'], a['hp_o'], '->', b['out'], b['hp_me'], b['hp_o'])
for lab, R in (('old', O), ('new', N)):
    w = [r for x, r in R.items() if x[4] == 'weap']
    t = [r for r in w if r['throw'] > 0]
    st = [r for r in t if r['armed'] <= 10]
    print(lab, 'throw runs', len(t), 'stuck(armed<=10)', len(st), 'armed<60', sum(r['armed'] < 60 for r in t))
    for opp in ('standin', 'b4'):
        print(' ', opp, 'armed weap', sum(r['armed'] for x, r in R.items() if x[4] == 'weap' and x[3] == opp),
              'b4', sum(r['armed'] for x, r in R.items() if x[4] == 'b4' and x[3] == opp))
sc = collections.Counter()
for x in O:
    if x[4] == 'weap' and O[x]['out'] != N[x]['out']:
        sc[(O[x]['out'], N[x]['out'])] += 1
print('outcome changes', dict(sc))
print('independent throw situations new', sorted({x[1].replace('-B', '') for x in N if x[4] == 'weap' and N[x]['throw'] > 0}))
