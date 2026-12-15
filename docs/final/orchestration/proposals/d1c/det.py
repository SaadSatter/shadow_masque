import json
b4 = {(r['file'], r['start'], r['seat'], r['opp']): r
      for r in json.load(open('docs/final/evaluation/t44/rows_c1.json')) if r['ctrl'] == 'b4'}
S = 'docs/final/orchestration/proposals/d1c/'
rows = json.load(open(S + 'rows.json'))
d = {}
for r in rows:
    d[(r['var'], r['file'], r['start'], r['seat'], r['opp'])] = r
for r in rows:
    if r['var'] != 'V0-current' or not r['throw']:
        continue
    k = (r['file'], r['start'], r['seat'], r['opp'])
    b = b4[k]
    vs = [v[:2] for v in ['V1-fullhp', 'V2-armed-only', 'V6-back-turned'] if d[(v,) + k]['throw']]
    print(f"{r['start']:8}{r['seat']} {r['opp']:7} weap {r['out']:9} hp {r['hp_me']}-{r['hp_o']} | b4 {b['out']:9} hp {b['hp_me']}-{b['hp_o']} | still throws in {vs}")
