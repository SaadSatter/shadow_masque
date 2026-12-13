# PT-6-eval raw results (PROVISIONAL, pre-PT-7)

Produced by `evaluation/pt6_eval.py` on development starts only (the 80 TR-2 development conditions).
Checkpoint ppo-scroll-run-3, SHA-256 254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab,
greedy arm (seed 10000) plus a sampled arm (T = 1.0, seeds 60000..60019). Engines: `254aab7` (historical) and
`706c125` (candidate; run at the gate head 003098e, which holds the same engine and agent code). Bots:
historical (baseline-4, baseline-disguise, baseline-weapon, unchanged) and `-spk1` (agents/spike_aware.py).
Rows labelled ABLATED or PT4-throw-hunks-only are diagnostic experiments, not results on the candidate.
The sampled arm repeats a condition with seeds and is not independent evidence (E1-1); the greedy arm
(240 rows = 80 conditions x 3 bots, 93 to 105 distinct final states) is the primary table. Death causes are
the engine's per-rival terminal reason; a spike death after a guard push counts as `died:spikes`, so the
guard-related counts are a lower bound.

Row-file SHA-256 (row files are not committed; regenerate with the commands in the report):

```
f89b154ed43c209a0a6679257bc0121b40f76116b7d3b95090283d22baa99169  bots-hist.jsonl
79b2b393503d1a40cf7a04cbfd3cf3ddc936db772ca0a4d57df1585c7915cdeb  bots-rev.jsonl
6321129458befa50cc2f1c6ae93b22ab4ee6c15375f581d6b047e573b76fba98  tr2-abl-hist.jsonl
17c3c2005327d2815e6817fa4433319aa0c802ba5110fc520dff5c86fd20c34e  tr2-abl2-hist.jsonl
1a34339cc7dfa5e2138a3e0c66185af25da792230b03d837301a866d293e2196  tr2-abl3-hist.jsonl
f0db13fa76f2576ba7efee7de3d1c2db0fa105d834d448a2e60fc5d0429e230c  tr2-hist-hist.jsonl
adbf6d89b58725c1f279a8adffb54c212e40dedcc75bf62cd844c3e146b52345  tr2-pt4only-hist.jsonl
d6ffeafc1677dc3baf4e004379d6043ae4f96b86e6305ddb6d07e58552502993  tr2-rev-hist.jsonl
2adf6a2b96b43ad3942895a534775dd254f92a6a08e4de3c8b65ac47f5fcf478  tr2-rev-spk1.jsonl
```

## report

```

## TR-2 vs hist bots on 254aab7-historical  (n=5040, fallbacks 0, policy_errors 0)
arm G: 234W 6L 0D 0A of 240; win 0.975 [0.947,0.988]
  b4  78W 2L 0D 0A of 80; win 0.975 [0.913,0.993] | TR-2 died: {'alive': 78, 'died:stabbed': 2} | bot died: {'died:stabbed': 71, 'died:spikes': 6, 'alive': 2, 'died:guard': 1}
  dis 78W 2L 0D 0A of 80; win 0.975 [0.913,0.993] | TR-2 died: {'alive': 78, 'died:stabbed': 2} | bot died: {'died:stabbed': 71, 'died:spikes': 6, 'alive': 2, 'died:guard': 1}
  wpn 78W 2L 0D 0A of 80; win 0.975 [0.913,0.993] | TR-2 died: {'alive': 78, 'died:stabbed': 2} | bot died: {'died:stabbed': 69, 'died:spikes': 6, 'died:guard': 3, 'alive': 2}
  seat A: 117W 3L 0D 0A of 120; win 0.975 [0.929,0.991]
  seat B: 117W 3L 0D 0A of 120; win 0.975 [0.929,0.991]
  set train: 192W 0L 0D 0A of 192; win 1.000 [0.980,1.000]
  set V7: 42W 6L 0D 0A of 48; win 0.875 [0.753,0.941]
arm S1: 4643W 133L 24D 0A of 4800; win 0.967 [0.962,0.972]
  b4  1550W 44L 6D 0A of 1600; win 0.969 [0.959,0.976] | TR-2 died: {'alive': 1556, 'died:guard': 14, 'died:stabbed': 29, 'died:spikes': 1} | bot died: {'died:stabbed': 1377, 'alive': 50, 'died:guard': 75, 'died:spikes': 98}
  dis 1561W 31L 8D 0A of 1600; win 0.976 [0.967,0.982] | TR-2 died: {'alive': 1569, 'died:stabbed': 23, 'died:spikes': 2, 'died:guard': 6} | bot died: {'died:stabbed': 1405, 'died:guard': 53, 'died:spikes': 103, 'alive': 39}
  wpn 1532W 58L 10D 0A of 1600; win 0.958 [0.946,0.966] | TR-2 died: {'alive': 1542, 'died:guard': 14, 'died:stabbed': 43, 'died:spikes': 1} | bot died: {'died:stabbed': 1337, 'alive': 68, 'died:guard': 94, 'died:spikes': 101}
  seat A: 2333W 54L 13D 0A of 2400; win 0.972 [0.965,0.978]
  seat B: 2310W 79L 11D 0A of 2400; win 0.963 [0.954,0.969]
  set train: 3768W 61L 11D 0A of 3840; win 0.981 [0.976,0.985]
  set V7: 875W 72L 13D 0A of 960; win 0.911 [0.892,0.928]

## TR-2 vs hist bots on candidate-706c125  (n=5040, fallbacks 0, policy_errors 0)
arm G: 193W 45L 2D 0A of 240; win 0.804 [0.749,0.849]
  b4  64W 16L 0D 0A of 80; win 0.800 [0.700,0.873] | TR-2 died: {'alive': 64, 'died:spikes': 9, 'died:stabbed': 7} | bot died: {'died:spikes': 42, 'died:stabbed': 19, 'alive': 16, 'died:guard': 3}
  dis 65W 13L 2D 0A of 80; win 0.812 [0.713,0.883] | TR-2 died: {'alive': 65, 'died:spikes': 8, 'died:stabbed': 7} | bot died: {'died:spikes': 45, 'died:stabbed': 19, 'alive': 13, 'died:guard': 3}
  wpn 64W 16L 0D 0A of 80; win 0.800 [0.700,0.873] | TR-2 died: {'alive': 64, 'died:spikes': 9, 'died:stabbed': 7} | bot died: {'died:spikes': 42, 'died:stabbed': 19, 'alive': 16, 'died:guard': 3}
  seat A: 94W 25L 1D 0A of 120; win 0.783 [0.701,0.848]
  seat B: 99W 20L 1D 0A of 120; win 0.825 [0.747,0.883]
  set train: 168W 22L 2D 0A of 192; win 0.875 [0.821,0.915]
  set V7: 25W 23L 0D 0A of 48; win 0.521 [0.383,0.655]
arm S1: 3864W 914L 22D 0A of 4800; win 0.805 [0.794,0.816]
  b4  1288W 312L 0D 0A of 1600; win 0.805 [0.785,0.824] | TR-2 died: {'alive': 1288, 'died:stabbed': 118, 'died:spikes': 182, 'died:guard': 12} | bot died: {'died:spikes': 824, 'died:stabbed': 388, 'alive': 312, 'died:guard': 76}
  dis 1301W 277L 22D 0A of 1600; win 0.813 [0.793,0.831] | TR-2 died: {'alive': 1303, 'died:stabbed': 119, 'died:spikes': 175, 'died:guard': 3} | bot died: {'died:spikes': 856, 'died:stabbed': 393, 'alive': 279, 'died:guard': 72}
  wpn 1275W 325L 0D 0A of 1600; win 0.797 [0.776,0.816] | TR-2 died: {'alive': 1275, 'died:stabbed': 134, 'died:spikes': 179, 'died:guard': 12} | bot died: {'died:spikes': 820, 'died:stabbed': 381, 'alive': 325, 'died:guard': 74}
  seat A: 1952W 438L 10D 0A of 2400; win 0.813 [0.797,0.828]
  seat B: 1912W 476L 12D 0A of 2400; win 0.797 [0.780,0.812]
  set train: 3242W 577L 21D 0A of 3840; win 0.844 [0.832,0.855]
  set V7: 622W 337L 1D 0A of 960; win 0.648 [0.617,0.677]

## TR-2 vs spk1 bots on candidate-706c125  (n=5040, fallbacks 0, policy_errors 0)
arm G: 166W 71L 3D 0A of 240; win 0.692 [0.631,0.747]
  b4  54W 25L 1D 0A of 80; win 0.675 [0.566,0.768] | TR-2 died: {'alive': 55, 'died:spikes': 16, 'died:guard': 2, 'died:stabbed': 7} | bot died: {'died:spikes': 16, 'died:stabbed': 35, 'alive': 26, 'died:guard': 3}
  dis 58W 21L 1D 0A of 80; win 0.725 [0.619,0.811] | TR-2 died: {'alive': 59, 'died:spikes': 14, 'died:stabbed': 7} | bot died: {'died:spikes': 16, 'died:stabbed': 35, 'alive': 22, 'died:guard': 7}
  wpn 54W 25L 1D 0A of 80; win 0.675 [0.566,0.768] | TR-2 died: {'alive': 55, 'died:spikes': 16, 'died:guard': 2, 'died:stabbed': 7} | bot died: {'died:spikes': 18, 'died:stabbed': 33, 'alive': 26, 'died:guard': 3}
  seat A: 83W 37L 0D 0A of 120; win 0.692 [0.604,0.767]
  seat B: 83W 34L 3D 0A of 120; win 0.692 [0.604,0.767]
  set train: 142W 50L 0D 0A of 192; win 0.740 [0.673,0.797]
  set V7: 24W 21L 3D 0A of 48; win 0.500 [0.364,0.636]
arm S1: 3384W 1406L 10D 0A of 4800; win 0.705 [0.692,0.718]
  b4  1113W 484L 3D 0A of 1600; win 0.696 [0.673,0.718] | TR-2 died: {'alive': 1116, 'died:stabbed': 137, 'died:spikes': 328, 'died:guard': 19} | bot died: {'died:spikes': 311, 'died:stabbed': 702, 'alive': 487, 'died:guard': 100}
  dis 1180W 416L 4D 0A of 1600; win 0.738 [0.715,0.758] | TR-2 died: {'alive': 1184, 'died:stabbed': 128, 'died:spikes': 286, 'died:guard': 2} | bot died: {'died:spikes': 309, 'died:stabbed': 712, 'alive': 420, 'died:guard': 159}
  wpn 1091W 506L 3D 0A of 1600; win 0.682 [0.659,0.704] | TR-2 died: {'alive': 1094, 'died:stabbed': 170, 'died:spikes': 317, 'died:guard': 19} | bot died: {'died:spikes': 323, 'died:stabbed': 669, 'alive': 509, 'died:guard': 99}
  seat A: 1729W 671L 0D 0A of 2400; win 0.720 [0.702,0.738]
  seat B: 1655W 735L 10D 0A of 2400; win 0.690 [0.671,0.708]
  set train: 2784W 1053L 3D 0A of 3840; win 0.725 [0.711,0.739]
  set V7: 600W 353L 7D 0A of 960; win 0.625 [0.594,0.655]

## bots hist (seat X) vs hist on 254aab7: X 35W 35L 10D of 80; X causes {'alive': 45, 'died:stabbed': 31, 'died:guard': 2, 'died:spikes': 2}; Y causes {'died:stabbed': 31, 'alive': 45, 'died:guard': 2, 'died:spikes': 2}

## bots hist (seat X) vs hist on candidate-706c125: X 37W 37L 6D of 80; X causes {'alive': 43, 'died:spikes': 29, 'died:guard': 2, 'died:stabbed': 6}; Y causes {'died:spikes': 29, 'alive': 43, 'died:guard': 2, 'died:stabbed': 6}

## bots hist (seat X) vs spk1 on candidate-706c125: X 28W 43L 9D of 80; X causes {'alive': 37, 'died:spikes': 33, 'died:guard': 4, 'died:stabbed': 6}; Y causes {'died:spikes': 16, 'alive': 52, 'died:guard': 4, 'died:stabbed': 8}

## bots spk1 (seat X) vs hist on candidate-706c125: X 43W 28L 9D of 80; X causes {'alive': 52, 'died:spikes': 16, 'died:guard': 4, 'died:stabbed': 8}; Y causes {'died:spikes': 33, 'alive': 37, 'died:guard': 4, 'died:stabbed': 6}

## bots spk1 (seat X) vs spk1 on candidate-706c125: X 33W 33L 14D of 80; X causes {'alive': 47, 'died:spikes': 15, 'died:guard': 6, 'died:stabbed': 12}; Y causes {'died:spikes': 15, 'alive': 47, 'died:guard': 6, 'died:stabbed': 12}
```

## detail (per start, seat, paired)

```

### ('254aab7-historical', 'hist'): greedy arm 240 rows, 105 distinct final states, 40 (start, order) groups
  group classes (wins vs losses over each group's rows): {'positive': 38, 'neutral': 2}
  V7-4   not-win rows: A/b4=l:stabbed A/dis=l:stabbed A/wpn=l:stabbed
  V7-7   not-win rows: B/b4=l:stabbed B/dis=l:stabbed B/wpn=l:stabbed
  p00f   not-win rows: 
  p00l   not-win rows: 
  p01f   not-win rows: 
  p01l   not-win rows: 
  p02f   not-win rows: 
  p02l   not-win rows: 
  TR-2 spike deaths, all arms, top groups: [('V7-3', 2), ('p13l', 2)] total 4
  TR-2 guard deaths, all arms: [('p02f', 18), ('V7-8', 15), ('p13l', 1)] total 34
  TR-2 spike deaths by seat (all arms): {'A': 4}

### ('candidate-706c125', 'hist'): greedy arm 240 rows, 93 distinct final states, 40 (start, order) groups
  group classes (wins vs losses over each group's rows): {'positive': 30, 'negative': 5, 'neutral': 5}
  p02f   not-win rows: A/b4=l:spikes B/b4=l:spikes A/dis=d:spikes B/dis=d:spikes A/wpn=l:spikes B/wpn=l:spikes
  p04l   not-win rows: A/b4=l:spikes B/b4=l:spikes A/dis=l:spikes B/dis=l:spikes A/wpn=l:spikes B/wpn=l:spikes
  p11f   not-win rows: A/b4=l:spikes B/b4=l:spikes A/dis=l:spikes B/dis=l:spikes A/wpn=l:spikes B/wpn=l:spikes
  p15f   not-win rows: A/b4=l:stabbed B/b4=l:stabbed A/dis=l:stabbed B/dis=l:stabbed A/wpn=l:stabbed B/wpn=l:stabbed
  V7-6   not-win rows: A/b4=l:spikes B/b4=l:stabbed A/dis=l:spikes B/dis=l:stabbed A/wpn=l:spikes B/wpn=l:stabbed
  V7-1   not-win rows: A/b4=l:stabbed A/dis=l:stabbed A/wpn=l:stabbed
  V7-4   not-win rows: A/b4=l:stabbed A/dis=l:stabbed A/wpn=l:stabbed
  V7-5   not-win rows: B/b4=l:spikes B/dis=l:spikes B/wpn=l:spikes
  TR-2 spike deaths, all arms, top groups: [('p04l', 126), ('p11f', 126), ('p02f', 90), ('V7-5', 54), ('p01l', 27), ('V7-3', 25), ('V7-4', 20), ('p03l', 19)] total 562
  TR-2 guard deaths, all arms: [('p02f', 18), ('V7-8', 9)] total 27
  TR-2 spike deaths by seat (all arms): {'A': 278, 'B': 284}

### ('candidate-706c125', 'spk1'): greedy arm 240 rows, 97 distinct final states, 40 (start, order) groups
  group classes (wins vs losses over each group's rows): {'positive': 24, 'negative': 10, 'neutral': 6}
  p02f   not-win rows: A/b4=l:spikes B/b4=l:spikes A/dis=l:spikes B/dis=l:spikes A/wpn=l:spikes B/wpn=l:spikes
  p03l   not-win rows: A/b4=l:spikes B/b4=l:spikes A/dis=l:spikes B/dis=l:spikes A/wpn=l:spikes B/wpn=l:spikes
  p04l   not-win rows: A/b4=l:spikes B/b4=l:spikes A/dis=l:spikes B/dis=l:spikes A/wpn=l:spikes B/wpn=l:spikes
  p08f   not-win rows: A/b4=l:spikes B/b4=l:spikes A/dis=l:spikes B/dis=l:spikes A/wpn=l:spikes B/wpn=l:spikes
  p11f   not-win rows: A/b4=l:spikes B/b4=l:spikes A/dis=l:spikes B/dis=l:spikes A/wpn=l:spikes B/wpn=l:spikes
  p11l   not-win rows: A/b4=l:spikes B/b4=l:spikes A/dis=l:spikes B/dis=l:spikes A/wpn=l:spikes B/wpn=l:spikes
  p15f   not-win rows: A/b4=l:stabbed B/b4=l:stabbed A/dis=l:stabbed B/dis=l:stabbed A/wpn=l:stabbed B/wpn=l:stabbed
  V7-1   not-win rows: A/b4=l:stabbed B/b4=d: A/dis=l:stabbed B/dis=d: A/wpn=l:stabbed B/wpn=d:
  TR-2 spike deaths, all arms, top groups: [('p04l', 126), ('p11f', 126), ('p02f', 96), ('p08f', 96), ('p11l', 95), ('p03l', 64), ('V7-5', 54), ('V7-3', 41)] total 977
  TR-2 guard deaths, all arms: [('p02f', 18), ('p04f', 16), ('V7-8', 6), ('p03f', 4)] total 44
  TR-2 spike deaths by seat (all arms): {'A': 471, 'B': 506}

paired greedy rows ('254aab7-historical', 'hist') -> ('candidate-706c125', 'hist'): n=240: {('win', 'win'): 193, ('win', 'loss'): 39, ('loss', 'loss'): 6, ('win', 'draw'): 2}

paired greedy rows ('254aab7-historical', 'hist') -> ('candidate-706c125', 'spk1'): n=240: {('win', 'win'): 166, ('win', 'loss'): 65, ('win', 'draw'): 3, ('loss', 'loss'): 6}

paired greedy rows ('candidate-706c125', 'hist') -> ('candidate-706c125', 'spk1'): n=240: {('win', 'win'): 163, ('loss', 'loss'): 42, ('win', 'loss'): 27, ('win', 'draw'): 3, ('loss', 'win'): 3, ('draw', 'loss'): 2}
```

## Diagnostic ablation, greedy arm, historical bots, 240 rows each (not results on the candidate)

| Variant (engine) | W | L | D | win rate |
| --- | --- | --- | --- | --- |
| 254aab7 | 234 | 6 | 0 | 0.975 |
| 254aab7 + the two PT-4 throw hunks only | 234 | 6 | 0 | 0.975 |
| candidate with spike hunks AND downed-push hunk reverted in memory | 234 | 6 | 0 | 0.975 |
| candidate, spike hunks reverted only (downed bodies not pushed) | 201 | 30 | 9 | 0.838 |
| candidate, downed-push hunk reverted only (spikes lethal) | 208 | 30 | 2 | 0.867 |
| candidate as is | 193 | 45 | 2 | 0.804 |
