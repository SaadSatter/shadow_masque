"""Scratch: compare throw-rule variants with baseline-4 (rows_c1.json) on the 94 dev conditions."""
import json, sys
from collections import defaultdict
b4 = {}
for r in json.load(open('docs/final/evaluation/t44/rows_c1.json')):
    if r['ctrl'] == 'b4':
        b4[(r['file'], r['start'], r['seat'], r['opp'])] = r
rows = json.load(open(sys.argv[1]))


def res(out, seat):          # from the seat's point of view
    if out.startswith('draw'):
        return 'D'
    return 'W' if out == 'won:' + seat else 'L'


def pair(start):             # merge a start with its mirror for independent-situation counts
    return start[:-2] if start.endswith('-B') else start


by = defaultdict(list)
for r in rows:
    by[r['var']].append(r)
w0 = {(r['file'], r['start'], r['seat'], r['opp']): r for r in by.get('V0-current', [])}
print(f"{'variant':20} {'rows':>4} {'thr':>3} {'div_b4':>6} {'indep':>5} {'W':>3} {'D':>3} {'L':>3} | vs b4: W D L | thr-runs L  | induced L (L where b4 not L)  | lost vs V0")
for vn, rs in by.items():
    thr = [r for r in rs if r['throw']]
    div = [r for r in rs if r['tsha'] != b4[(r['file'], r['start'], r['seat'], r['opp'])]['tsha']]
    indep = {(r['file'], pair(r['start']), r['opp']) for r in div}
    # Outcome tally: all 94 and split by opponent
    t = defaultdict(int)
    for r in rs:
        t[res(r['out'], r['seat'])] += 1
    tb = defaultdict(int)
    for r in rs:
        if r['opp'] == 'b4':
            tb[res(r['out'], r['seat'])] += 1
    thrL = sum(1 for r in thr if res(r['out'], r['seat']) == 'L')
    ind = [r for r in thr if res(r['out'], r['seat']) == 'L'
           and res(b4[(r['file'], r['start'], r['seat'], r['opp'])]['out'], r['seat']) != 'L']
    # ... and throws kept from V0
    kept = sum(1 for r in thr if (w0.get((r['file'], r['start'], r['seat'], r['opp'])) or {}).get('throw'))
    print(f"{vn:20} {len(rs):4} {len(thr):3} {len(div):6} {len(indep):5} {t['W']:3} {t['D']:3} {t['L']:3} | "
          f"{tb['W']:2} {tb['D']:2} {tb['L']:2} | {thrL:2} | {len(ind):2} {[ (r['start'],r['seat'],r['opp']) for r in ind]} | kept {kept}")
