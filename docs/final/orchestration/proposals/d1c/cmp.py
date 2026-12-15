import json
from collections import Counter
S = 'docs/final/orchestration/proposals/d1c/'
b4 = {(r['file'], r['start'], r['seat'], r['opp']): r
      for r in json.load(open('docs/final/evaluation/t44/rows_c1.json')) if r['ctrl'] == 'b4'}
rows = json.load(open(S + 'rows.json'))
d = {(r['var'], r['file'], r['start'], r['seat'], r['opp']): r for r in rows}


def res(r):
    o = r['out']
    return 'D' if o.startswith('draw') else ('W' if o == 'won:' + r['seat'] else 'L')


print('b4 tally', Counter(res(r) for r in b4.values()))
for r in b4.values():
    pass
for vn in ['V0-current', 'V6-back-turned', 'V2-armed-only']:
    print(vn, Counter(res(r) for r in rows if r['var'] == vn),
          'hearts taken', sum(3 - r['hp_o'] for r in rows if r['var'] == vn and r['hp_o'] is not None),
          'hearts lost', sum(3 - r['hp_me'] for r in rows if r['var'] == vn and r['hp_me'] is not None))
print('b4 hearts taken', sum(3 - r['hp_o'] for r in b4.values()), 'lost', sum(3 - r['hp_me'] for r in b4.values()))
print('V6 vs V0 changed outcomes:')
for r in rows:
    if r['var'] != 'V6-back-turned':
        continue
    k = (r['file'], r['start'], r['seat'], r['opp'])
    v0 = d[('V0-current',) + k]
    if v0['tsha'] != r['tsha']:
        print(' ', k, 'V0', v0['out'], v0['hp_me'], v0['hp_o'], v0['throw'], '-> V6', r['out'], r['hp_me'], r['hp_o'], r['throw'], '| b4', b4[k]['out'])
print('V6 throw runs:')
for r in rows:
    if r['var'] == 'V6-back-turned' and r['throw']:
        k = (r['file'], r['start'], r['seat'], r['opp'])
        print(' ', k, r['out'], r['hp_me'], r['hp_o'], '| b4', b4[k]['out'], b4[k]['hp_me'], b4[k]['hp_o'])
