| opponent | games | W/L/D | win rate (all rows) | win rate (32 distinct starts) | configs where seeds changed result |
| --- | --- | --- | --- | --- | --- |
| tr2 | 160 | 62/98/0 | 62/160 = 38.8% [31.5, 46.5] | 12/32 = 37.5% [22.9, 54.7] (mean fraction 12.4) | 6 of 32 |
| spk4 | 160 | 70/90/0 | 70/160 = 43.8% [36.3, 51.5] | 14/32 = 43.8% [28.2, 60.7] (mean fraction 14.0) | 2 of 32 |
| b4 | 160 | 62/98/0 | 62/160 = 38.8% [31.5, 46.5] | 12/32 = 37.5% [22.9, 54.7] (mean fraction 12.4) | 2 of 32 |
| dis | 160 | 70/90/0 | 70/160 = 43.8% [36.3, 51.5] | 14/32 = 43.8% [28.2, 60.7] (mean fraction 14.0) | 0 of 32 |
| lurk | 160 | 32/128/0 | 32/160 = 20.0% [14.5, 26.9] | 6/32 = 18.8% [8.9, 35.3] (mean fraction 6.4) | 6 of 32 |

| opponent | kicker seat | games | wins | kick attempts | knockdowns of the rival | knockdown / attempt | guard knockdowns | disarms by kick | disarms other | damage after kick (60 f) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tr2 | A | 80 | 30 | 55 | 14 | 14/55 = 25.5% [15.8, 38.3] | 40 | 0 | 0 | 11 |
| tr2 | B | 80 | 32 | 52 | 11 | 11/52 = 21.2% [12.2, 34.0] | 40 | 0 | 0 | 18 |
| tr2 | both | 160 | 62 | 107 | 25 | 25/107 = 23.4% [16.4, 32.2] | 80 | 0 | 0 | 29 |
| spk4 | A | 80 | 35 | 50 | 5 | 5/50 = 10.0% [4.3, 21.4] | 45 | 0 | 0 | 10 |
| spk4 | B | 80 | 35 | 50 | 5 | 5/50 = 10.0% [4.3, 21.4] | 45 | 0 | 0 | 10 |
| spk4 | both | 160 | 70 | 100 | 10 | 10/100 = 10.0% [5.5, 17.4] | 90 | 0 | 0 | 20 |
| b4 | A | 80 | 31 | 41 | 1 | 1/41 = 2.4% [0.4, 12.6] | 40 | 0 | 0 | 2 |
| b4 | B | 80 | 31 | 41 | 1 | 1/41 = 2.4% [0.4, 12.6] | 40 | 0 | 0 | 2 |
| b4 | both | 160 | 62 | 82 | 2 | 2/82 = 2.4% [0.7, 8.5] | 80 | 0 | 0 | 4 |
| dis | A | 80 | 35 | 40 | 5 | 5/40 = 12.5% [5.5, 26.1] | 35 | 0 | 0 | 0 |
| dis | B | 80 | 35 | 40 | 5 | 5/40 = 12.5% [5.5, 26.1] | 35 | 0 | 0 | 0 |
| dis | both | 160 | 70 | 80 | 10 | 10/80 = 12.5% [6.9, 21.5] | 70 | 0 | 0 | 0 |
| lurk | A | 80 | 16 | 98 | 11 | 11/98 = 11.2% [6.4, 19.0] | 66 | 0 | 0 | 7 |
| lurk | B | 80 | 16 | 91 | 6 | 6/91 = 6.6% [3.1, 13.6] | 65 | 0 | 0 | 2 |
| lurk | both | 160 | 32 | 189 | 17 | 17/189 = 9.0% [5.7, 13.9] | 131 | 0 | 0 | 9 |

Games with at least one rival knockdown, and of those how many the kicker won:
- tr2: 22 games with a rival knockdown, kicker won 18; without: 138 games, won 44
- spk4: 10 games with a rival knockdown, kicker won 10; without: 150 games, won 60
- b4: 2 games with a rival knockdown, kicker won 2; without: 158 games, won 60
- dis: 10 games with a rival knockdown, kicker won 0; without: 150 games, won 70
- lurk: 16 games with a rival knockdown, kicker won 6; without: 144 games, won 26

Damage window review (all five opponents, 160 x 5 rows each; total over the 64 rival knockdowns):
- window 12 frames: damage 6 (knockdowns 64)
- window 30 frames: damage 22 (knockdowns 64)
- window 60 frames: damage 62 (knockdowns 64)
- window 120 frames: damage 80 (knockdowns 64)
- window 600 frames: damage 93 (knockdowns 64)
