# Fair price backtest

Run on 8 December 2026 for milestone 3 of the value finder refinement. Every figure is in `reports/backtest/tables.md`, which `python -m backtest.report` rebuilds from the saved runs.

Labels used below: **[M]** measured in this backtest, **[S]** read from a named source, **[I]** my inference from the measurements, **[U]** not verified.

## What was tested

The new fair prices (rules v5 draft, milestone 2) were run over past matches the way a live scan would see them: only matches played before kick-off, at most a player's last 20 matches, the league's averages for the season so far, and Bet365's match odds from the day. Each fair chance was then set against what happened.

- **Player props:** 520 Premier League matches, all of 2025/26 and 2026/27 to 6 December 2026. Outcomes come from FPL Core Insights, a different source from the FBref match logs the constants were measured on [S: github.com/olbauday/FPL-Core-Insights]. Odds and referees come from football-data.co.uk [S].
- **Team props:** 7,268 matches in 22 divisions, 2025/26 and August 2026, from the football-data.co.uk mirror [S].
- **Constants:** re-measured without the test seasons, so the test is not marking its own homework. The constants the skill ships give the same answers to within 0.03 points, because they were measured almost entirely on earlier seasons [M].
- **Compared against:** the rules v4 arithmetic and a bare position (or league) average, on the same lines.

Pass mark, fixed before any result was seen: predictions are sorted into ten bins by fair chance. A bin passes if predicted and observed are within 2 points (bins of 2,100 lines or more) or within two standard errors (smaller bins). "Do not trust" if a bin holding a tenth of the lines misses by more than 3 points; "trust" if every bin passes; otherwise "caution". Errors treat a match as one unit, since lines in one match move together.

A positive gap below means the bet landed more often than the fair price said (the fair price was too long); negative means it landed less often.

## Player props, Premier League

### New prices against the old ones

Starters, the player's own count, same lines for every model. Log loss is the score for how well the chances describe what happened; lower is better [M].

| Stat | Lines | New: gap | New: log loss | v4: gap | v4: log loss | Position average: log loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shots | 40,624 | +0.28 | 0.396 | +0.74 | 0.399 | 0.426 |
| Shots on target | 30,468 | -0.13 | 0.268 | +0.48 | 0.268 | 0.275 |
| Fouls | 30,468 | +0.52 | 0.493 | -1.31 | 0.500 | 0.508 |
| Fouls won | 30,468 | +0.61 | 0.468 | -1.02 | 0.481 | 0.503 |
| Tackles (2025/26 only) | 29,820 | -1.11 | 0.480 | -1.15 | 0.485 | 0.501 |

The new prices are better than v4 on four stats and level on shots on target. The gain is largest on fouls and fouls won, where v4 over-shrank players toward the average. Standard errors on the gaps are 0.2 to 0.4 points.

The match adjustment (opponent, venue, match odds) matters for shots: log loss is 0.402 without it and 0.396 with it. On the other stats it moves the score by 0.001 or less, and tackles have no match adjustment at all. The match-odds part on its own moves no stat by more than 0.001 [M]. So most of the improvement over v4 comes from the player's own rate and his minutes, not from the match.

### Verdict by stat and kind of bet

Both test seasons pooled [M].

| Stat | Starter, own count | Starter, replacement's count added | Substitute who came on |
| --- | --- | --- | --- |
| Fouls | trust (+0.5) | trust (0.0) | trust (-1.0) |
| Fouls won | trust (+0.5) | caution (0.0) | trust (-0.3) |
| Shots | caution (+0.3) | trust (+0.3) | caution (-0.1) |
| Shots on target | caution (-0.1) | caution (-0.2) | caution (-0.3) |
| Tackles | caution (-1.1) | caution (-1.5) | trust (-0.9) |
| Cards | caution (+1.8) | do not trust (+2.1) | trust (+1.0) |

What sits behind the cautions:

- **Shots and shots on target:** the middle of the range is accurate. The miss is at the short end: where the fair chance was over 90% for shots, the bet landed 88.6% of the time against 92.5% predicted (437 lines); for shots on target the 60 to 70% bin landed 59% against 64% (466 lines) [M]. Short-priced overs are slightly over-rated.
- **Tackles:** over-predicted by about a point across the range, and the test covers one season only because the 2026/27 source has no tackle counts [M].
- **Cards:** under-predicted by about two points across the range. A card bet at a fair chance of 20 to 30% landed 26.5% of the time against 21.7% predicted [M].
- **Replacement's count:** who replaced whom is reconstructed. Where the source's entry and exit minutes are usable they are used; in 2025/26 most read zero, so there the pairing is worked out from minutes played (a starter and his replacement add up to a full match). About 97% of starters who went off are paired with someone; the column is still an approximation [M, I].

### This season is running hot, and no model saw it coming

| Stat | 2025/26 gap | 2026/27 gap |
| --- | ---: | ---: |
| Shots | -0.80 | +3.20 |
| Shots on target | -0.49 | +0.81 |
| Fouls | -0.06 | +1.95 |
| Fouls won | -0.35 | +2.88 |
| Cards | +1.76 | +1.96 |

Premier League matches in 2026/27 have averaged 27.6 shots and 23.5 fouls against 25.0 and 21.6 last season, about 10% and 8% more, in both data sources [M]. The player prices do not pick this up: a player's rate is anchored to last season and his position's long-run average, and the match adjustment is relative to the league, so a rise across the whole league passes through only slowly. Rules v4 and the position average show the same jump between the two seasons (shots: v4 from -0.3 to +3.6, position average from 0.0 to +5.2) [M].

Judged on 2026/27 alone the verdict for shots, fouls won and cards would be "do not trust", and for fouls and shots on target "caution" [M]. The direction matters: overs have been landing more often than the fair price says. A scan that backs overs is therefore being conservative, and one that backs unders on these stats would be over-rating them [I].

The fix is a league-level adjustment (this season's league average against the level the player's rate was learned at). It is not applied here, because fitting it on the same matches would be tuning to the test. It should go into the next version and be checked on matches played after today [I].

## Team props by league tier

New prices against v4, all 7,268 matches [M]:

| Stat | New: log loss | v4: log loss | League average: log loss | New: gap | v4: gap |
| --- | ---: | ---: | ---: | ---: | ---: |
| Shots | 0.523 | 0.533 | 0.579 | +1.24 | +0.15 |
| Shots on target | 0.578 | 0.589 | 0.618 | +1.05 | +0.31 |
| Corners | 0.601 | 0.614 | 0.631 | +0.72 | -0.09 |
| Fouls | 0.588 | 0.619 | 0.622 | +1.45 | +1.73 |
| Yellow cards | 0.506 | 0.525 | 0.512 | -0.55 | +1.85 |

The new prices rank matches better in every stat and every tier. They also sit about a point too low on overs for shots, shots on target and fouls, which v4 did not [M].

Verdict by tier (gap in brackets) [M]:

| Tier | Matches | Shots | Shots on target | Corners | Fouls | Yellow cards |
| --- | ---: | --- | --- | --- | --- | --- |
| Top five leagues | 1,790 | trust (+0.9) | trust (+0.6) | trust (+0.2) | caution (+1.2) | caution (+0.3) |
| Other top divisions | 1,777 | trust (+0.5) | do not trust (-0.7) | trust (+0.8) | do not trust (+3.2) | trust (-0.8) |
| Championship | 576 | do not trust (+2.4) | do not trust (+3.0) | caution (+0.4) | caution (-0.4) | trust (-0.4) |
| English League One, Two, National | 1,115 | do not trust (+2.8) | do not trust (+2.8) | trust (+1.8) | trust (+0.6) | caution (-0.8) |
| Other second tiers | 1,449 | do not trust (+1.3) | do not trust (+2.2) | do not trust (+0.9) | caution (+0.2) | do not trust (-0.8) |
| Scottish lower divisions | 561 | do not trust (+0.3) | do not trust (0.0) | trust (-0.1) | do not trust (+3.5) | trust (-1.3) |

Reading it:

- **Top five leagues:** shots, shots on target and corners pass. Fouls and yellow cards are close but have one bin each outside tolerance.
- **English lower divisions:** shots and shots on target overs land 2.4 to 3.0 points more often than priced. Most of that comes from the match-odds adjustment, which was measured on six higher leagues: without it the shots on target gap in the Championship falls from +3.0 to +1.2, and in League One and below from +2.8 to +0.4 [M]. The adjustment still improves the ranking there, so the remedy is to re-measure its level for lower tiers, not to drop it [I].
- **Every "do not trust" failure is more than two standard errors**, so none can be put down to a small sample, though several rest on a single bin: the Scottish and "other second tiers" verdicts for shots and corners are overall gaps under one point with one bin of about 1,500 lines out by 3 to 4 points [M].
- **Where the gap is positive, the prices are safe for overs and unsafe for unders** [I].
- **Verdicts near a threshold are fragile.** Three cells changed when two small faults in the test were fixed on 8 December (below): shots on target in other top divisions went from caution to do not trust on one bin at -3.2, Championship fouls from trust to caution, League One and Two corners from caution to trust. None of the overall gaps moved by more than 0.1 [M].

## What this does not show

- Player props outside the Premier League are **not checked**. No free player-by-match data with shots and tackles exists below the top five leagues, and this run covered only England's top division [S: milestone 3 plan; I].
- Positions for 2026/27 are each player's usual position from 2025/26, because the newer source has no lineups. Where a player had none, a coarse position was used (about a quarter of starters) [M].
- A calibrated price is necessary for value, not sufficient. Whether these prices beat the bookmakers' is the subject of the next section.
