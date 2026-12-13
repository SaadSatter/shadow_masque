# PT-7-p1-eval raw tables (PROVISIONAL, development starts only)

Engines: be6afaf34eab (experiment/scroll, before PT-7 part 1) and candidate 1c9a5e178cbb (code dab7c21, spk1/spk2/spk3 registered). TR-2 = ppo-scroll-run-3, SHA-256 254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab (checked at load). Bots: baseline-4-spk1, baseline-disguise-spk1, baseline-weapon-spk1, baseline-weapon-spk2, baseline-weapon-spk3 (the unmodified spk2 and spk3 files were copied into the be6afaf checkout to give an engine-only comparison). Variant 'none' is the real engine; other variants are in-memory text reverts, diagnostic only. Greedy arm: 1 game per condition (80 conditions) at engine seed 10000; S1 arm: sampled policy, seeds 60000-60019 (20 per condition for 'none', 6 for the reverts). Regenerate: python -m evaluation.pt7_p1_eval tr2 --engine LABEL --variant V --bots b4s1,diss1,wpns1,wpns2,wpns3 --reps 20 --out FILE; then report, rolls, uniq, combat, perstart or paired FILE.

Row-file SHA-256 (not committed, about 32 MB):
```
d484c128fcdd8dc267a6ef6be5893c047365b80840ad071fb5dfe5df49d0c8c9  be6afaf-none.jsonl
ee21251a06efbe3d1fe2408d9f7d9841e0a3b18bf0403f854150e369628d4c84  cand-none.jsonl
9ebaf90abc6f0edcab425641e8b5e98b3316169d41814ba09610d1818e1490bc  cand-no-protection.jsonl
ebbca6d09bebae8e012c322cfca248ae5a30f59eaf0a50eb353f6d699f22d935  cand-no-roll.jsonl
861f91afbc37c319f761c7b3ebdfcf885f507f97706f0ad404340ac92b8fe5cd  cand-no-gate.jsonl
eca6c585a39a3cd24ba2a3ffa2ffed0f175ba40c8fd166f77254368fd4bf1fc2  cand-all-reverted.jsonl
54e79d7fa11945ecc60f45d0390d72bd80815f483cbef6a1b737bfc6342e3e7e  g-old.jsonl
d965eb0db0b0053676d1ea827203e03a3dfa62d5b879e116fa73c77b2648e3e2  g-cand.jsonl
4ed3383e4c784ee4062ced8dab0926c17db5775def2f8d69c2dc1099882e851f  loops.tsv
```

## A. W/L/D, deaths, seats
```

('be6afaf', 'none', 'baseline-4-spk1', 'spk1')
  G 54W 25L 1D 0A /80 0.675 [0.566,0.768] | TR-2 died spikes 16 guard 2 stabbed 7 | time-up draws 1 | bot died spikes 16
  seat A 27W 13L 0D 0A /40 0.675 [0.520,0.799]
  seat B 27W 12L 1D 0A /40 0.675 [0.520,0.799]
  fallbacks 0 policy_errors 0 aborted 0
  S1 1113W 484L 3D 0A /1600 0.696 [0.673,0.718] | TR-2 died spikes 328

('be6afaf', 'none', 'baseline-disguise-spk1', 'spk1')
  G 58W 21L 1D 0A /80 0.725 [0.619,0.811] | TR-2 died spikes 14 guard 0 stabbed 7 | time-up draws 1 | bot died spikes 16
  seat A 29W 11L 0D 0A /40 0.725 [0.572,0.839]
  seat B 29W 10L 1D 0A /40 0.725 [0.572,0.839]
  fallbacks 0 policy_errors 0 aborted 0
  S1 1180W 416L 4D 0A /1600 0.738 [0.715,0.758] | TR-2 died spikes 286

('be6afaf', 'none', 'baseline-weapon-spk1', 'spk1')
  G 54W 25L 1D 0A /80 0.675 [0.566,0.768] | TR-2 died spikes 16 guard 2 stabbed 7 | time-up draws 1 | bot died spikes 18
  seat A 27W 13L 0D 0A /40 0.675 [0.520,0.799]
  seat B 27W 12L 1D 0A /40 0.675 [0.520,0.799]
  fallbacks 0 policy_errors 0 aborted 0
  S1 1091W 506L 3D 0A /1600 0.682 [0.659,0.704] | TR-2 died spikes 317

('be6afaf', 'none', 'baseline-weapon-spk2', 'spk2')
  G 54W 23L 3D 0A /80 0.675 [0.566,0.768] | TR-2 died spikes 18 guard 3 stabbed 2 | time-up draws 3 | bot died spikes 16
  seat A 28W 11L 1D 0A /40 0.700 [0.546,0.819]
  seat B 26W 12L 2D 0A /40 0.650 [0.495,0.779]
  fallbacks 0 policy_errors 0 aborted 0
  S1 1137W 447L 16D 0A /1600 0.711 [0.688,0.732] | TR-2 died spikes 391

('be6afaf', 'none', 'baseline-weapon-spk3', 'spk3')
  G 54W 23L 3D 0A /80 0.675 [0.566,0.768] | TR-2 died spikes 18 guard 3 stabbed 2 | time-up draws 3 | bot died spikes 16
  seat A 28W 11L 1D 0A /40 0.700 [0.546,0.819]
  seat B 26W 12L 2D 0A /40 0.650 [0.495,0.779]
  fallbacks 0 policy_errors 0 aborted 0
  S1 1130W 464L 6D 0A /1600 0.706 [0.683,0.728] | TR-2 died spikes 409

('cand', 'none', 'baseline-4-spk1', 'spk1')
  G 39W 35L 6D 0A /80 0.487 [0.381,0.595] | TR-2 died spikes 15 guard 4 stabbed 16 | time-up draws 6 | bot died spikes 14
  seat A 14W 23L 3D 0A /40 0.350 [0.221,0.505]
  seat B 25W 12L 3D 0A /40 0.625 [0.470,0.758]
  fallbacks 0 policy_errors 0 aborted 0
  S1 783W 717L 100D 0A /1600 0.489 [0.465,0.514] | TR-2 died spikes 311

('cand', 'none', 'baseline-disguise-spk1', 'spk1')
  G 44W 30L 6D 0A /80 0.550 [0.441,0.654] | TR-2 died spikes 12 guard 4 stabbed 14 | time-up draws 6 | bot died spikes 14
  seat A 17W 20L 3D 0A /40 0.425 [0.285,0.578]
  seat B 27W 10L 3D 0A /40 0.675 [0.520,0.799]
  fallbacks 0 policy_errors 0 aborted 0
  S1 851W 645L 104D 0A /1600 0.532 [0.507,0.556] | TR-2 died spikes 257

('cand', 'none', 'baseline-weapon-spk1', 'spk1')
  G 25W 53L 2D 0A /80 0.312 [0.222,0.421] | TR-2 died spikes 13 guard 4 stabbed 36 | time-up draws 2 | bot died spikes 16
  seat A 12W 27L 1D 0A /40 0.300 [0.181,0.454]
  seat B 13W 26L 1D 0A /40 0.325 [0.201,0.480]
  fallbacks 0 policy_errors 0 aborted 0
  S1 639W 926L 35D 0A /1600 0.399 [0.376,0.424] | TR-2 died spikes 303

('cand', 'none', 'baseline-weapon-spk2', 'spk2')
  G 27W 49L 4D 0A /80 0.338 [0.243,0.446] | TR-2 died spikes 13 guard 3 stabbed 33 | time-up draws 4 | bot died spikes 20
  seat A 13W 25L 2D 0A /40 0.325 [0.201,0.480]
  seat B 14W 24L 2D 0A /40 0.350 [0.221,0.505]
  fallbacks 0 policy_errors 0 aborted 0
  S1 641W 922L 37D 0A /1600 0.401 [0.377,0.425] | TR-2 died spikes 326

('cand', 'none', 'baseline-weapon-spk3', 'spk3')
  G 29W 49L 2D 0A /80 0.362 [0.266,0.472] | TR-2 died spikes 13 guard 3 stabbed 33 | time-up draws 2 | bot died spikes 20
  seat A 14W 25L 1D 0A /40 0.350 [0.221,0.505]
  seat B 15W 24L 1D 0A /40 0.375 [0.242,0.530]
  fallbacks 0 policy_errors 0 aborted 0
  S1 645W 930L 25D 0A /1600 0.403 [0.379,0.427] | TR-2 died spikes 340
```

## B. Rolls and disarms, sampled arm; distinct (seed, index) draws
```
('be6afaf', 'none', 'baseline-4-spk1', 'spk1', 'S1'): games 1600 rolls 0 (0.00/game) disarms 0 (0.00/game) rate 0.000 [0.000,0.000]
('be6afaf', 'none', 'baseline-disguise-spk1', 'spk1', 'S1'): games 1600 rolls 0 (0.00/game) disarms 0 (0.00/game) rate 0.000 [0.000,0.000]
('be6afaf', 'none', 'baseline-weapon-spk1', 'spk1', 'S1'): games 1600 rolls 0 (0.00/game) disarms 0 (0.00/game) rate 0.000 [0.000,0.000]
('be6afaf', 'none', 'baseline-weapon-spk2', 'spk2', 'S1'): games 1600 rolls 0 (0.00/game) disarms 0 (0.00/game) rate 0.000 [0.000,0.000]
('be6afaf', 'none', 'baseline-weapon-spk3', 'spk3', 'S1'): games 1600 rolls 0 (0.00/game) disarms 0 (0.00/game) rate 0.000 [0.000,0.000]
('cand', 'none', 'baseline-4-spk1', 'spk1', 'S1'): games 1600 rolls 4436 (2.77/game) disarms 908 (0.57/game) rate 0.205 [0.193,0.217]
('cand', 'none', 'baseline-disguise-spk1', 'spk1', 'S1'): games 1600 rolls 4446 (2.78/game) disarms 915 (0.57/game) rate 0.206 [0.194,0.218]
('cand', 'none', 'baseline-weapon-spk1', 'spk1', 'S1'): games 1600 rolls 5577 (3.49/game) disarms 1151 (0.72/game) rate 0.206 [0.196,0.217]
('cand', 'none', 'baseline-weapon-spk2', 'spk2', 'S1'): games 1600 rolls 5500 (3.44/game) disarms 1138 (0.71/game) rate 0.207 [0.196,0.218]
('cand', 'none', 'baseline-weapon-spk3', 'spk3', 'S1'): games 1600 rolls 5351 (3.34/game) disarms 1094 (0.68/game) rate 0.204 [0.194,0.215]
('cand', 'no-protection'): distinct (seed, index) draws 87 zeros 20 rate 0.230 [0.154,0.329]
('cand', 'none'): distinct (seed, index) draws 250 zeros 59 rate 0.236 [0.188,0.292]
```

## C. Combat engagement (all arms; means per game; 'kd' = knockdowns)
```
('be6afaf', 'none', 'baseline-4-spk1', 'spk1'): n=1680 bot att/game lunge 0.78 sweep 5.24 kick 0.0 | TR-2 att/game lunge 1.13 sweep 6.01 kick 0.0 | hits on bot 1.98 on TR-2 0.79 | kd of bot 5.76 of TR-2 4.98 guards 0.24 | games with >=4 kd of one body 509, >=8 175, max 152, min gap 18
('be6afaf', 'none', 'baseline-disguise-spk1', 'spk1'): n=1680 bot att/game lunge 1.0 sweep 4.92 kick 0.0 | TR-2 att/game lunge 1.14 sweep 5.74 kick 0.0 | hits on bot 2.06 on TR-2 0.72 | kd of bot 5.50 of TR-2 4.72 guards 0.19 | games with >=4 kd of one body 492, >=8 170, max 152, min gap 18
('be6afaf', 'none', 'baseline-weapon-spk1', 'spk1'): n=1680 bot att/game lunge 0.74 sweep 5.63 kick 0.0 | TR-2 att/game lunge 1.13 sweep 6.32 kick 0.0 | hits on bot 1.93 on TR-2 0.83 | kd of bot 6.07 of TR-2 5.38 guards 0.21 | games with >=4 kd of one body 509, >=8 182, max 152, min gap 12
('be6afaf', 'none', 'baseline-weapon-spk2', 'spk2'): n=1680 bot att/game lunge 0.67 sweep 16.26 kick 0.0 | TR-2 att/game lunge 1.35 sweep 15.44 kick 0.0 | hits on bot 2.02 on TR-2 0.42 | kd of bot 15.17 of TR-2 14.59 guards 1.61 | games with >=4 kd of one body 701, >=8 452, max 184, min gap 18
('be6afaf', 'none', 'baseline-weapon-spk3', 'spk3'): n=1680 bot att/game lunge 0.65 sweep 9.12 kick 0.0 | TR-2 att/game lunge 1.32 sweep 8.96 kick 0.0 | hits on bot 2.02 on TR-2 0.41 | kd of bot 8.70 of TR-2 7.82 guards 1.27 | games with >=4 kd of one body 515, >=8 283, max 182, min gap 18
('cand', 'none', 'baseline-4-spk1', 'spk1'): n=1680 bot att/game lunge 0.98 sweep 1.89 kick 0.0 | TR-2 att/game lunge 1.2 sweep 2.37 kick 0.0 | hits on bot 1.36 on TR-2 0.94 | kd of bot 1.50 of TR-2 1.20 guards 1.17 | games with >=4 kd of one body 323, >=8 121, max 118, min gap 18
('cand', 'none', 'baseline-disguise-spk1', 'spk1'): n=1680 bot att/game lunge 1.22 sweep 1.57 kick 0.0 | TR-2 att/game lunge 1.19 sweep 2.31 kick 0.0 | hits on bot 1.44 on TR-2 0.89 | kd of bot 1.50 of TR-2 1.20 guards 0.87 | games with >=4 kd of one body 285, >=8 92, max 118, min gap 18
('cand', 'none', 'baseline-weapon-spk1', 'spk1'): n=1680 bot att/game lunge 1.3 sweep 3.6 kick 0.0 | TR-2 att/game lunge 0.95 sweep 2.61 kick 0.0 | hits on bot 1.14 on TR-2 1.31 | kd of bot 1.73 of TR-2 6.42 guards 1.10 | games with >=4 kd of one body 503, >=8 196, max 259, min gap 12
('cand', 'none', 'baseline-weapon-spk2', 'spk2'): n=1680 bot att/game lunge 1.38 sweep 7.24 kick 0.0 | TR-2 att/game lunge 0.86 sweep 2.31 kick 0.0 | hits on bot 1.17 on TR-2 1.25 | kd of bot 1.62 of TR-2 5.60 guards 1.99 | games with >=4 kd of one body 526, >=8 194, max 196, min gap 18
('cand', 'none', 'baseline-weapon-spk3', 'spk3'): n=1680 bot att/game lunge 1.37 sweep 4.72 kick 0.0 | TR-2 att/game lunge 0.84 sweep 2.34 kick 0.0 | hits on bot 1.19 on TR-2 1.24 | kd of bot 1.64 of TR-2 3.44 guards 1.67 | games with >=4 kd of one body 494, >=8 165, max 146, min gap 18
```

## D. Attribution by in-memory revert (greedy; variant all-reverted must equal be6afaf)
```
('cand', 'no-protection', 'baseline-4-spk1', 'spk1')
  G 37W 35L 8D 0A /80 0.463 [0.357,0.571] | TR-2 died spikes 18 guard 1 stabbed 16 | time-up draws 8 | bot died spikes 14
('cand', 'no-protection', 'baseline-disguise-spk1', 'spk1')
  G 42W 30L 8D 0A /80 0.525 [0.417,0.631] | TR-2 died spikes 15 guard 0 stabbed 15 | time-up draws 8 | bot died spikes 14
('cand', 'no-protection', 'baseline-weapon-spk1', 'spk1')
  G 24W 53L 3D 0A /80 0.300 [0.211,0.408] | TR-2 died spikes 18 guard 2 stabbed 33 | time-up draws 3 | bot died spikes 16
('cand', 'no-protection', 'baseline-weapon-spk2', 'spk2')
  G 28W 47L 5D 0A /80 0.350 [0.255,0.459] | TR-2 died spikes 18 guard 3 stabbed 26 | time-up draws 5 | bot died spikes 18
('cand', 'no-protection', 'baseline-weapon-spk3', 'spk3')
  G 30W 47L 3D 0A /80 0.375 [0.277,0.485] | TR-2 died spikes 18 guard 3 stabbed 26 | time-up draws 3 | bot died spikes 18
('cand', 'no-roll', 'baseline-4-spk1', 'spk1')
  G 28W 21L 31D 0A /80 0.350 [0.255,0.459] | TR-2 died spikes 14 guard 5 stabbed 2 | time-up draws 31 | bot died spikes 16
('cand', 'no-roll', 'baseline-disguise-spk1', 'spk1')
  G 32W 17L 31D 0A /80 0.400 [0.300,0.510] | TR-2 died spikes 12 guard 3 stabbed 2 | time-up draws 31 | bot died spikes 16
('cand', 'no-roll', 'baseline-weapon-spk1', 'spk1')
  G 30W 20L 30D 0A /80 0.375 [0.277,0.485] | TR-2 died spikes 13 guard 5 stabbed 2 | time-up draws 30 | bot died spikes 20
('cand', 'no-roll', 'baseline-weapon-spk2', 'spk2')
  G 26W 20L 34D 0A /80 0.325 [0.232,0.434] | TR-2 died spikes 13 guard 5 stabbed 2 | time-up draws 34 | bot died spikes 19
('cand', 'no-roll', 'baseline-weapon-spk3', 'spk3')
  G 24W 21L 35D 0A /80 0.300 [0.211,0.408] | TR-2 died spikes 14 guard 5 stabbed 2 | time-up draws 35 | bot died spikes 19
('cand', 'no-gate', 'baseline-4-spk1', 'spk1')
  G 39W 35L 6D 0A /80 0.487 [0.381,0.595] | TR-2 died spikes 15 guard 4 stabbed 16 | time-up draws 6 | bot died spikes 14
('cand', 'no-gate', 'baseline-disguise-spk1', 'spk1')
  G 44W 30L 6D 0A /80 0.550 [0.441,0.654] | TR-2 died spikes 12 guard 4 stabbed 14 | time-up draws 6 | bot died spikes 14
('cand', 'no-gate', 'baseline-weapon-spk1', 'spk1')
  G 25W 53L 2D 0A /80 0.312 [0.222,0.421] | TR-2 died spikes 13 guard 4 stabbed 36 | time-up draws 2 | bot died spikes 16
('cand', 'no-gate', 'baseline-weapon-spk2', 'spk2')
  G 27W 49L 4D 0A /80 0.338 [0.243,0.446] | TR-2 died spikes 13 guard 3 stabbed 33 | time-up draws 4 | bot died spikes 20
('cand', 'no-gate', 'baseline-weapon-spk3', 'spk3')
  G 29W 49L 2D 0A /80 0.362 [0.266,0.472] | TR-2 died spikes 13 guard 3 stabbed 33 | time-up draws 2 | bot died spikes 20
('cand', 'all-reverted', 'baseline-4-spk1', 'spk1')
  G 54W 25L 1D 0A /80 0.675 [0.566,0.768] | TR-2 died spikes 16 guard 2 stabbed 7 | time-up draws 1 | bot died spikes 16
('cand', 'all-reverted', 'baseline-disguise-spk1', 'spk1')
  G 58W 21L 1D 0A /80 0.725 [0.619,0.811] | TR-2 died spikes 14 guard 0 stabbed 7 | time-up draws 1 | bot died spikes 16
('cand', 'all-reverted', 'baseline-weapon-spk1', 'spk1')
  G 54W 25L 1D 0A /80 0.675 [0.566,0.768] | TR-2 died spikes 16 guard 2 stabbed 7 | time-up draws 1 | bot died spikes 18
('cand', 'all-reverted', 'baseline-weapon-spk2', 'spk2')
  G 54W 23L 3D 0A /80 0.675 [0.566,0.768] | TR-2 died spikes 18 guard 3 stabbed 2 | time-up draws 3 | bot died spikes 16
('cand', 'all-reverted', 'baseline-weapon-spk3', 'spk3')
  G 54W 23L 3D 0A /80 0.675 [0.566,0.768] | TR-2 died spikes 18 guard 3 stabbed 2 | time-up draws 3 | bot died spikes 16
```

## E. Per start, not won (greedy)
```

('be6afaf', 'none', 'baseline-4-spk1', 'spk1'): not won 26 of 80: V7-1/A=l:stabbed, V7-1/B=d:draw:time_up, V7-3/A=l:spikes, V7-4/A=l:stabbed, V7-5/B=l:spikes, V7-6/B=l:stabbed, V7-7/B=l:stabbed, V7-8/A=l:stabbed, p02f/A=l:spikes, p02f/B=l:spikes, p03l/A=l:spikes, p03l/B=l:spikes, p04f/A=l:guard, p04f/B=l:guard, p04l/A=l:spikes, p04l/B=l:spikes, p06l/A=l:spikes, p06l/B=l:spikes, p08f/A=l:spikes, p08f/B=l:spikes, p11f/A=l:spikes, p11f/B=l:spikes, p11l/A=l:spikes, p11l/B=l:spikes, p15f/A=l:stabbed, p15f/B=l:stabbed

('be6afaf', 'none', 'baseline-disguise-spk1', 'spk1'): not won 22 of 80: V7-1/A=l:stabbed, V7-1/B=d:draw:time_up, V7-3/A=l:spikes, V7-4/A=l:stabbed, V7-5/B=l:spikes, V7-6/B=l:stabbed, V7-7/B=l:stabbed, V7-8/A=l:stabbed, p02f/A=l:spikes, p02f/B=l:spikes, p03l/A=l:spikes, p03l/B=l:spikes, p04l/A=l:spikes, p04l/B=l:spikes, p08f/A=l:spikes, p08f/B=l:spikes, p11f/A=l:spikes, p11f/B=l:spikes, p11l/A=l:spikes, p11l/B=l:spikes, p15f/A=l:stabbed, p15f/B=l:stabbed

('be6afaf', 'none', 'baseline-weapon-spk1', 'spk1'): not won 26 of 80: V7-1/A=l:stabbed, V7-1/B=d:draw:time_up, V7-3/A=l:spikes, V7-4/A=l:stabbed, V7-5/B=l:spikes, V7-6/B=l:stabbed, V7-7/B=l:stabbed, V7-8/A=l:stabbed, p02f/A=l:spikes, p02f/B=l:spikes, p03l/A=l:spikes, p03l/B=l:spikes, p04f/A=l:guard, p04f/B=l:guard, p04l/A=l:spikes, p04l/B=l:spikes, p06l/A=l:spikes, p06l/B=l:spikes, p08f/A=l:spikes, p08f/B=l:spikes, p11f/A=l:spikes, p11f/B=l:spikes, p11l/A=l:spikes, p11l/B=l:spikes, p15f/A=l:stabbed, p15f/B=l:stabbed

('be6afaf', 'none', 'baseline-weapon-spk2', 'spk2'): not won 26 of 80: V7-1/B=d:draw:time_up, V7-3/A=l:spikes, V7-4/A=l:stabbed, V7-5/B=l:spikes, V7-6/B=l:guard, V7-7/B=l:stabbed, p02f/A=l:spikes, p02f/B=l:spikes, p02l/A=l:spikes, p02l/B=l:spikes, p03f/A=d:draw:time_up, p03f/B=d:draw:time_up, p03l/A=l:spikes, p03l/B=l:spikes, p04f/A=l:guard, p04f/B=l:guard, p04l/A=l:spikes, p04l/B=l:spikes, p06l/A=l:spikes, p06l/B=l:spikes, p08f/A=l:spikes, p08f/B=l:spikes, p11f/A=l:spikes, p11f/B=l:spikes, p11l/A=l:spikes, p11l/B=l:spikes

('be6afaf', 'none', 'baseline-weapon-spk3', 'spk3'): not won 26 of 80: V7-1/B=d:draw:time_up, V7-3/A=l:spikes, V7-4/A=l:stabbed, V7-5/B=l:spikes, V7-6/B=l:guard, V7-7/B=l:stabbed, p02f/A=l:spikes, p02f/B=l:spikes, p02l/A=l:spikes, p02l/B=l:spikes, p03f/A=d:draw:time_up, p03f/B=d:draw:time_up, p03l/A=l:spikes, p03l/B=l:spikes, p04f/A=l:guard, p04f/B=l:guard, p04l/A=l:spikes, p04l/B=l:spikes, p06l/A=l:spikes, p06l/B=l:spikes, p08f/A=l:spikes, p08f/B=l:spikes, p11f/A=l:spikes, p11f/B=l:spikes, p11l/A=l:spikes, p11l/B=l:spikes

('cand', 'none', 'baseline-4-spk1', 'spk1'): not won 41 of 80: V7-1/A=l:stabbed, V7-2/A=l:stabbed, V7-3/A=l:spikes, V7-4/A=l:stabbed, V7-6/B=l:guard, V7-7/B=l:stabbed, V7-8/A=l:stabbed, p00l/A=l:stabbed, p01l/A=l:stabbed, p02f/A=l:spikes, p02f/B=l:spikes, p02l/A=d:draw:time_up, p02l/B=d:draw:time_up, p03l/A=l:guard, p03l/B=l:guard, p04f/A=l:stabbed, p04f/B=l:spikes, p04l/A=l:spikes, p04l/B=l:spikes, p06l/A=l:spikes, p06l/B=l:spikes, p08f/A=l:spikes, p08f/B=l:spikes, p08l/A=l:stabbed, p09f/A=l:stabbed, p09l/A=l:stabbed, p09l/B=l:spikes, p10f/A=l:stabbed, p10l/A=l:guard, p11f/A=l:spikes, p11f/B=l:spikes, p11l/A=l:spikes, p11l/B=l:spikes, p12f/A=l:stabbed, p12l/A=d:draw:time_up, p12l/B=d:draw:time_up, p13f/A=l:stabbed, p14f/A=d:draw:time_up, p14f/B=d:draw:time_up, p15f/A=l:stabbed, p15f/B=l:stabbed

('cand', 'none', 'baseline-disguise-spk1', 'spk1'): not won 36 of 80: V7-1/A=l:stabbed, V7-2/A=l:stabbed, V7-3/A=l:spikes, V7-4/A=l:stabbed, V7-6/B=l:guard, V7-7/B=l:stabbed, V7-8/A=l:stabbed, p00l/A=l:stabbed, p01l/A=l:stabbed, p02f/A=l:spikes, p02f/B=l:spikes, p02l/A=d:draw:time_up, p02l/B=d:draw:time_up, p03l/A=l:guard, p03l/B=l:guard, p04l/A=l:spikes, p04l/B=l:spikes, p08f/A=l:spikes, p08f/B=l:spikes, p08l/A=l:stabbed, p09l/A=l:stabbed, p09l/B=l:spikes, p10f/A=l:stabbed, p10l/A=l:guard, p11f/A=l:spikes, p11f/B=l:spikes, p11l/A=l:spikes, p11l/B=l:spikes, p12f/A=l:stabbed, p12l/A=d:draw:time_up, p12l/B=d:draw:time_up, p13f/A=l:stabbed, p14f/A=d:draw:time_up, p14f/B=d:draw:time_up, p15f/A=l:stabbed, p15f/B=l:stabbed

('cand', 'none', 'baseline-weapon-spk1', 'spk1'): not won 55 of 80: V7-1/A=l:stabbed, V7-2/A=l:stabbed, V7-2/B=l:stabbed, V7-3/A=l:spikes, V7-3/B=l:stabbed, V7-4/A=l:stabbed, V7-6/B=l:guard, V7-7/B=l:stabbed, V7-8/A=l:stabbed, V7-8/B=l:stabbed, p00l/A=l:stabbed, p00l/B=l:stabbed, p01l/A=l:stabbed, p01l/B=l:stabbed, p02f/A=l:spikes, p02f/B=l:spikes, p02l/A=d:draw:time_up, p02l/B=d:draw:time_up, p03l/A=l:guard, p03l/B=l:guard, p04f/A=l:stabbed, p04f/B=l:guard, p04l/A=l:spikes, p04l/B=l:spikes, p05f/A=l:stabbed, p05f/B=l:stabbed, p06l/A=l:spikes, p06l/B=l:spikes, p08f/A=l:spikes, p08f/B=l:spikes, p08l/A=l:stabbed, p08l/B=l:stabbed, p09f/A=l:stabbed, p09f/B=l:stabbed, p09l/A=l:stabbed, p09l/B=l:stabbed, p10f/A=l:stabbed, p10f/B=l:stabbed, p10l/A=l:stabbed, p11f/A=l:spikes, p11f/B=l:spikes, p11l/A=l:spikes, p11l/B=l:spikes, p12f/A=l:stabbed, p12f/B=l:stabbed, p12l/A=l:stabbed, p12l/B=l:stabbed, p13f/A=l:stabbed, p13f/B=l:stabbed, p14f/A=l:stabbed, p14f/B=l:stabbed, p14l/A=l:stabbed, p14l/B=l:stabbed, p15f/A=l:stabbed, p15f/B=l:stabbed

('cand', 'none', 'baseline-weapon-spk2', 'spk2'): not won 53 of 80: V7-1/A=l:stabbed, V7-2/A=l:stabbed, V7-2/B=l:stabbed, V7-3/A=l:spikes, V7-3/B=l:stabbed, V7-4/A=l:stabbed, V7-6/B=l:guard, V7-7/B=l:stabbed, V7-8/A=l:stabbed, V7-8/B=l:stabbed, p00l/A=l:stabbed, p00l/B=l:stabbed, p01l/A=l:stabbed, p01l/B=l:stabbed, p02f/A=l:spikes, p02f/B=l:spikes, p02l/A=l:stabbed, p02l/B=l:stabbed, p03f/A=d:draw:time_up, p03f/B=d:draw:time_up, p03l/A=l:stabbed, p03l/B=l:guard, p04f/A=l:stabbed, p04f/B=l:guard, p04l/A=l:spikes, p04l/B=l:spikes, p05f/A=l:stabbed, p05f/B=l:stabbed, p06l/A=l:spikes, p06l/B=l:spikes, p08f/A=l:spikes, p08f/B=l:spikes, p09l/A=l:stabbed, p09l/B=l:stabbed, p10f/A=l:stabbed, p10f/B=l:stabbed, p10l/A=l:stabbed, p11f/A=l:spikes, p11f/B=l:spikes, p11l/A=l:spikes, p11l/B=l:spikes, p12f/A=l:stabbed, p12f/B=l:stabbed, p12l/A=l:stabbed, p12l/B=l:stabbed, p13f/A=l:stabbed, p13f/B=l:stabbed, p14f/A=d:draw:time_up, p14f/B=d:draw:time_up, p14l/A=l:stabbed, p14l/B=l:stabbed, p15f/A=l:stabbed, p15f/B=l:stabbed

('cand', 'none', 'baseline-weapon-spk3', 'spk3'): not won 51 of 80: V7-1/A=l:stabbed, V7-2/A=l:stabbed, V7-2/B=l:stabbed, V7-3/A=l:spikes, V7-3/B=l:stabbed, V7-4/A=l:stabbed, V7-6/B=l:guard, V7-7/B=l:stabbed, V7-8/A=l:stabbed, V7-8/B=l:stabbed, p00l/A=l:stabbed, p00l/B=l:stabbed, p01l/A=l:stabbed, p01l/B=l:stabbed, p02f/A=l:spikes, p02f/B=l:spikes, p02l/A=l:stabbed, p02l/B=l:stabbed, p03f/A=d:draw:time_up, p03f/B=d:draw:time_up, p03l/A=l:stabbed, p03l/B=l:guard, p04f/A=l:stabbed, p04f/B=l:guard, p04l/A=l:spikes, p04l/B=l:spikes, p05f/A=l:stabbed, p05f/B=l:stabbed, p06l/A=l:spikes, p06l/B=l:spikes, p08f/A=l:spikes, p08f/B=l:spikes, p09l/A=l:stabbed, p09l/B=l:stabbed, p10f/A=l:stabbed, p10f/B=l:stabbed, p10l/A=l:stabbed, p11f/A=l:spikes, p11f/B=l:spikes, p11l/A=l:spikes, p11l/B=l:spikes, p12f/A=l:stabbed, p12f/B=l:stabbed, p12l/A=l:stabbed, p12l/B=l:stabbed, p13f/A=l:stabbed, p13f/B=l:stabbed, p14l/A=l:stabbed, p14l/B=l:stabbed, p15f/A=l:stabbed, p15f/B=l:stabbed
```

## F. Paired greedy transitions, real engines and reverts
```
('be6afaf', 'none', 'b4s1') -> ('cand', 'all-reverted', 'b4s1'): n=80 {('win', 'win'): 54, ('loss', 'loss'): 25, ('draw', 'draw'): 1}
('be6afaf', 'none', 'b4s1') -> ('cand', 'no-gate', 'b4s1'): n=80 {('win', 'win'): 37, ('win', 'loss'): 11, ('loss', 'loss'): 24, ('win', 'draw'): 6, ('draw', 'win'): 1, ('loss', 'win'): 1}
('be6afaf', 'none', 'b4s1') -> ('cand', 'none', 'b4s1'): n=80 {('win', 'win'): 37, ('win', 'loss'): 11, ('loss', 'loss'): 24, ('win', 'draw'): 6, ('draw', 'win'): 1, ('loss', 'win'): 1}
('be6afaf', 'none', 'diss1') -> ('cand', 'all-reverted', 'diss1'): n=80 {('win', 'win'): 58, ('loss', 'loss'): 21, ('draw', 'draw'): 1}
('be6afaf', 'none', 'diss1') -> ('cand', 'no-gate', 'diss1'): n=80 {('win', 'win'): 42, ('win', 'loss'): 10, ('loss', 'loss'): 20, ('win', 'draw'): 6, ('draw', 'win'): 1, ('loss', 'win'): 1}
('be6afaf', 'none', 'diss1') -> ('cand', 'none', 'diss1'): n=80 {('win', 'win'): 42, ('win', 'loss'): 10, ('loss', 'loss'): 20, ('win', 'draw'): 6, ('draw', 'win'): 1, ('loss', 'win'): 1}
('be6afaf', 'none', 'wpns1') -> ('cand', 'all-reverted', 'wpns1'): n=80 {('win', 'win'): 54, ('loss', 'loss'): 25, ('draw', 'draw'): 1}
('be6afaf', 'none', 'wpns1') -> ('cand', 'no-gate', 'wpns1'): n=80 {('win', 'win'): 23, ('win', 'loss'): 29, ('loss', 'loss'): 24, ('win', 'draw'): 2, ('draw', 'win'): 1, ('loss', 'win'): 1}
('be6afaf', 'none', 'wpns1') -> ('cand', 'none', 'wpns1'): n=80 {('win', 'win'): 23, ('win', 'loss'): 29, ('loss', 'loss'): 24, ('win', 'draw'): 2, ('draw', 'win'): 1, ('loss', 'win'): 1}
('be6afaf', 'none', 'wpns2') -> ('cand', 'all-reverted', 'wpns2'): n=80 {('win', 'win'): 54, ('loss', 'loss'): 23, ('draw', 'draw'): 3}
('be6afaf', 'none', 'wpns2') -> ('cand', 'no-gate', 'wpns2'): n=80 {('win', 'win'): 25, ('win', 'loss'): 27, ('loss', 'loss'): 22, ('draw', 'draw'): 2, ('win', 'draw'): 2, ('draw', 'win'): 1, ('loss', 'win'): 1}
('be6afaf', 'none', 'wpns2') -> ('cand', 'none', 'wpns2'): n=80 {('win', 'win'): 25, ('win', 'loss'): 27, ('loss', 'loss'): 22, ('draw', 'draw'): 2, ('win', 'draw'): 2, ('draw', 'win'): 1, ('loss', 'win'): 1}
('be6afaf', 'none', 'wpns3') -> ('cand', 'all-reverted', 'wpns3'): n=80 {('win', 'win'): 54, ('loss', 'loss'): 23, ('draw', 'draw'): 3}
('be6afaf', 'none', 'wpns3') -> ('cand', 'no-gate', 'wpns3'): n=80 {('win', 'win'): 27, ('win', 'loss'): 27, ('loss', 'loss'): 22, ('draw', 'draw'): 2, ('draw', 'win'): 1, ('loss', 'win'): 1}
('be6afaf', 'none', 'wpns3') -> ('cand', 'none', 'wpns3'): n=80 {('win', 'win'): 27, ('win', 'loss'): 27, ('loss', 'loss'): 22, ('draw', 'draw'): 2, ('draw', 'win'): 1, ('loss', 'win'): 1}
('cand', 'all-reverted', 'b4s1') -> ('cand', 'no-gate', 'b4s1'): n=80 {('win', 'win'): 37, ('win', 'loss'): 11, ('loss', 'loss'): 24, ('win', 'draw'): 6, ('draw', 'win'): 1, ('loss', 'win'): 1}
('cand', 'all-reverted', 'b4s1') -> ('cand', 'none', 'b4s1'): n=80 {('win', 'win'): 37, ('win', 'loss'): 11, ('loss', 'loss'): 24, ('win', 'draw'): 6, ('draw', 'win'): 1, ('loss', 'win'): 1}
('cand', 'all-reverted', 'diss1') -> ('cand', 'no-gate', 'diss1'): n=80 {('win', 'win'): 42, ('win', 'loss'): 10, ('loss', 'loss'): 20, ('win', 'draw'): 6, ('draw', 'win'): 1, ('loss', 'win'): 1}
('cand', 'all-reverted', 'diss1') -> ('cand', 'none', 'diss1'): n=80 {('win', 'win'): 42, ('win', 'loss'): 10, ('loss', 'loss'): 20, ('win', 'draw'): 6, ('draw', 'win'): 1, ('loss', 'win'): 1}
('cand', 'all-reverted', 'wpns1') -> ('cand', 'no-gate', 'wpns1'): n=80 {('win', 'win'): 23, ('win', 'loss'): 29, ('loss', 'loss'): 24, ('win', 'draw'): 2, ('draw', 'win'): 1, ('loss', 'win'): 1}
('cand', 'all-reverted', 'wpns1') -> ('cand', 'none', 'wpns1'): n=80 {('win', 'win'): 23, ('win', 'loss'): 29, ('loss', 'loss'): 24, ('win', 'draw'): 2, ('draw', 'win'): 1, ('loss', 'win'): 1}
('cand', 'all-reverted', 'wpns2') -> ('cand', 'no-gate', 'wpns2'): n=80 {('win', 'win'): 25, ('win', 'loss'): 27, ('loss', 'loss'): 22, ('draw', 'draw'): 2, ('win', 'draw'): 2, ('draw', 'win'): 1, ('loss', 'win'): 1}
('cand', 'all-reverted', 'wpns2') -> ('cand', 'none', 'wpns2'): n=80 {('win', 'win'): 25, ('win', 'loss'): 27, ('loss', 'loss'): 22, ('draw', 'draw'): 2, ('win', 'draw'): 2, ('draw', 'win'): 1, ('loss', 'win'): 1}
('cand', 'all-reverted', 'wpns3') -> ('cand', 'no-gate', 'wpns3'): n=80 {('win', 'win'): 27, ('win', 'loss'): 27, ('loss', 'loss'): 22, ('draw', 'draw'): 2, ('draw', 'win'): 1, ('loss', 'win'): 1}
('cand', 'all-reverted', 'wpns3') -> ('cand', 'none', 'wpns3'): n=80 {('win', 'win'): 27, ('win', 'loss'): 27, ('loss', 'loss'): 22, ('draw', 'draw'): 2, ('draw', 'win'): 1, ('loss', 'win'): 1}
('cand', 'no-gate', 'b4s1') -> ('cand', 'none', 'b4s1'): n=80 {('win', 'win'): 39, ('loss', 'loss'): 35, ('draw', 'draw'): 6}
('cand', 'no-gate', 'diss1') -> ('cand', 'none', 'diss1'): n=80 {('win', 'win'): 44, ('loss', 'loss'): 30, ('draw', 'draw'): 6}
('cand', 'no-gate', 'wpns1') -> ('cand', 'none', 'wpns1'): n=80 {('win', 'win'): 25, ('loss', 'loss'): 53, ('draw', 'draw'): 2}
('cand', 'no-gate', 'wpns2') -> ('cand', 'none', 'wpns2'): n=80 {('win', 'win'): 27, ('loss', 'loss'): 49, ('draw', 'draw'): 4}
('cand', 'no-gate', 'wpns3') -> ('cand', 'none', 'wpns3'): n=80 {('win', 'win'): 29, ('loss', 'loss'): 49, ('draw', 'draw'): 2}
```

## G. Scripted-bot loops over every development start (tools.pt7_spk_survey reused, spk1 added; evaluation.pt7_p1_loops)
```
baseline-weapon-spk1 {'runs': 156, 'max_sweeps': 513, 'over150': 2, 'sweeps': 1282, 'lunges': 519, 'kd': 625, 'landed': 303, 'taken': 117, 'kd20': 2, 'draws': 33}
baseline-weapon-spk2 {'runs': 156, 'max_sweeps': 194, 'over150': 3, 'sweeps': 941, 'lunges': 204, 'kd': 352, 'landed': 295, 'taken': 114, 'kd20': 1, 'draws': 35}
baseline-weapon-spk3 {'runs': 156, 'max_sweeps': 138, 'over150': 0, 'sweeps': 586, 'lunges': 210, 'kd': 131, 'landed': 293, 'taken': 118, 'kd20': 0, 'draws': 34}

spotlight (sweeps lunges kd landed taken min_kd_gap result reason frames)
V7-7 B standin baseline-weapon-spk1 (14, 24, 0, 0, 3, 0, 'won:A', 'won:A', 842)
V7-7 B standin baseline-weapon-spk2 (185, 0, 0, 0, 1, 0, 'draw:time_up', 'draw:time_up', 3600)
V7-7 B standin baseline-weapon-spk3 (138, 0, 0, 0, 1, 0, 'draw:time_up', 'draw:time_up', 3600)
V7-7 B b4 baseline-weapon-spk1 (457, 4, 235, 1, 1, 12, 'draw:time_up', 'draw:time_up', 3600)
V7-7 B b4 baseline-weapon-spk2 (12, 1, 11, 1, 3, 18, 'won:A', 'won:A', 435)
V7-7 B b4 baseline-weapon-spk3 (4, 1, 3, 1, 3, 24, 'won:A', 'won:A', 303)
V7-8 A standin baseline-weapon-spk1 (30, 49, 0, 0, 1, 0, 'draw:time_up', 'draw:time_up', 3600)
V7-8 A standin baseline-weapon-spk2 (182, 1, 0, 0, 1, 0, 'draw:time_up', 'draw:time_up', 3600)
V7-8 A standin baseline-weapon-spk3 (137, 1, 0, 0, 1, 0, 'draw:time_up', 'draw:time_up', 3600)
V7-8 A b4 baseline-weapon-spk1 (0, 1, 0, 0, 3, 0, 'won:B', 'won:B', 165)
V7-8 A b4 baseline-weapon-spk2 (0, 1, 0, 0, 3, 0, 'won:B', 'won:B', 165)
V7-8 A b4 baseline-weapon-spk3 (0, 1, 0, 0, 3, 0, 'won:B', 'won:B', 165)
```
