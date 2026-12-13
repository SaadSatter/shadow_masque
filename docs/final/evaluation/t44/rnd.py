import sys
sys.path.insert(0, '.')
sys.path.insert(0, '/private/tmp/claude-501/-Users-saadsatter-Classes-AI-Pract-Building-Games-princeofpersia-reconstruction/cb3e2471-03af-4c1e-a5de-658b7376571d/scratchpad/t44eval')
import arena as A   # re-runs its prints; fine
from evaluation.spec import load_scenario_file, episode_factory
sc = load_scenario_file('evaluation/scenarios/tuning.json')['F5']
tot = 0
dist = []
for cs in range(10):
    out = [A.go((lambda cs=cs: A.RandomCtl(cs), lambda cs=cs: A.RandomCtl(cs + 100)), s, episode_factory(sc, 'F5-c')) for s in range(4)]
    tot += sum(o[2] for o in out)
    dist.append((cs, len({o[0] for o in out}), [o[2] for o in out]))
print('random vs random on F5-c, ctrl seed, distinct hashes over 4 engine seeds, drops')
for d in dist:
    print(d)
