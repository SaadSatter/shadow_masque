import json, collections
R = '/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-run-88e9978/tools/rl/logs/scroll-run-3/'
rows = [json.loads(l) for l in open(R + 'log.jsonl')]
chk = [r for r in rows if r['update'] % 25 == 0]
W = sum(r['diag']['broad_greedy_eval']['all']['wins'] for r in chk)
D = sum(r['diag']['broad_greedy_eval']['all']['draws'] for r in chk)
L = sum(r['diag']['broad_greedy_eval']['all']['losses'] for r in chk)
print('checks', len(chk), 'W/D/L total', W, D, L)
for lo, hi in ((25, 300), (325, 1000), (1025, 2000), (2025, 3000), (2525, 3000)):
    c = [r for r in chk if lo <= r['update'] <= hi]
    print(lo, hi, len(c), sum(r['diag']['broad_greedy_eval']['all']['wins'] for r in c), sum(r['diag']['broad_greedy_eval']['all']['draws'] for r in c), sum(r['diag']['broad_greedy_eval']['all']['losses'] for r in c))
print('checks with 0 draws', sum(1 for r in chk if r['diag']['broad_greedy_eval']['all']['draws'] == 0), 'with 64/0/0', sum(1 for r in chk if r['diag']['broad_greedy_eval']['all']['wins'] == 64))
print('max draws', max(r['diag']['broad_greedy_eval']['all']['draws'] for r in chk), [r['update'] for r in chk if r['diag']['broad_greedy_eval']['all']['draws'] >= 10])
print('max losses', max(r['diag']['broad_greedy_eval']['all']['losses'] for r in chk), [r['update'] for r in chk if r['diag']['broad_greedy_eval']['all']['losses'] >= 6])
# broad greedy draws all time_up w/ and w/o sight
ns = sum(r['diag']['broad_greedy_eval']['all']['no_rival_sight_time_up'] for r in chk); asg = sum(r['diag']['broad_greedy_eval']['all']['time_up_after_sight'] for r in chk)
print('broad greedy time-ups no-sight', ns, 'after sight', asg)
# RIG_TRAP
rt = sum(r['diag']['stochastic_train']['all']['macro_share'].get('RIG_TRAP', 0) for r in rows)
print('RIG_TRAP share sum', rt)
# elapsed per update
e = [rows[i]['elapsed_s'] - rows[i - 1]['elapsed_s'] for i in range(1, len(rows))]
print('mean s/update', rows[-1]['elapsed_s'] / len(rows), 'max', max(e), 'updates >10s', sum(x > 10 for x in e))
print('steps per update mean', rows[-1]['steps'] / len(rows))
# self-play before/after sight by window (250) and TR-1-comparable 25-windows at the start
def sp(lo, hi):
    n = d = b = a = 0
    for r in rows:
        if lo <= r['update'] <= hi:
            s = r['diag']['stochastic_train']['by_opponent'].get('snapshot')
            if s:
                n += s['n']; d += s['draws']; b += s['no_rival_sight_time_up']; a += s['time_up_after_sight']
    return n, d, b, a
print('selfplay 1-25', sp(1, 25), '26-50', sp(26, 50), '3001-3018', sp(3001, 3018), 'all', sp(1, 3018))
print('selfplay 6-100', sp(6, 100), '101-500', sp(101, 500), '501-1500', sp(501, 1500), '1501-3018', sp(1501, 3018))
# snapshot games decisive: wins/losses
# per-opponent by third of run
for lo, hi in ((1, 1006), (1007, 2012), (2013, 3018)):
    po = {}
    for r in rows:
        if lo <= r['update'] <= hi:
            for k, v in r['diag']['stochastic_train']['by_opponent'].items():
                x = po.setdefault(k, [0, 0, 0, 0])
                x[0] += v['n']; x[1] += v['wins']; x[2] += v['draws']; x[3] += v['losses']
    print(lo, hi, po)
# duplicates of final trace hashes in games.jsonl
g = [json.loads(l) for l in open(R + 'games.jsonl')]
c = collections.Counter(x['trace_sha256'] for x in g)
print('games', len(g), 'distinct trace hashes', len(c), 'max repeat', max(c.values()))
sg = [x for x in g if x['opponent_kind'] == 'snapshot' and x['update'] >= 2500]
c2 = collections.Counter(x['trace_sha256'] for x in sg)
print('late snapshot games', len(sg), 'distinct traces', len(c2))
tu = [x for x in sg if not x['outcome'].startswith('won')]
c3 = collections.Counter(x['trace_sha256'] for x in tu)
print('late snapshot time-ups', len(tu), 'distinct', len(c3), 'top', c3.most_common(3))
