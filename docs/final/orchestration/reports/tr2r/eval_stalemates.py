"""Read-only re-play of TR-2 matched-eval draws/non-wins (same code and seeds, verified against stored rows) with a
positional trace taken from tr2_eval's own `pos` dict (captured via initiation_class)."""
import json, sys, time, warnings
sys.path.insert(0, '/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-run-88e9978')
warnings.simplefilter("ignore")
from evaluation import tr2_eval as T

R = '/Users/saadsatter/Classes/AI_Pract_Building_Games/'
OUT = R + 'princeofpersia_reconstruction/.claude/worktrees/agent-ab7a9ee30928007f8/docs/final/orchestration/reports/tr2r/eval_stalemates.json'
CAP = {}
orig = T.initiation_class


def cap(pos, t1):
    CAP['pos'] = dict(pos)
    return orig(pos, t1)


T.initiation_class = cap
stored = {}
for b in ('greedy-wait', 'greedy-lurk', 'sampled-collateral', 'sampled-lurk', 'sampled-problem'):
    for l in open(R + f'sm-xp-runs/TR2-cmp/tr2/{b}.jsonl'):
        r = json.loads(l)
        stored[r['gid']] = r
net, sha = T.load_checkpoint(R + 'sm-run-88e9978/tools/rl/logs/scroll-run-3/weights.json',
                             '254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab')
want = []
for b in ('greedy-wait', 'greedy-lurk', 'sampled-lurk', 'sampled-collateral', 'sampled-problem'):
    for g in T.plan_block(b):
        st = stored[g.gid]
        if (b == 'sampled-collateral' and g.cond.start == 'p02f' and st['result'] != 'win') or (b != 'sampled-collateral' and st['result'] == 'draw'):
            want.append(g)
print('games to replay', len(want), flush=True)
out = []
t0 = time.time()
for g in want:
    CAP.clear()
    row = T.play_game(g, net, sha)
    st = stored[g.gid]
    ok = row['state_hash'] == st['state_hash'] and row['first_sight'] == st['first_sight'] and row['result'] == st['result']
    d = {'gid': g.gid, 'block': g.block, 'result': row['result'], 'first_sight': row['first_sight'], 'frames': row['frames'],
         'hearts_lost': row['hearts_lost'], 'opp_hearts_lost': row['opp_hearts_lost'], 'verified': ok}
    pos = CAP.get('pos')
    if pos and row['first_sight'] is not None:
        fr = sorted(pos)
        after = [f for f in fr if f >= row['first_sight']]
        ds = [T.cell_distance(pos[f][0], pos[f][1]) for f in after]
        tail = [T.cell_distance(pos[f][0], pos[f][1]) for f in fr if f >= row['frames'] - 1200]
        mv_l = len({pos[f][0] for f in fr if f >= row['frames'] - 1200})
        mv_o = len({pos[f][1] for f in fr if f >= row['frames'] - 1200})
        d.update({'after_sight_min_dist': min(ds), 'after_sight_frames': row['frames'] - row['first_sight'],
                  'tail_mean_dist': round(sum(tail) / len(tail), 2), 'tail_min_dist': min(tail),
                  'tail_distinct_pos_learner': mv_l, 'tail_distinct_pos_opp': mv_o,
                  'final_dist': ds[-1], 'close_share_after_sight': round(sum(x <= 3 for x in ds) / len(ds), 3)})
    out.append(d)
json.dump(out, open(OUT, 'w'), indent=1)
print('elapsed', round(time.time() - t0, 1), 'verified', sum(o['verified'] for o in out), 'of', len(out))
for o in out:
    print(json.dumps(o))
