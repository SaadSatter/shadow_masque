import json, collections, sys
W = ""
S = "docs/final/orchestration/reports/sd13-eval/optA_probe_all248.out"
rows = {}
for l in open(S):
    r = json.loads(l); rows[r['id']] = r
d = json.load(open(W + "docs/final/orchestration/reports/sd13/sd13_episodes.json"))['games']

def eps(g, role=None):
    return [e for s in g['seats'].values() if (role is None or s['role'] == role) for e in s['episodes']]

print(collections.Counter((x['end'], x['reason']) for g in d for x in eps(g)))
T = []; N = []
for g in d:
    e = eps(g)  # all seats incl. self-play both learners
    has_to = any(x['end'] == 'failed' for x in e)
    r = rows[g['id']]
    moved = r['base']['state_hash'] != r['optA']['state_hash'] or r['base']['trace_hash'] != r['optA']['trace_hash']
    (T if has_to else N).append((g['id'], moved, e))
print("timeout games", len(T), "moved", sum(m for _, m, _ in T), "| non-timeout", len(N), "moved", sum(m for _, m, _ in N))

def tr(e):
    return sum(1 for x in e if x['reached_turn'] and x['end'] not in ('done', 'failed'))
mv = [(i, tr(e)) for i, m, e in N if m]
nm = [(i, tr(e)) for i, m, e in N if not m]
print("moved non-timeout games with >=1 turn-phase replacement", sum(1 for i, t in mv if t > 0), "of", len(mv))
print("unmoved non-timeout games with turn-phase replacement", sum(1 for i, t in nm if t > 0), "of", len(nm))
print(mv[:6])
# result/frames changes among non-timeout moved
ch = [(i, rows[i]['base']['result'], rows[i]['base']['frames'], rows[i]['optA']['result'], rows[i]['optA']['frames']) for i, m, e in N if m]
print("non-timeout moved: result changes", [c for c in ch if c[1] != c[3]], "frame changes", sum(1 for c in ch if c[2] != c[4]))
print("timeout games result changes", [(i, rows[i]['base']['result'], rows[i]['optA']['result']) for i, m, e in T if rows[i]['base']['result'] != rows[i]['optA']['result']])
print("timeout games draws", [(i, rows[i]['base']['result'], rows[i]['optA']['result']) for i, m, e in T if rows[i]['base']['result'] == 'draw'])
