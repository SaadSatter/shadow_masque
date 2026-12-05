import json, glob, collections, random, math, statistics
D = '/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-xp-runs/TR2-cmp/'
def load(d, b): return [json.loads(l) for l in open(D + d + '/' + b + '.jsonl')]
w1, w2 = load('tr1', 'greedy-wait'), load('tr2', 'greedy-wait')
def per(rows):
    d = collections.defaultdict(int)
    for r in rows: d[r['start']] += r['sighted']
    return d
a, b = per(w1), per(w2)
starts = sorted(a)
ch = [b[s] - a[s] for s in starts]
print('n starts', len(starts), 'mean change in seats sighted (0-2)', statistics.mean(ch), 'changes', collections.Counter(ch))
random.seed(7)
res = sorted(statistics.mean(random.choice(ch) for _ in ch) for _ in range(10000))
print('cluster bootstrap 95pct of mean change', round(res[250], 3), round(res[9749], 3))
# per-start sighted-rate (seats/2): TR1 and TR2, bootstrap
r1 = sorted(statistics.mean(random.choice([a[s] for s in starts]) for _ in starts) / 2 for _ in range(10000))
r2 = sorted(statistics.mean(random.choice([b[s] for s in starts]) for _ in starts) / 2 for _ in range(10000))
print('rate TR1', statistics.mean(a[s] for s in starts) / 2, (round(r1[250], 3), round(r1[9749], 3)), 'TR2', statistics.mean(b[s] for s in starts) / 2, (round(r2[250], 3), round(r2[9749], 3)))
def wil(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)); return round((c - h) / d, 3), round((c + h) / d, 3)
print('improved 33 of 36 wilson', wil(33, 36), 'V7 7 of 8', wil(7, 8), 'train 26 of 28', wil(26, 28))
# sight frames
f2 = sorted(r['first_sight'] for r in w2 if r['sighted']); print('TR2 wait first sight median', statistics.median(f2), 'n', len(f2), 'p25/p75', f2[len(f2) // 4], f2[3 * len(f2) // 4])
# which seat conditions never sighted in TR2 (start, unaided)
print('TR2 start-level zero seats', [s for s in starts if b[s] == 0])
print('TR2 wait-win frames (unaided) ', sorted(r['frames'] for r in w2 if r['result'] == 'win' and not r['sighted']))
# wait wins frames sighted
print('TR2 found-win median frames', statistics.median(r['frames'] for r in w2 if r['result'] == 'win' and r['sighted']))
# train/V7 first contact greedy per-seat
# greedy-b4 sighting first-sight median
g1, g2 = load('tr1', 'greedy-b4'), load('tr2', 'greedy-b4')
print('greedy b4 first sight median TR1', statistics.median(r['first_sight'] for r in g1 if r['sighted']), 'TR2', statistics.median(r['first_sight'] for r in g2 if r['sighted']))
# sampled b4 first sight median
def sb(d): return [r for r in load(d, 'sampled-collateral')] + [r for r in load(d, 'sampled-problem') if r['opp'] == 'b4']
s1, s2 = sb('tr1'), sb('tr2')
print('sampled b4 first sight median TR1', statistics.median(r['first_sight'] for r in s1 if r['sighted']), 'TR2', statistics.median(r['first_sight'] for r in s2 if r['sighted']))
# meetings (= sighted) and win rate conditional
for nm, rs in (('TR1', s1), ('TR2', s2)):
    sg = [r for r in rs if r['sighted']]; ns = [r for r in rs if not r['sighted']]
    print(nm, 'sighted', len(sg), 'W/D/L', collections.Counter(r['result'] for r in sg), '| never sighted', len(ns), collections.Counter(r['result'] for r in ns))
