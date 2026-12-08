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
- **Verdicts near a threshold are fragile.** Three cells changed when two small faults in the test were fixed on 8 December (the league average for the season so far counted same-day matches, and standard errors were not centred): shots on target in other top divisions went from caution to do not trust on one bin at -3.2, Championship fouls from trust to caution, League One and Two corners from caution to trust. None of the overall gaps moved by more than 0.1 [M].

## What this does not show

- Player props outside the Premier League are **not checked**. No free player-by-match data with shots and tackles exists below the top five leagues, and this run covered only England's top division [S: milestone 3 plan; I].
- Positions for 2026/27 are each player's usual position from 2025/26, because the newer source has no lineups. Where a player had none, a coarse position was used (about a quarter of starters) [M].
- A calibrated price is necessary for value, not sufficient. Whether these prices beat the bookmakers' is the subject of the next section.

## Bookmaker prices against results

### What was pulled

Prices StatsHub holds for 40 Premier League matches, 21 November to 6 December 2026: every player it lists, three stats (shots, shots on target, fouls committed), one line per player (the one priced nearest evens). 4,771 player lines in all [S: StatsHub `getPlayerStatsWithOdds`, pulled 8 December 2026]. Each price was then settled under that bookmaker's own substitute rule and set against the fair chance from the constants the skill ships.

| Bookmaker | Prices pulled | Bets that stood on a starter | What happened to the rest |
| --- | ---: | ---: | --- |
| Bet365 | 4,663 | 2,356 | 2,246 void (902 came on as a substitute, 1,344 did not play), 60 names not matched, 1 line not priced |
| Paddy Power | 2,402 | 2,380 | 16 did not play, 5 stood on substitutes |
| Sky Bet | 1,166 | 591 | 326 did not play, 244 stood on substitutes, 5 names not matched |

Limits of the sample, all of which matter for reading the results:

- **When each price was recorded is not known.** StatsHub returns the price it holds, with no time. Paddy Power has prices almost only for players who started, which suggests its prices were stored after line-ups; Bet365 and Sky Bet have prices for whole squads [M for the counts, I for the reading, U for the timing].
- **Sky Bet covers only the 20 matches from 1 to 6 December**, so its figures rest on half the sample [M].
- **One league, three stats, one line per player, 16 days.** Nothing here speaks to cards, tackles, fouls won, team props or other leagues.
- **The fair price was given the confirmed line-up.** A live scan before line-ups knows less, so this test flatters the fair price if anything [I].
- **Transcription.** The prices were copied out by helper agents. One match pulled twice gave 324 identical Bet365 and Paddy Power prices; one agent dropped Sky Bet prices on 9 rows (restored), and a direct call of my own confirmed the source and all 23 rows it covered. Sky Bet row counts elsewhere may be a little low; that cannot bias a margin [M, I].

### What the three bookmakers charge

Margin here is the chance the price implies less how often the bet landed, on starters, in points [M].

| Bookmaker | Bets | Price implies | Landed | Margin | Return per £1 backing every line |
| --- | ---: | ---: | ---: | ---: | ---: |
| Bet365 | 2,356 | 53.1% | 45.8% | 7.3 ± 0.9 | -£0.16 |
| Paddy Power | 2,380 | 56.3% | 45.8% | 10.4 ± 0.8 | -£0.20 |
| Sky Bet (20 matches) | 591 | 57.4% | 44.5% | 12.9 ± 1.4 | -£0.21 |
| Best price at any bookmaker StatsHub lists | 2,387 | 47.8% | 45.8% | 2.0 ± 0.8 | not measured |

By stat [M]:

| Bookmaker | Fouls | Shots | Shots on target |
| --- | ---: | ---: | ---: |
| Bet365 | 7.1 ± 1.6 | 8.4 ± 1.6 | 6.4 ± 1.3 |
| Paddy Power | 9.9 ± 1.6 | 13.6 ± 1.5 | 7.8 ± 1.2 |
| Sky Bet | 17.0 ± 4.4 | 16.1 ± 3.1 | 6.0 ± 2.7 |
| Best price anywhere | 1.6 ± 1.6 | 2.5 ± 1.6 | 2.0 ± 1.2 |

Reading it:

- **Bet365 is the cheapest of the three on every stat**, by 3 points over Paddy Power and about 5 over Sky Bet. Of the 2,387 lines, Bet365 had the best of the three prices on 1,633 (ties counted for Bet365), Paddy Power on 730, Sky Bet on 24 [M].
- **The three together sit well below the top of the market.** The best of the three prices averaged 6.7% below the best price StatsHub lists at any bookmaker [M]. That gap, not the model, is the first obstacle: the best of the three implies 51.3% where the top of the market implies 47.8% and 45.8% landed, so a bet at these three books starts 3.5 points behind the top of the market and 5.5 behind the results.
- **Long prices cost the most per pound staked.** In points the margin is largest on short prices (Bet365: 10.3 points at odds under 1.5, 5.8 at 3 and over), but a point is worth more at long odds. Return per £1 by price [M]:

  | Odds | Bet365 | Paddy Power | Sky Bet | Best price anywhere |
  | --- | ---: | ---: | ---: | ---: |
  | Under 1.5 | -£0.14 ± 0.03 | -£0.16 ± 0.02 | -£0.21 ± 0.05 | +£0.04 ± 0.04 |
  | 1.5 to 2 | -£0.10 ± 0.03 | -£0.18 ± 0.02 | -£0.30 ± 0.04 | -£0.03 ± 0.03 |
  | 2 to 3 | -£0.18 ± 0.05 | -£0.20 ± 0.05 | -£0.15 ± 0.09 | -£0.06 ± 0.04 |
  | 3 and over | -£0.28 ± 0.08 | -£0.34 ± 0.07 | -£0.04 ± 0.14 | -£0.19 ± 0.08 |

  Bet365 is least expensive between 1.5 and 2. Sky Bet's long prices showed almost no margin on 87 bets, too few to act on. The best price anywhere is close to fair below 2 and well short of fair at 3 and over, so a single assumed margin on the anchor is wrong in shape: it should rise with the price [M, I].
- **Shots on target carries the least margin** at all three, shots the most [M].
- **The best price anywhere carried about 2 points, roughly 4% of the implied chance.** The skill assumes 7% on the second-best price, which was not pulled, so the assumption is neither confirmed nor refuted; on the best price 7% looks slightly too much (1.6 standard errors) [M, I].

### Substitutes at Sky Bet and Paddy Power

At Sky Bet and Paddy Power a bet stands once the player takes any part. Sky Bet priced 244 lines on players who came on from the bench: the prices implied 60.4% and 11.1% landed. Another 326 were void because the player never came on. At Paddy Power 5 such bets stood and none landed [M].

Those Sky Bet prices are for a full match from a starter. Whoever takes one before line-ups and sees the player named on the bench holds a bet that is live and close to worthless. At Bet365 the same bet is void and the stake returns [S: bookmaker rules recorded in milestone 2]. **Rule for the skill: no player bet at Sky Bet or Paddy Power before the line-up is confirmed** [I].

### Does the fair price beat the market?

No, not on these lines. Every way of setting a chance, scored on the same 2,387 lines (the best of the three prices for each) [M]:

| Chance taken from | Predicted | Landed | Gap | Log loss |
| --- | ---: | ---: | ---: | ---: |
| New fair price | 42.6% | 45.8% | +3.2 | 0.634 |
| The bookmaker's own price, margin left in | 51.3% | 45.8% | -5.5 | 0.632 |
| Best price anywhere, less 7% | 44.5% | 45.8% | +1.3 | 0.624 |
| Blend, 40% market and 60% model | 43.3% | 45.8% | +2.5 | 0.627 |
| Blend, 20% market and 80% model | 43.0% | 45.8% | +2.8 | 0.630 |

The top of the market describes what happened better than the model, and every step toward the model makes the blend worse. Even the bookmaker's raw price, with its margin left in, scores slightly better than the model. The weight on the market that fits these results best is 0.92 with the 7% margin assumed and 0.90 with 4% [M].

What matters for betting is what happened where the model said "value". Bets grouped by the edge the fair price claimed over the price on offer [M]:

| Edge claimed | Bets | Price implies | Fair price said | Landed | Return per £1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Below -20% | 926 | 48.0% | 32.4% | 41.1% | -£0.18 ± 0.03 |
| -20% to -10% | 714 | 55.2% | 47.0% | 49.9% | -£0.09 ± 0.04 |
| -10% to 0% | 458 | 55.1% | 52.0% | 51.1% | -£0.08 ± 0.05 |
| 0% to 10% | 193 | 49.5% | 51.6% | 44.6% | -£0.11 ± 0.08 |
| 10% and over | 96 | 39.1% | 45.6% | 37.5% | -£0.15 ± 0.15 |

The 289 bets the fair price called value lost 11p to 15p in the pound, about the same as backing everything. On them the bookmaker's implied chance was nearer the truth than the fair price, which was 7 to 8 points too high. This is what a model with no edge looks like: when it disagrees with the market on the high side, the market is usually right [M, I].

The model is not empty. Where its chance was more than 5 points above the market's (263 lines) the bet landed 52.5% of the time against a market chance of 48.6% and a model chance of 56.7%: the truth sat between them [M, exploratory]. But that information is worth about 4 points and the three bookmakers' prices start 5 to 10 points behind, so it does not turn into a profit there [I].

### The gate

The rule was fixed before any price was pulled: fit the market weight on the earlier half of the matches, take whichever candidate setting is nearer, and accept it if its bets on the later half landed at least as often as expected, less two standard errors.

| Setting | Later half: bets | Expected | Landed | Return per £1 | Rule says | All 40 matches: bets | Return per £1 |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| 40% market, 3% edge | 36 | 42.3% | 41.7% | -£0.01 ± 0.27 | accepted | 91 | -£0.16 ± 0.15 |
| 20% market, 5% edge | 47 | 46.0% | 44.7% | +£0.01 ± 0.21 | accepted | 114 | -£0.14 ± 0.13 |

The fitted weight on the earlier half was 0.98, so the rule picks **40% market weight with a 3% threshold**, and the later half accepts it [M].

I do not think that result should be taken at face value, and the decision is the owner's:

- **The test cannot tell the settings apart.** 36 bets with a standard error of 7.6 points would have "accepted" almost anything. On all 40 matches both settings lost about 15p in the pound [M].
- **The fitted weight says neither candidate.** 0.98 on the earlier half and 0.92 overall are far from 0.4 and 0.2; the rule only chose the nearer of two settings that were both set before the evidence [M, I].
- **A gate that follows the evidence passes almost nothing.** At 80% market weight and a 3% edge, 4 to 11 of the 2,387 lines pass in 16 days, depending on the margin assumed; at 90% none do [M, exploratory].
- **Volume is not the constraint.** Either candidate passes 18 to 28 bets a week on Premier League shots, shots on target and fouls alone. The 15 a week target is easy to hit; on this evidence those bets lose [M, I].

So the target of 15 or more bets a week and the standard of only betting at a real edge pull apart on these markets. Lowering the gate would add bets, and the evidence here says it would add losing ones [I].

### What this half does not show

- Whether the same holds for cards, tackles, fouls won, team props, lower lines and higher lines, or any league but the Premier League. The calibration half suggests fouls and fouls won are the model's best stats; only fouls was priced here [M, U].
- Whether prices taken earlier in the day are softer. The stored prices have no time [U].
- Whether the model does better on this season once the league-level drift is corrected. The fair price was 3.2 points too low overall in these matches, the same drift the calibration half found; correcting it would raise every fair chance and so pass more bets, not fewer, and the bets passed already lose [M, I].
- Sixteen days is a short window. The margins are measured tightly (standard errors under 1.5 points for Bet365 and Paddy Power); the returns on small groups of bets are not [M].

## Decisions taken without asking

- Outcomes come from FPL Core Insights, not Understat; football-data.co.uk was fetched directly.
- Positions for 2026/27 are each player's usual 2025/26 slot; tackles are tested on 2025/26 only.
- Replacement pairing uses minutes played where the source's entry and exit minutes read zero.
- The price pull was cut from the planned 720 calls to 240 (40 matches, 3 stats, the line nearest evens), to stay inside StatsHub's limits.
- The market anchor is the best price StatsHub lists, not the second-best, because only the best is returned.
- The price half uses the shipped constants, as a live scan would; the calibration half uses constants re-measured without the test seasons.
- The price half is reported on starters, with substitutes shown apart.
- The gate rule was applied as written and its result reported, with my reservations stated, not silently overridden.
- Nothing was re-tuned on the test matches: the league drift and the lower-tier match-odds level are proposed, not applied.

The pull took about 24 helper runs on the smallest model, roughly 4.8 million tokens in total (an estimate from run sizes, not a billed figure).

## What I recommend next

1. **Gate (milestone 1): do not adopt either candidate as tested.** Use a market-heavy final chance (about 90% market, 10% model, 4% margin on the best price) and accept that Premier League shots, shots on target and fouls at these three books will then pass close to nothing. This needs the owner's decision, because it conflicts with 15 bets a week.
2. **Aim the search (milestone 4) where a price can be wrong for a reason**, since out-modelling the market on mainstream lines did not work: lines where one of the three books is itself the top of the market by a clear distance, late team news the price has not caught, settlement-rule differences, and markets and leagues this test did not reach. Each needs its own check before it is trusted.
3. **Never bet a player at Sky Bet or Paddy Power before line-ups.**
4. **Prefer Bet365** where the three quote the same line; it was the best of the three on two lines in three.
5. **Add the league-level drift correction** to the fair price and check it on matches after 8 December.

## The gate adopted (milestone 1, 8 December 2026)

The owner chose the market-heavy gate. It is now the only edge test in the skill, and the pricing command works it out.

- **Final chance** = 0.9 x market chance + 0.1 x model chance [owner's decision; the weight that fits the 40 matches is 0.93, 95% interval 0.65 to 1.0, M].
- **Market chance, over-only prices**: the best price at the other bookmakers, with the margin taken off as a power, (1 / price)^1.07. The power is fitted to the 2,387 lines (95% interval 1.02 to 1.115) and takes about 2% off at 1.4, 5% at 2.0 and 9% at 4.0, which is the shape the price bands showed [M]. It replaces the flat 7% on the second-best price.
- **Market chance, two-way prices**: the consensus with the margin divided out [not tested here, U].
- **A bet passes** when price x final chance - 1 is 3% or more. The 3% is a judgement (room for the price to move while the bet is placed), not a measurement [I].
- **Needs three other bookmakers** pricing the line; with fewer there is no market chance and no bet [judgement, I].
- **A price is never judged against itself**: the bookmaker being judged is left out of its own reference.

What was removed: the higher thresholds for one-sided markets and long odds, the test that model and market agree within 5 points, the separate 3% and 10% bars on multiples, the cap of 8 picks, and the rule that a price 10% above the next best could never be a pick (it is now flagged for checking).

What it does on the sample: of the 4,482 prices at the three bookmakers that were below the best price elsewhere, none passes; the best edge is -2% [M]. The other 845 prices were themselves the best on offer, and the sample does not hold the next best price, so those cannot be judged after the fact [U]. In practice a price passes when it stands about 6% clear of the other bookmakers at 1.4 and about 8.5% clear at evens, less if the model also likes it [I: arithmetic on the formula].

So this gate will return nothing on most Premier League shots, shots on target and fouls lines, as chosen. Whether prices that do stand clear of the market are value is not shown by this backtest: it is the first thing the wider search (milestone 4) has to check, along with team news the market has not priced and settlement-rule differences.
