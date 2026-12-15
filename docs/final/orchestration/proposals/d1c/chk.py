"""Checks V0 against the committed T44-c1 rows and counts same-result throw runs."""
import json
D = 'docs/final/orchestration/proposals/d1c/'
w = {(r['file'], r['start'], r['seat'], r['opp']): r
     for r in json.load(open('docs/final/evaluation/t44/rows_c1.json')) if r['ctrl'] == 'weap'}
b4 = {(r['file'], r['start'], r['seat'], r['opp']): r
      for r in json.load(open('docs/final/evaluation/t44/rows_c1.json')) if r['ctrl'] == 'b4'}
rows = [r for r in json.load(open(D + 'rows.json')) if r['var'] == 'V0-current']
same = sum(1 for r in rows if r['tsha'] == w[(r['file'], r['start'], r['seat'], r['opp'])]['tsha'])
print('V0 rows', len(rows), 'trace hash equal to rows_c1 weap:', same)


def res(o, seat):
    return 'D' if o.startswith('draw') else ('W' if o == 'won:' + seat else 'L')


thr = [r for r in rows if r['throw']]
k = lambda r: (r['file'], r['start'], r['seat'], r['opp'])
print('throw runs', len(thr), 'same result class as b4:',
      sum(res(r['out'], r['seat']) == res(b4[k(r)]['out'], r['seat']) for r in thr),
      'better:', [(r['start'], r['opp']) for r in thr if 'LDW'.index(res(r['out'], r['seat'])) > 'LDW'.index(res(b4[k(r)]['out'], r['seat']))],
      'worse:', [(r['start'], r['opp']) for r in thr if 'LDW'.index(res(r['out'], r['seat'])) < 'LDW'.index(res(b4[k(r)]['out'], r['seat']))])
v6 = [r for r in json.load(open(D + 'rows.json')) if r['var'] == 'V6-back-turned']
print('V0 throw runs dropped by V6:', sum(1 for r in thr if not [x for x in v6 if k(x) == k(r)][0]['throw']),
      'of which stand-in', sum(1 for r in thr if r['opp'] == 'standin' and not [x for x in v6 if k(x) == k(r)][0]['throw']))
