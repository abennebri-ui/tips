# Fair price backtest: tables

Gaps are observed minus predicted, in percentage points; a positive gap means the bet landed more often than the fair price said. Standard errors treat a match as one unit. Written by `python -m backtest.report`.

## Premier League player props

### Starters, own count: every model on the same lines

| stat | model | n | matches | predicted | observed | gap | se | log_loss |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fouls | new | 30,468 | 520 | 30.56 | 31.08 | 0.52 | 0.31 | 0.493 |
| fouls | new_no_factor | 30,468 | 520 | 31.32 | 31.08 | -0.24 | 0.32 | 0.494 |
| fouls | new_no_odds | 30,468 | 520 | 31.04 | 31.08 | 0.04 | 0.31 | 0.492 |
| fouls | position | 30,468 | 520 | 33.57 | 31.08 | -2.49 | 0.32 | 0.508 |
| fouls | v4 | 30,468 | 520 | 32.39 | 31.08 | -1.31 | 0.32 | 0.500 |
| fouls_won | new | 30,468 | 520 | 29.17 | 29.78 | 0.61 | 0.30 | 0.468 |
| fouls_won | new_no_factor | 30,468 | 520 | 29.96 | 29.78 | -0.18 | 0.30 | 0.468 |
| fouls_won | new_no_odds | 30,468 | 520 | 29.61 | 29.78 | 0.17 | 0.30 | 0.468 |
| fouls_won | position | 30,468 | 520 | 31.65 | 29.78 | -1.87 | 0.31 | 0.503 |
| fouls_won | v4 | 30,468 | 520 | 30.80 | 29.78 | -1.02 | 0.31 | 0.481 |
| shots | new | 40,624 | 520 | 25.90 | 26.18 | 0.28 | 0.30 | 0.396 |
| shots | new_no_factor | 40,624 | 520 | 25.90 | 26.18 | 0.28 | 0.32 | 0.402 |
| shots | new_no_odds | 40,624 | 520 | 25.85 | 26.18 | 0.33 | 0.31 | 0.397 |
| shots | position | 40,624 | 520 | 24.81 | 26.18 | 1.38 | 0.32 | 0.426 |
| shots | v4 | 40,624 | 520 | 25.44 | 26.18 | 0.74 | 0.31 | 0.399 |
| sot | new | 30,468 | 520 | 12.18 | 12.06 | -0.13 | 0.20 | 0.268 |
| sot | new_no_factor | 30,468 | 520 | 12.10 | 12.06 | -0.05 | 0.20 | 0.269 |
| sot | new_no_odds | 30,468 | 520 | 12.21 | 12.06 | -0.16 | 0.20 | 0.268 |
| sot | position | 30,468 | 520 | 11.05 | 12.06 | 1.00 | 0.20 | 0.275 |
| sot | v4 | 30,468 | 520 | 11.58 | 12.06 | 0.48 | 0.20 | 0.268 |
| tackles | new | 29,820 | 380 | 36.46 | 35.35 | -1.11 | 0.38 | 0.480 |
| tackles | new_no_factor | 29,820 | 380 | 36.46 | 35.35 | -1.11 | 0.38 | 0.480 |
| tackles | new_no_odds | 29,820 | 380 | 36.46 | 35.35 | -1.11 | 0.38 | 0.480 |
| tackles | position | 29,820 | 380 | 36.81 | 35.35 | -1.47 | 0.39 | 0.501 |
| tackles | v4 | 29,820 | 380 | 36.50 | 35.35 | -1.15 | 0.38 | 0.485 |

### New prices by line (starters, own count)

| stat | line | n | matches | predicted | observed | gap | se | log_loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| card | 0.50 | 10,195 | 517 | 14.46 | 16.27 | 1.81 | 0.38 | 0.437 |
| fouls | 0.50 | 10,388 | 520 | 58.45 | 59.64 | 1.18 | 0.49 | 0.656 |
| fouls | 1.50 | 10,388 | 520 | 24.84 | 25.18 | 0.35 | 0.43 | 0.543 |
| fouls | 2.50 | 10,388 | 520 | 8.61 | 8.52 | -0.09 | 0.26 | 0.280 |
| fouls_won | 0.50 | 10,388 | 520 | 55.00 | 56.03 | 1.03 | 0.48 | 0.636 |
| fouls_won | 1.50 | 10,388 | 520 | 23.74 | 24.63 | 0.89 | 0.41 | 0.509 |
| fouls_won | 2.50 | 10,388 | 520 | 8.86 | 8.49 | -0.37 | 0.26 | 0.260 |
| shots | 0.50 | 10,388 | 520 | 56.09 | 57.20 | 1.11 | 0.56 | 0.595 |
| shots | 1.50 | 10,388 | 520 | 28.08 | 28.63 | 0.55 | 0.44 | 0.495 |
| shots | 2.50 | 10,388 | 520 | 13.28 | 13.28 | 0.01 | 0.32 | 0.321 |
| shots | 3.50 | 10,388 | 520 | 6.00 | 5.44 | -0.56 | 0.22 | 0.174 |
| sot | 0.50 | 10,388 | 520 | 27.51 | 28.04 | 0.53 | 0.40 | 0.529 |
| sot | 1.50 | 10,388 | 520 | 7.15 | 6.64 | -0.51 | 0.24 | 0.211 |
| sot | 2.50 | 10,388 | 520 | 1.78 | 1.35 | -0.43 | 0.12 | 0.062 |
| tackles | 0.50 | 7,596 | 380 | 70.62 | 69.97 | -0.65 | 0.52 | 0.565 |
| tackles | 1.50 | 7,596 | 380 | 42.00 | 41.13 | -0.87 | 0.58 | 0.613 |
| tackles | 2.50 | 7,596 | 380 | 22.24 | 20.41 | -1.84 | 0.47 | 0.458 |
| tackles | 3.50 | 7,596 | 380 | 10.81 | 9.60 | -1.22 | 0.33 | 0.285 |

### Verdict by stat and kind of bet (new prices)

| stat | bet | n | matches | gap | se | largest miss in a bin holding a tenth of the lines | verdict | note |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- | --- |
| card | starter | 10,195 | 517 | 1.81 | 0.38 | 10% to 20%: +1.7 (se 0.4) | caution |  |
| card | starter, replacement counts | 10,193 | 517 | 2.09 | 0.41 | 20% to 30%: +3.4 (se 0.9) | do not trust |  |
| card | substitute | 4,287 | 517 | 0.96 | 0.38 | 0% to 10%: +1.0 (se 0.4) | trust |  |
| fouls | starter | 31,164 | 520 | 0.48 | 0.31 | 10% to 20%: +1.1 (se 0.5) | trust |  |
| fouls | starter, replacement counts | 31,164 | 520 | 0.04 | 0.33 | 60% to 70%: -1.0 (se 0.8) | trust |  |
| fouls | substitute | 13,095 | 520 | -1.00 | 0.32 | 0% to 10%: -1.3 (se 0.2) | trust |  |
| fouls_won | starter | 31,164 | 520 | 0.52 | 0.30 | 20% to 30%: +1.3 (se 0.7) | trust |  |
| fouls_won | starter, replacement counts | 31,164 | 520 | -0.02 | 0.32 | 20% to 30%: +0.7 (se 0.7) | caution |  |
| fouls_won | substitute | 13,095 | 520 | -0.32 | 0.29 | 20% to 30%: -1.2 (se 1.0) | trust |  |
| shots | starter | 41,552 | 520 | 0.28 | 0.30 | 10% to 20%: +0.6 (se 0.5) | caution |  |
| shots | starter, replacement counts | 41,552 | 520 | 0.33 | 0.32 | 0% to 10%: +0.5 (se 0.2) | trust |  |
| shots | substitute | 17,460 | 520 | -0.12 | 0.27 | 10% to 20%: -1.3 (se 0.7) | caution |  |
| sot | starter | 31,164 | 520 | -0.14 | 0.19 | 10% to 20%: +0.4 (se 0.5) | caution |  |
| sot | starter, replacement counts | 31,164 | 520 | -0.20 | 0.21 | 10% to 20%: +0.3 (se 0.5) | caution |  |
| sot | substitute | 13,095 | 520 | -0.29 | 0.19 | 10% to 20%: +0.3 (se 0.8) | caution |  |
| tackles | starter | 30,384 | 380 | -1.14 | 0.38 | 30% to 40%: -1.9 (se 0.9) | caution |  |
| tackles | starter, replacement counts | 30,384 | 380 | -1.47 | 0.40 | 20% to 30%: -2.5 (se 0.8) | caution |  |
| tackles | substitute | 12,516 | 380 | -0.87 | 0.33 | 0% to 10%: -0.9 (se 0.2) | trust |  |

### New prices by season (starters, own count)

| stat | season | n | matches | predicted | observed | gap | se | log_loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| card | 2026 | 7,403 | 377 | 14.13 | 15.89 | 1.76 | 0.46 | 0.431 |
| card | 2027 | 2,792 | 140 | 15.34 | 17.30 | 1.96 | 0.69 | 0.454 |
| fouls | 2026 | 22,788 | 380 | 30.69 | 30.62 | -0.06 | 0.36 | 0.489 |
| fouls | 2027 | 8,376 | 140 | 30.50 | 32.45 | 1.95 | 0.58 | 0.505 |
| fouls_won | 2026 | 22,788 | 380 | 29.47 | 29.11 | -0.35 | 0.35 | 0.462 |
| fouls_won | 2027 | 8,376 | 140 | 28.48 | 31.36 | 2.88 | 0.58 | 0.485 |
| shots | 2026 | 30,384 | 380 | 25.96 | 25.16 | -0.80 | 0.35 | 0.390 |
| shots | 2027 | 11,168 | 140 | 25.60 | 28.80 | 3.20 | 0.50 | 0.415 |
| sot | 2026 | 22,788 | 380 | 12.31 | 11.82 | -0.49 | 0.22 | 0.264 |
| sot | 2027 | 8,376 | 140 | 11.71 | 12.52 | 0.81 | 0.41 | 0.278 |
| tackles | 2026 | 30,384 | 380 | 36.42 | 35.28 | -1.14 | 0.38 | 0.480 |

### Predicted against observed in ten bins (starters, own count)

| stat | bin | n | predicted | observed | gap | se |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| card | 0% to 10% | 1,290 | 8.62 | 9.15 | 0.52 | 0.78 |
| card | 10% to 20% | 8,046 | 14.63 | 16.32 | 1.69 | 0.42 |
| card | 20% to 30% | 859 | 21.69 | 26.54 | 4.85 | 1.47 |
| fouls | 0% to 10% | 7,709 | 5.48 | 6.19 | 0.71 | 0.28 |
| fouls | 10% to 20% | 5,928 | 14.64 | 15.76 | 1.12 | 0.46 |
| fouls | 20% to 30% | 4,101 | 24.73 | 23.95 | -0.78 | 0.66 |
| fouls | 30% to 40% | 2,808 | 34.69 | 34.94 | 0.25 | 0.92 |
| fouls | 40% to 50% | 2,414 | 45.12 | 46.77 | 1.65 | 1.02 |
| fouls | 50% to 60% | 3,239 | 55.11 | 56.13 | 1.02 | 0.88 |
| fouls | 60% to 70% | 3,213 | 64.69 | 64.83 | 0.14 | 0.81 |
| fouls | 70% to 80% | 1,488 | 73.73 | 72.31 | -1.42 | 1.15 |
| fouls | 80% to 90% | 258 | 82.87 | 81.78 | -1.09 | 2.45 |
| fouls | 90% to 100% | 6 | 90.82 | 83.33 | -7.48 | 16.54 |
| fouls_won | 0% to 10% | 8,832 | 4.54 | 5.07 | 0.54 | 0.24 |
| fouls_won | 10% to 20% | 5,446 | 14.48 | 14.84 | 0.36 | 0.47 |
| fouls_won | 20% to 30% | 3,874 | 24.87 | 26.12 | 1.25 | 0.67 |
| fouls_won | 30% to 40% | 3,289 | 34.77 | 35.88 | 1.11 | 0.79 |
| fouls_won | 40% to 50% | 2,635 | 44.88 | 44.63 | -0.25 | 1.01 |
| fouls_won | 50% to 60% | 2,382 | 55.02 | 56.21 | 1.20 | 1.04 |
| fouls_won | 60% to 70% | 2,549 | 64.93 | 65.40 | 0.47 | 0.95 |
| fouls_won | 70% to 80% | 1,616 | 74.24 | 73.58 | -0.67 | 1.10 |
| fouls_won | 80% to 90% | 502 | 83.72 | 81.27 | -2.44 | 1.80 |
| fouls_won | 90% to 100% | 39 | 91.99 | 87.18 | -4.81 | 5.17 |
| shots | 0% to 10% | 16,640 | 3.24 | 3.58 | 0.34 | 0.17 |
| shots | 10% to 20% | 5,927 | 14.65 | 15.24 | 0.59 | 0.47 |
| shots | 20% to 30% | 4,060 | 24.75 | 25.37 | 0.62 | 0.71 |
| shots | 30% to 40% | 3,582 | 34.96 | 35.29 | 0.33 | 0.81 |
| shots | 40% to 50% | 3,090 | 44.82 | 45.05 | 0.23 | 0.94 |
| shots | 50% to 60% | 2,558 | 54.71 | 54.81 | 0.10 | 1.05 |
| shots | 60% to 70% | 1,965 | 64.85 | 66.11 | 1.26 | 1.09 |
| shots | 70% to 80% | 1,746 | 74.90 | 72.85 | -2.05 | 1.20 |
| shots | 80% to 90% | 1,547 | 84.75 | 85.07 | 0.32 | 0.96 |
| shots | 90% to 100% | 437 | 92.53 | 88.56 | -3.97 | 1.68 |
| sot | 0% to 10% | 19,358 | 2.39 | 2.62 | 0.24 | 0.12 |
| sot | 10% to 20% | 5,068 | 14.58 | 14.96 | 0.38 | 0.49 |
| sot | 20% to 30% | 2,472 | 24.37 | 22.21 | -2.16 | 0.82 |
| sot | 30% to 40% | 1,490 | 34.87 | 33.69 | -1.18 | 1.29 |
| sot | 40% to 50% | 1,231 | 44.76 | 45.33 | 0.57 | 1.35 |
| sot | 50% to 60% | 963 | 54.64 | 52.13 | -2.51 | 1.66 |
| sot | 60% to 70% | 466 | 63.92 | 59.01 | -4.91 | 2.32 |
| sot | 70% to 80% | 90 | 73.75 | 77.78 | 4.03 | 4.05 |
| sot | 80% to 90% | 26 | 83.71 | 80.77 | -2.94 | 7.72 |
| tackles | 0% to 10% | 6,083 | 4.95 | 4.31 | -0.64 | 0.30 |
| tackles | 10% to 20% | 5,224 | 14.73 | 13.76 | -0.97 | 0.48 |
| tackles | 20% to 30% | 3,588 | 25.20 | 24.41 | -0.78 | 0.74 |
| tackles | 30% to 40% | 3,292 | 34.60 | 32.69 | -1.91 | 0.87 |
| tackles | 40% to 50% | 2,346 | 44.88 | 42.46 | -2.43 | 1.04 |
| tackles | 50% to 60% | 2,619 | 54.91 | 54.60 | -0.30 | 0.99 |
| tackles | 60% to 70% | 2,338 | 65.10 | 64.93 | -0.17 | 1.00 |
| tackles | 70% to 80% | 2,354 | 75.04 | 73.19 | -1.85 | 0.91 |
| tackles | 80% to 90% | 2,083 | 84.05 | 82.05 | -2.00 | 0.79 |
| tackles | 90% to 100% | 457 | 92.33 | 89.50 | -2.83 | 1.40 |

## Team props by league tier

### Every model on the same lines, all tiers

| stat | model | n | matches | predicted | observed | gap | se | log_loss |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| corners | league | 58,144 | 7,268 | 44.59 | 44.23 | -0.35 | 0.29 | 0.630 |
| corners | new | 58,144 | 7,268 | 43.51 | 44.23 | 0.72 | 0.29 | 0.601 |
| corners | new_no_odds | 58,144 | 7,268 | 43.81 | 44.23 | 0.42 | 0.29 | 0.611 |
| corners | v4 | 58,144 | 7,268 | 44.32 | 44.23 | -0.08 | 0.29 | 0.614 |
| fouls | league | 72,680 | 7,268 | 57.20 | 54.61 | -2.59 | 0.34 | 0.622 |
| fouls | new | 72,680 | 7,268 | 53.16 | 54.61 | 1.45 | 0.32 | 0.588 |
| fouls | new_no_odds | 72,680 | 7,268 | 53.73 | 54.61 | 0.88 | 0.33 | 0.588 |
| fouls | v4 | 72,680 | 7,268 | 52.89 | 54.61 | 1.72 | 0.33 | 0.619 |
| shots | league | 72,680 | 7,268 | 46.63 | 46.50 | -0.14 | 0.25 | 0.579 |
| shots | new | 72,680 | 7,268 | 45.26 | 46.50 | 1.24 | 0.24 | 0.523 |
| shots | new_no_odds | 72,680 | 7,268 | 45.42 | 46.50 | 1.08 | 0.24 | 0.532 |
| shots | v4 | 72,680 | 7,268 | 46.36 | 46.50 | 0.14 | 0.24 | 0.533 |
| sot | league | 58,144 | 7,268 | 50.38 | 50.08 | -0.31 | 0.30 | 0.618 |
| sot | new | 58,144 | 7,268 | 49.01 | 50.08 | 1.06 | 0.29 | 0.578 |
| sot | new_no_odds | 58,144 | 7,268 | 49.85 | 50.08 | 0.23 | 0.30 | 0.591 |
| sot | v4 | 58,144 | 7,268 | 49.77 | 50.08 | 0.31 | 0.30 | 0.590 |
| yellows | league | 58,144 | 7,268 | 50.40 | 49.23 | -1.16 | 0.27 | 0.512 |
| yellows | new | 58,144 | 7,268 | 49.78 | 49.23 | -0.55 | 0.27 | 0.506 |
| yellows | new_no_odds | 58,144 | 7,268 | 49.71 | 49.23 | -0.47 | 0.27 | 0.507 |
| yellows | v4 | 58,144 | 7,268 | 47.38 | 49.23 | 1.85 | 0.27 | 0.525 |

### Verdict by stat and league tier (new prices)

| stat | tier | n | matches | gap | se | largest miss in a bin holding a tenth of the lines | verdict | note |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- | --- |
| corners | Championship | 4,608 | 576 | 0.44 | 1.02 | 30% to 40%: -2.3 (se 1.6) | caution |  |
| corners | English League One, Two and National | 8,920 | 1,115 | 1.75 | 0.75 | 50% to 60%: +2.5 (se 1.3) | trust |  |
| corners | Other second tiers | 11,592 | 1,449 | 0.89 | 0.64 | 50% to 60%: +3.3 (se 1.1) | do not trust |  |
| corners | Other top divisions | 14,216 | 1,777 | 0.82 | 0.58 | 30% to 40%: +1.4 (se 1.0) | trust |  |
| corners | Scottish lower divisions | 4,488 | 561 | -0.13 | 1.15 | 50% to 60%: +1.3 (se 1.8) | trust |  |
| corners | Top five leagues | 14,320 | 1,790 | 0.20 | 0.59 | 30% to 40%: +1.1 (se 0.9) | trust |  |
| fouls | Championship | 5,760 | 576 | -0.41 | 1.11 | 10% to 20%: -1.4 (se 1.4) | caution |  |
| fouls | English League One, Two and National | 11,150 | 1,115 | 0.63 | 0.86 | 60% to 70%: +1.7 (se 1.2) | trust |  |
| fouls | Other second tiers | 14,490 | 1,449 | 0.17 | 0.69 | 80% to 90%: -1.0 (se 0.8) | caution |  |
| fouls | Other top divisions | 17,770 | 1,777 | 3.16 | 0.64 | 40% to 50%: +5.0 (se 1.1) | do not trust |  |
| fouls | Scottish lower divisions | 5,610 | 561 | 3.51 | 1.25 | 50% to 60%: +4.8 (se 1.7) | do not trust |  |
| fouls | Top five leagues | 17,900 | 1,790 | 1.24 | 0.67 | 70% to 80%: +1.9 (se 1.0) | caution |  |
| shots | Championship | 5,760 | 576 | 2.40 | 0.86 | 60% to 70%: +4.7 (se 1.8) | do not trust |  |
| shots | English League One, Two and National | 11,150 | 1,115 | 2.76 | 0.63 | 40% to 50%: +5.2 (se 1.4) | do not trust |  |
| shots | Other second tiers | 14,490 | 1,449 | 1.33 | 0.55 | 20% to 30%: +3.1 (se 1.1) | do not trust |  |
| shots | Other top divisions | 17,770 | 1,777 | 0.45 | 0.47 | 10% to 20%: +1.0 (se 0.8) | trust |  |
| shots | Scottish lower divisions | 5,610 | 561 | 0.31 | 0.83 | 20% to 30%: +3.9 (se 1.6) | do not trust |  |
| shots | Top five leagues | 17,900 | 1,790 | 0.91 | 0.48 | 50% to 60%: +2.1 (se 1.1) | trust |  |
| sot | Championship | 4,608 | 576 | 2.98 | 1.03 | 60% to 70%: +6.3 (se 1.8) | do not trust |  |
| sot | English League One, Two and National | 8,920 | 1,115 | 2.76 | 0.74 | 20% to 30%: +4.3 (se 1.2) | do not trust |  |
| sot | Other second tiers | 11,592 | 1,449 | 2.16 | 0.70 | 30% to 40%: +3.6 (se 1.2) | do not trust |  |
| sot | Other top divisions | 14,216 | 1,777 | -0.74 | 0.58 | 40% to 50%: -3.2 (se 1.2) | do not trust |  |
| sot | Scottish lower divisions | 4,488 | 561 | 0.03 | 1.05 | 60% to 70%: -4.3 (se 2.0) | do not trust |  |
| sot | Top five leagues | 14,320 | 1,790 | 0.62 | 0.58 | 60% to 70%: +1.9 (se 1.1) | trust |  |
| yellows | Championship | 4,608 | 576 | -0.43 | 0.94 | 50% to 60%: +1.9 (se 2.0) | trust |  |
| yellows | English League One, Two and National | 8,920 | 1,115 | -0.76 | 0.65 | 30% to 40%: -2.2 (se 1.5) | caution |  |
| yellows | Other second tiers | 11,592 | 1,449 | -0.80 | 0.61 | 30% to 40%: -4.1 (se 1.3) | do not trust |  |
| yellows | Other top divisions | 14,216 | 1,777 | -0.83 | 0.56 | 80% to 90%: -1.4 (se 0.8) | trust |  |
| yellows | Scottish lower divisions | 4,488 | 561 | -1.30 | 0.99 | 20% to 30%: -2.6 (se 1.9) | trust |  |
| yellows | Top five leagues | 14,320 | 1,790 | 0.25 | 0.53 | 20% to 30%: +2.5 (se 1.1) | caution |  |

## Bookmaker prices against results

### What became of each pulled price

| book | bet | line not priced | name not matched | void: did not play | void: did not start |
| --- | ---: | ---: | ---: | ---: | ---: |
| Bet365 | 2,356 | 1 | 60 | 1,344 | 902 |
| Paddy Power | 2,385 | 1 | 0 | 16 | 0 |
| Sky Bet | 835 | 0 | 5 | 326 | 0 |

### Margin by bookmaker and whether he started

| book | role | n | matches | implied | observed | margin | se |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Bet365 | starter | 2,356 | 40 | 53.12 | 45.80 | 7.32 | 0.87 |
| Paddy Power | starter | 2,380 | 40 | 56.27 | 45.84 | 10.43 | 0.78 |
| Paddy Power | substitute | 5 | 2 | 63.37 | 0 | 63.37 | 0.10 |
| Sky Bet | starter | 591 | 20 | 57.40 | 44.50 | 12.90 | 1.44 |
| Sky Bet | substitute | 244 | 20 | 60.43 | 11.07 | 49.36 | 2.55 |

### Margin by bookmaker (starters)

| book | n | matches | implied | observed | margin | se |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Bet365 | 2,356 | 40 | 53.12 | 45.80 | 7.32 | 0.87 |
| Paddy Power | 2,380 | 40 | 56.27 | 45.84 | 10.43 | 0.78 |
| Sky Bet | 591 | 20 | 57.40 | 44.50 | 12.90 | 1.44 |

### Margin by bookmaker and stat (starters)

| book | stat | n | matches | implied | observed | margin | se |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Bet365 | fouls | 785 | 40 | 62.52 | 55.41 | 7.11 | 1.64 |
| Bet365 | shots | 785 | 40 | 58.11 | 49.68 | 8.43 | 1.58 |
| Bet365 | sot | 786 | 40 | 38.73 | 32.32 | 6.42 | 1.32 |
| Paddy Power | fouls | 796 | 40 | 65.39 | 55.53 | 9.86 | 1.57 |
| Paddy Power | shots | 795 | 40 | 63.15 | 49.56 | 13.59 | 1.53 |
| Paddy Power | sot | 789 | 40 | 40.13 | 32.32 | 7.81 | 1.18 |
| Sky Bet | fouls | 179 | 20 | 66.17 | 49.16 | 17.01 | 4.41 |
| Sky Bet | shots | 209 | 20 | 64.45 | 48.33 | 16.12 | 3.13 |
| Sky Bet | sot | 203 | 20 | 42.41 | 36.45 | 5.95 | 2.67 |

### Margin by bookmaker and price band (starters)

| book | band | n | matches | implied | observed | margin | se |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Bet365 | 1 to 1.5 | 529 | 40 | 74.00 | 63.71 | 10.29 | 1.85 |
| Bet365 | 1.5 to 2 | 887 | 40 | 59.57 | 53.55 | 6.02 | 1.54 |
| Bet365 | 2 to 3 | 532 | 40 | 44.33 | 36.65 | 7.67 | 1.98 |
| Bet365 | 3 and over | 408 | 40 | 23.47 | 17.65 | 5.82 | 1.70 |
| Paddy Power | 1 to 1.5 | 763 | 40 | 75.49 | 63.04 | 12.45 | 1.77 |
| Paddy Power | 1.5 to 2 | 835 | 40 | 59.99 | 49.22 | 10.77 | 1.37 |
| Paddy Power | 2 to 3 | 403 | 40 | 43.72 | 35.24 | 8.49 | 2.07 |
| Paddy Power | 3 and over | 379 | 40 | 22.71 | 15.04 | 7.67 | 1.56 |
| Sky Bet | 1 to 1.5 | 189 | 20 | 76.01 | 60.32 | 15.69 | 3.66 |
| Sky Bet | 1.5 to 2 | 222 | 20 | 60.29 | 42.34 | 17.95 | 2.45 |
| Sky Bet | 2 to 3 | 93 | 20 | 44.18 | 37.63 | 6.54 | 3.97 |
| Sky Bet | 3 and over | 87 | 18 | 23.72 | 22.99 | 0.74 | 3.53 |

### Margin of the best price anywhere (starters)

| stat | n | matches | implied | observed | margin | se |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| fouls | 796 | 40 | 57.08 | 55.53 | 1.55 | 1.58 |
| shots | 795 | 40 | 52.07 | 49.56 | 2.51 | 1.61 |
| sot | 796 | 40 | 34.26 | 32.29 | 1.98 | 1.24 |

### Price, fair chance and result by stat and line (starters)

| stat | line | n | matches | price implies | fair chance | observed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| fouls | 0.50 | 506 | 40 | 67.14 | 58.69 | 61.46 |
| fouls | 1.50 | 290 | 40 | 49.92 | 40.84 | 45.17 |
| shots | 0.50 | 455 | 40 | 55.37 | 46.57 | 49.01 |
| shots | 1.50 | 188 | 40 | 58.75 | 46.18 | 50.53 |
| shots | 2.50 | 131 | 40 | 56.74 | 42.03 | 48.85 |
| shots | 3.50 | 21 | 17 | 52.02 | 37.42 | 57.14 |
| sot | 0.50 | 783 | 40 | 36.50 | 29.95 | 32.31 |
| sot | 1.50 | 13 | 13 | 49.55 | 41.01 | 30.77 |

### Each chance scored on the same lines (starters)

| chance from | n | matches | predicted | observed | gap | se | log_loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| new fair price | 2,387 | 40 | 42.60 | 45.79 | 3.19 | 0.86 | 0.634 |
| bookmaker's own price, as it stands | 2,387 | 40 | 51.29 | 45.79 | -5.50 | 0.83 | 0.632 |
| best price anywhere, less the assumed margin | 2,387 | 40 | 44.46 | 45.79 | 1.33 | 0.82 | 0.624 |
| blend with 40% market weight | 2,387 | 40 | 43.34 | 45.79 | 2.45 | 0.84 | 0.627 |
| blend with 20% market weight | 2,387 | 40 | 42.97 | 45.79 | 2.82 | 0.85 | 0.630 |

### Results by the edge the fair price claimed (starters)

| edge claimed | n | matches | price implies | fair chance | observed | observed less fair | se | return per pound | return se |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| below -20% | 926 | 40 | 48.01 | 32.42 | 41.14 | 8.73 | 1.45 | -0.18 | 0.03 |
| -20% to -10% | 714 | 40 | 55.22 | 46.97 | 49.86 | 2.89 | 1.77 | -0.09 | 0.04 |
| -10% to 0% | 458 | 40 | 55.11 | 51.97 | 51.09 | -0.88 | 2.47 | -0.08 | 0.05 |
| 0% to 10% | 193 | 40 | 49.54 | 51.59 | 44.56 | -7.03 | 3.79 | -0.11 | 0.08 |
| 10% and over | 96 | 37 | 39.11 | 45.59 | 37.50 | -8.09 | 4.77 | -0.15 | 0.15 |

### Gate settings on the later half of the matches (starters)

| setting | bets a week (10 matches) | n | matches | expected | observed | se | return_per_pound | return_se | accepted |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 40% market weight, 3% threshold | 18 | 36 | 18 | 42.33 | 41.67 | 7.62 | -0.01 | 0.27 | True |
| 20% market weight, 5% threshold | 23.50 | 47 | 19 | 45.98 | 44.68 | 5.76 | 0.01 | 0.21 | True |

### Gate settings on every match (starters; includes the fitting half)

| setting | bets a week (10 matches) | n | matches | expected | observed | se | return_per_pound | return_se | accepted |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 40% market weight, 3% threshold | 22.75 | 91 | 36 | 41.87 | 37.36 | 4.82 | -0.16 | 0.15 | True |
| 20% market weight, 5% threshold | 28.50 | 114 | 39 | 44.77 | 38.60 | 4.08 | -0.14 | 0.13 | True |

Market weight fitted on the earlier half (1,193 lines): 0.98. Setting nearer to it: 40% market weight, 3% threshold. On the later half (1,194 lines) it is accepted by the rule. On every line together the fitted weight is 0.92 (not part of the rule: it has seen the lines it is scored on).

