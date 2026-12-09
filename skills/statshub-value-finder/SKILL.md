---
name: "statshub-value-finder"
description: "Price football player/team props from StatsHub data and find bets above fair price, plus short-priced legs for multiples and bet builders; log and test on closing line value. Use for value bets, prop picks, accas/bet builders or reviewing CLV."
---

# StatsHub value finder

Principle: StatsHub supplies data and UK prices, not edges. Hit-rate screens, outliers and StatsHub's own models are a CANDIDATE POOL. A pick exists only when a fresh, rule-matched price at Bet365, Sky Bet or Paddy Power passes the one gate in step 10. The second job is to produce evidence (CLV) that the picks are value.

Adam needs 5-10 minutes to place a bet: every pick is "bet at X or better", never "grab it now". Platinum gives the full slate days ahead: prefer scans the day before / morning of, when prices move slowly, plus a re-check about 60 min before kick-off once XIs are out.

## Modes
- `scan` (default): picks for a date / competition / matches.
- `snapshot`: record fresh prices for logged picks at ~T-30 min (this is the closing price for CLV).
- `review`: CLV and calibration on logged picks.
- `calibrate`: forward calibration of the UK close (see below).
- `legs`: short-priced legs (about 1.15-1.70) for multiples and bet builders (see "Legs for multiples and bet builders").

## Scan

### 1. Candidate pool
The pool starts from price gaps, because that is what was tested. In the season test (Premier League, 14 Aug to 8 Dec 2026, `reports/Wider search.md`) the one gate, run at Adam's best price on every starter line, made a profit at all three scan times but did not clear zero at 95%. It is consistent with value, not proven: 40 min before kick-off +3.0p in the pound (2,215 bets, interval -9.3 to +15.4), 3 h +4.4p, 24 h +9.7p (3,095 bets, -0.2 to +19.6). So scan the day before or the morning of, and re-check once XIs are out.

1. `getOutliers`: competitionId (or matchId), bookmaker [Bet365, Sky Bet, Paddy Power], minBookmakers 4, market [shots, shotsOnTarget, fouls, foulsWon], limit 30, sorted by edge (the default). Its other books are UK sportsbooks only, as in the test. Read pages 1 to 3 for each competition, or for each match when scoped by matchId. If fewer than 15 candidates come out, read on to page 6 at most, and stop at the first page that adds none. Each reply ends by calling the scan "complete and terminal": that forbids loosening the filters, not reading the next page. getOutliers has no card market and caps prices at 10.
2. Put the rows in one JSON list with only playerId, playerName, homeTeam, awayTeam, marketKey, marketType, line and bookmakers. Keep playerId: `checkBet` needs it at the XI check, and the command uses it to spot a line seen twice. The command also takes pages as returned and ignores other fields, but the shorter rows are less to copy. From the skill's `scripts` folder run `python -m fairprice.candidates --top 20 < rows.json`. It judges each line once, at the best of Adam's three prices, against every other book in the row: the market chance is the best other price to the power 1.07, the edge is price x that chance - 1, and the 3% threshold applies. The model is left out at this stage. It returns the ranked candidates, each with `check` when the price is 10% or more above the next best, a count of how many are marked (`marked_check`), and a count of what was dropped and why. In the season test this market-only screen kept about 93% of the bets the full gate passed, and about 80% of what it kept went on to pass. Never rank the rows by hand: there are hundreds a round.
3. Drop anyone not in the predicted or confirmed XI, or with fewer than 3 starts in his side's last 5 (`checkBet` availability and `recentRole`, 6 at a time). Do this before any pricing: on 21 Nov 2026, 22 of 30 outlier-priced short legs were out of the predicted XI or fringe starters, and on 9 Dec 8 of 10 candidates for Man City v Chelsea went the same way. Trust team news over the price list: books still price injured players. Days before a match `getLineups` may have no predicted XI and say to stop; then judge on `recentRole` and team news, and say so. getOutliers rows carry no team: `checkBet` `fixture.isHome` gives his side for step 8. Take the top 15 to 20 survivors into steps 2 to 10.
4. Call `getPlayerStatsWithOdds` only for the survivors' matches; it gives every book's price for step 9, one line per call.

What the pool looks like, so it is not mistaken for a find. On 9 Dec 2026 the first 30 rows for the Premier League round of 12 to 14 Dec gave 23 candidates: every one at Bet365, every one marked `check`, most priced 5 to 10 and 20% to 80% above the next best book. A gap that size is usually a stale price, a different rule or a lineup the book has not caught up with (step 2). Bet365 voids non-starters in the Premier League, so its prices can be taken before the XI. Sky Bet and Paddy Power stand once he plays any part, so the step 8 command refuses them until the XI is confirmed. Three days out they may not have priced player props at all (none of 120 rows for Man City v Chelsea on 9 Dec): the pool is then Bet365 only, so scan again the day before.

Two cautions from the season test. They are exploratory, found by splitting the results after the fact, so they decide nothing: say them beside a pick, never drop on them.
- Shots on target lost money at every scan time.
- Prices above 5 were about 60% of the passed bets and gave mixed results, from -13p to +6p in the pound depending on band and scan time. Prices of 5 and under made a profit in every band at every scan time.

Step 9 uses every book StatsHub lists, including books outside the UK. That is stricter than this pre-screen, so a candidate can fail there because a book missing from its row prices higher.

Other pools were not in the season test, so say "untested pool" beside any pick from them:
- `getPropScreener` (hitRateFrom 40, odds 1.6-4.0, selectedDates for days ahead) and `getPlayerTrends` (minWindow 10).
- `getTeamPropScreener` and `getTeamTrends` for team cards, corners and shots.
- StatsHub model picks, if `checkBet` returns `model` or `matchup` (paid plan). Record their model p and which model (Franko, Hugo, Theo or consensus) where shown. StatsHub publishes no track record for these: they are inputs to test, never the verdict. If both come back null, say so once (the connector may not see the paid plan) and carry on without them.

### 2. Price hygiene (before believing any gap)
- Only prices with age <= 2 h. Older = stale, ignore. The tools show age unevenly (seen on 9 Dec 2026): `checkBet` and `getPlayerStatsWithOdds` give no age; `getOutliers` gives one note for the whole scan and leaves out prices over 6 h old; `getMatchOdds` gives `ageMinutes` for the best price only, says in its header when each book was last refreshed, and lists `staleBookmakers`. Treat a book as stale when that header puts its last refresh over 2 h ago or lists it as stale, even if a row shows a younger age, and say so. With movement true (movementMarket = the stat, playerId, selection over, line) it gives `current` and `lastMove`: a book that has not moved in a day while the others have is a warning sign. No tool shows the price on the book's own screen: Adam confirms that before betting.
- Compare like with like. Settlement differs by book, competition and market on two points: whose count it is (his own, or his own plus his replacement's once he goes off: Super Sub at Sky Bet and Paddy Power, the same rule under another name at Bet365) and what happens if he is benched (void unless he starts, or live once he plays at all). That makes four rules: `must_start`, `any_part`, `carry_over_must_start`, `carry_over_any_part`. Coverage as Adam reported it on 8 Dec 2026, held in `constants.json` and applied by the step 8 command: Bet365 carries the count over and voids non-starters in the Premier League (every player stat market) and on shots and shots on target in La Liga, Serie A, Bundesliga and Ligue 1; anywhere else Bet365 is his own count, void unless he starts. Sky Bet carries over and stands once he plays in the top five leagues, and by its own help page also in the Championship, League One, League Two, Champions League, Europa League, Conference League, FA Cup, EFL Cup and Scottish Premiership (which markets was not read); anywhere else his own count, live once he plays. Paddy Power carries over and stands once he plays in the Premier League; anywhere else his own count, live once he plays. The marking on the market itself always wins: when a market shows or lacks the sub marking against this table, pass that rule to the command (`rules`) and say so. `checkBet` `superSub` for the book is a cross-check, not the source. Other books (William Hill, Coral, Betfair, BoyleSports, Betfred) have their own versions: read the market.
- Stats are Opta-settled at most books: blocked shots count as shots, not as SoT; woodwork is not on target.
- A price 10% or more above the next best book is usually a rule difference, a lineup the book has not caught up with, or a stale price. It is not barred: the gate marks it `check`, and it is a pick only after the on-screen price, the line and the settlement rule have each been confirmed. The on-screen price is Adam's to confirm at the book; say which of the three you confirmed and leave the price as "to confirm on screen".

### 3. Team means (opponent stats and match odds are ALWAYS in the model)
Rules v5 draft, 8 Dec 2026. Five calls per match:
- `getMatchOdds` matchId, bookmakers [Pinnacle, Bet365]: home / draw / away. Again with markets ["Total Goals"], line 2.5: over / under 2.5. Use Pinnacle when it prices both markets, else Bet365; name the book.
- `getLeagueTable` stageId, stats [shots, shotsOnTarget, cornersFor, fouls, yellowCards, redCards]: its `averages` are the league's per-team per-match figures. Never a remembered league average.
- `getTeamPerformance` teamId, stageId, limit 20, once per side: `totals.stats` (made) and `totals.opponentStats` (conceded) averages for shots, shotsOnTarget, corners, fouls, yellowCards, and `byVenue.home.games`. The match rows carry no stats, so the averages over the last 20 league games are the input (measured: a flat last-20 average forecasts almost as well as weighted match rows once match odds are in).

The step 8 command then computes, per stat:
- base = league avg x venue factor x the team's shrunk for-ratio x the opponent's shrunk against-ratio (each ratio pulled toward 1 by matches/(matches + k));
- mean = league avg x e^c x (base / league avg)^w x e^(b_sup x supremacy + b_total x (chance of over 2.5 - 0.5)), where supremacy = win chance - lose chance from the prices with the margin removed.
Venue factors, k, c, w, b_sup, b_total and the dispersion are measured per stat and live in `constants.json` (shots: home 1.1078 / away 0.9027, k 5, dispersion 1.573; v4 assumed 1.08 / 0.92, k 10 and 1.2). Favourites and high totals mean more attacking volume: that is now a measured term, not a judgement. On 23,122 team-matches from 2021/22 onward it cut the shots forecast error from 1.6219 to 1.5775 (deviance; venue-only 1.9791), and it helped on all five team stats.

Dropped from v4: the venue-split model and the reprice at k = 0, 5 and 10. The shrink constant is measured per stat, so there is one price.
Kept: sanity-check each mean against the other side's line and the match total from the same book (home line + away line should be about the match total).
If the command says `used_match_odds: false`, the mean is averages only: price nothing off it unless no book has priced the match, and say so.
The constants were measured on six leagues' results; other leagues use the same constants with their own league averages, and are unchecked until the outcome test.

### 4. HOW he gets his numbers (mechanism check, finalists)
For the last 3-6 candidates, pull his last 10-15 starts: `getMatchDetails` per game with teamId = his side, include ["players","teamStats","extras"], allPlayers true. From each game record: his shots, SoT, minutes, extras (headers, shotsOutsideBox, first-half shots/fouls) and his team's corners, shots, shots inside/outside box, xG, plus the score/game state.
Then classify his volume:
- Set-piece dependent (typical CBs, target men): most shots in games with many team corners and/or many headers. Fit shots per team corner (sum his shots / sum team corners in those games, shrunk). Expected shots = rate x expected team corners in THIS match (team corners line, or own corners avg x opponent corners-conceded factor). If the opponent concedes few corners, his mean drops accordingly. Check `headers` actually track his headed shots (headers <= shots in most games) before using it; it is a Beta field.
- Long-range shooter: high shotsOutsideBox share. Scale by the opponent's outside-box shots conceded vs league (opponent's matches, teamStats shotsOutsideBox for the other side).
- Open-play box attacker: scale by team expected shots and the opponent's inside-box shots conceded.
- Game-state dependent: if his shots cluster in games his team trailed or led, adjust with the match odds (sides chasing shoot more late, leaders less).
- First-half markets: use extras first-half shots/SoT/fouls and teamStats firstHalf, not full-match rates halved.
- Fouls (not in player rows): `getPlayerStats` statType fouls / foulsWon for history; opponent's fouls style from `getTeamPerformance`; referee via `getReferee` (recentGames 10).
State the mechanism in one line per pick (e.g. "7 of last 9 shots in games with 6+ corners; opponent concedes 3.1 corners/game -> mean cut 35%").

### 5. Player rate (shrunk, measured constants)
Inputs per finalist:
- `getPlayerStats` playerId, statType, limit 20, clubOnly true (the default counts starts only). Each match row gives minutes and the count, newest first: these are the `history` rows [minutes, count, true]. A shots call also returns shotsOnTarget and yellowCards, so shots and SoT need one call; fouls, foulsWon and tackles one each.
- Last season: `getCompetitions` stageId gives `lastSeasonId` (once per league); `getPlayer` playerId, competitionId, seasonId gives minutesPlayed and totalShots / shotsOnTarget / tackles / fouls / foulsWon. `getPlayer` can fail transiently: retry once, then leave `last_season` out (the prior falls back to his position's average) and say so.
- Position: his slot in the predicted or confirmed XI (`getLineups` matchId), or before any XI his slot in his side's latest match (`getLineups` teamId). Pass the slot code as shown (ST, RCDM, LW, LCB...). The profile position (F / M / D) is too coarse and the command refuses it.

The command computes: own rate = recency-weighted count per 90 over his starts (half-life in starts: shots 10, SoT 15, tackles 15, fouls 30, fouls won 30); prior = last season's rate shrunk to his position's average; rate per 90 = (exposure x own + k x prior)/(exposure + k), exposure in 90s played, k: shots 5, SoT 10, tackles 8, fouls 8, fouls won 5. v4 used 10 and 25 counted in games, which over-shrank everyone.
Then x a match factor: for shots, SoT and fouls, his team's step 3 mean over its usual level; for fouls won, the opponent's fouls mean over what sides usually commit against his team. Tackles have no team driver: no match adjustment unless an opponent figure is passed (`opponent_ratios`), and the command says which.
SoT is priced from his own SoT history, never shots x accuracy %. Recent club or position change (`checkBet` `changes`): keep only his current-club / current-position starts in `history`. Named penalty taker: `penalty_taker: true` adds 0.12 shots and SoT per 90 (an assumption from one source; off unless he is the named taker).

### 6. Minutes (a distribution, not an average)
Pass `starts` and `full_matches` (starts in which he played 90), counted from the step 5 rows. The command takes the chance of finishing the match from his position (ST 0.3472, W 0.3453, AM 0.3147, CM 0.5402, FB 0.632, CB 0.8462; 98,516 starts in the five-substitute era), moves it toward his own record with 8 starts' weight, and spreads the rest over the measured exit minutes. Every line is then priced over that spread, so an early substitution costs an over what it actually costs, and where the count carries over the replacement's minutes are added back.
Status: `starter` once the XI is confirmed; `bench` if named on the bench; before lineups `unconfirmed` with `p_start` = the share of his side's last 5 league games he started, capped at 0.9 (an assumption). `p_start` only matters where the bet stands once he plays at all; where it is void unless he starts, the price is his chance given that he starts. A bench player's chance of coming on is assumed at 0.5 (not measured): treat any price built on it as rough.

### 7. Position-vs-opponent (optional note; it no longer moves the price)
In the walk-forward tests this adjustment made forecasts worse on all five player stats tested, so it is not an input to the price. Run it only when Adam asks or a pick needs a second look, by the v4 method (players in his slot against this opponent at this venue type: `getLineups` per match for the slot, then `getPlayerStats` with opponentTeamId, baseline from the same players' own last 10), and report it as a note: per-slot table, games with the line hit, per-game against baseline, n player-games. It cannot raise or lower the fair price and cannot rescue a pick that fails step 10. In the step 10 table put the note, or "not run", under Vs-opponent; the "with and without the step 7 factor" sentence there no longer applies.

### 8. Price it (run the command, never mental maths)
One JSON file per match, then from the `scripts` folder beside this file (Python 3.10 or later with numpy and scipy):
```
python -m fairprice.cli < match.json
```
```json
{"competition": "premier_league",
 "odds": {"home": 1.53, "draw": 4.5, "away": 5.25, "over25": 1.43, "under25": 2.75},
 "league_cards_per_game": 4.2,
 "referee": {"cards_per_game": 4.6, "games": 40},
 "teams": {
  "home": {"name": "Home FC",
   "league_avg": {"shots": 13.79, "sot": 4.38, "corners": 4.82, "fouls": 11.76, "yellows": 2.04},
   "history": {"shots": {"made_per_match": 16.35, "conceded_per_match": 10.1, "matches": 20, "home_matches": 10}},
   "lines": {"shots": [13.5, 15.5]},
   "market": {"shots": {"13.5": {"over": {"Bet365": 1.8}, "under": {"Bet365": 2.0, "Sky Bet": 2.1},
     "consensus": {"over": 1.83, "under": 1.95, "books": 6}}}}},
  "away": {"name": "Away FC", "league_avg": {"shots": 13.79}, "history": {"shots": {"made_per_match": 13.85, "conceded_per_match": 11.75, "matches": 20, "home_matches": 11}}}},
 "players": [
  {"name": "A Striker", "team": "home", "position": "ST", "status": "unconfirmed", "p_start": 0.8,
   "starts": 20, "full_matches": 18,
   "stats": {
    "shots": {"history": [[90, 1, true], [90, 4, true]], "last_season": {"minutes": 2958, "count": 126}, "lines": [1.5, 2.5, 3.5],
     "market": {"2.5": {"Bet365": 2.9, "Sky Bet": 2.4, "others": [2.6, 2.55, 2.5, 2.4]}}},
    "fouls": {"history": [[90, 2, true], [90, 0, true]], "lines": [0.5]},
    "card": {}},
   "rules": {"Bet365": {"shots": "must_start"}}}]}
```
- Required: `competition`, `teams` (both sides), and for each player `team` (home / away), `position` and `stats`. `odds` is either all five prices or left out entirely (then the means are averages only and flagged). `status` is starter (the default), bench or unconfirmed; `p_start` is required for unconfirmed only, and the command takes it as given (apply the 0.9 cap yourself). Player `lines` default to 0.5, 1.5, 2.5; a card is always the single 0.5 line. Every line ends in .5 ("2 or more" is 1.5). Numbers must be real numbers and `started` / `at_home` real true or false: text such as "12" or "false" stops the command with the field named. For an unconfirmed player the must-start prices assume he starts (the bet is void otherwise) and the warning says so.
- Team stats: shots, sot, corners, fouls, yellows. Give a `history` block for every stat a player prop depends on (shots, sot, fouls for both sides). Player stats: shots, sot, tackles, fouls, fouls_won, card.
- From StatsHub to the request: `getLeagueTable` averages shots / shotsOnTarget / cornersFor / fouls / yellowCards go under `league_avg` as shots / sot / corners / fouls / yellows. From `getTeamPerformance`, `totals.stats.<stat>.avg` is `made_per_match`, `totals.opponentStats.<stat>.avg` is `conceded_per_match`, `totals.games` is `matches` and `totals.byVenue.home.games` is `home_matches`.
- Tackles only: an opponent figure can be passed on the OPPONENT's team block as `"opponent_ratios": {"tackles": {"ratio": tackles made against that side per match over the league's per-team average, "matches": n}}`. Leave it out unless both figures are on hand (`getTeamStatistics`); the price then carries no match adjustment and says so.
- `competition`: premier_league, la_liga, serie_a, bundesliga, ligue_1, championship, league_one, league_two, champions_league, europa_league, conference_league, fa_cup, efl_cup, scottish_premiership; any other name gets each book's default rule.
- The reply is `{"ok", "data", "error"}`. For each player stat: `prices` holds every line's chance and fair odds under each settlement rule in play; `by_bookmaker` says which rule Bet365, Sky Bet and Paddy Power are assumed to apply and where that came from; `security` and `warnings` must be read out with the pick. Judge each book's price against the fair chance for that book's rule. `rules` on a player overrides the table for one book and stat (step 2). Under a rule where the bet is void for a benched player, the price is the text "void: he does not start" instead of a table: that is an answer, not a gap. The table only knows Bet365, Sky Bet and Paddy Power; to price another book add `"bookmakers": [...]` with its name and give its rule under `rules` for every stat, or the command stops.
- `security: less_secure` (shots, SoT, tackles): those constants rest on one season and the start of the next. Say so beside the pick.
- "replacement unknown" means the carried-over part uses the average substitute at his position. If the likely replacement is clear, pass `"replacement": {"shots": his per-90 rate for this match}` (it is used as given, with no match factor applied).
- Cards: add `"card": {}` to a player who has a `fouls` block. The chance comes from his fouls distribution and the measured chance of a card at 0, 1, 2 and 3+ fouls for his position, scaled by `league_cards_per_game` (2 x the league's yellowCards + redCards averages) and the `referee` (`getReferee`, recentGames 30 or more, not the 10 of step 4: cards per game and games counted; pulled toward the league with 80 games' weight). His own card history is not an input: it carried almost no weight in the measurements.
- Step 4 in the price: the command's match factor already carries the team and the opponent. Only if step 4 shows his volume runs on a different driver (a set-piece centre-back against a side that concedes few corners), pass `"mechanism_factor"` on that stat (the step 4 expectation over the command's mean, between 0.5 and 2), rerun and show both prices. It is an untested judgement: the pick must clear step 10 with and without it.
- Team props: every line under `teams.<side>.lines` comes from one distribution with that stat's measured dispersion (shots 1.573, SoT 1.104, corners 1.399, fouls 1.041, yellows 0.9), so a ladder is consistent. v4's fixed 1.2 overstated short team overs by about 2 to 4 points and understated SoT 1+ and fouls 1+ by about 3.
- `market` (step 9) under a player stat or a team gives the prices on offer; the reply then carries a `gate` block for that stat (line, then over / under, then bookmaker) and a `gate` summary for the match with `judged`, `passed_count` and the passed bets, best edge first. Without `market` nothing is judged and the reply is prices only.
- Quote `constants_version` with the picks. checkBet's `shape` / `breakevenAverage` is a sanity check only.
- Backtest marks (8 Dec 2026, `reports/Fair price backtest.md`; 520 Premier League matches for players, 7,268 matches in 22 divisions for teams). Say the mark beside every pick. "caution": the price is usable, name the weakness. "do not trust": the fair price alone is not grounds for a pick. A "+" means overs landed more often than priced, so the price is conservative for an over and unsafe for an under.

| Player prop (Premier League only) | Starter, own count | Starter, replacement's count added | Substitute |
| --- | --- | --- | --- |
| Fouls | trust | trust | trust |
| Fouls won | trust | caution | trust |
| Shots | caution: fair chances over 90% ran 4 points high | trust | caution |
| Shots on target | caution: fair chances of 60 to 70% ran 5 points high | caution | caution |
| Tackles | caution: runs 1 point high; one season tested | caution | trust |
| Cards | caution: runs 2 points low (+) | do not trust | trust |

  Player props in every other competition: not checked. In 2026/27 the Premier League is producing about 10% more shots and 8% more fouls than last season and the prices have not caught up: shots +3.2, fouls won +2.9, fouls +2.0 points so far. Until a league-level adjustment is added, no unders on those three.

| Team prop | Top five leagues | Other top divisions | Championship | League One, Two, National | Other second tiers | Scottish lower |
| --- | --- | --- | --- | --- | --- | --- |
| Shots | trust | trust | do not trust (+2.4) | do not trust (+2.8) | do not trust (+1.3) | do not trust |
| Shots on target | trust | do not trust (-0.7) | do not trust (+3.0) | do not trust (+2.8) | do not trust (+2.2) | do not trust |
| Corners | trust | trust | caution | trust | do not trust | trust |
| Fouls | caution | do not trust (+3.2) | caution | trust | caution | do not trust (+3.5) |
| Yellow cards | caution | trust | trust | caution | do not trust | trust |

### 9. Market prices (what the gate compares against)
For every line that could be a bet, collect the fresh price (age <= 2 h) at each of Adam's three books and at every other book StatsHub lists, same stat and same line (`checkBet` gives each book's price, `getPlayerStatsWithOdds` a whole side at once, neither with an age: take ages from `getMatchOdds` as in step 2). Stale prices are left out, not passed. Then add them to the step 8 request:
- Player props (over-only in StatsHub, so there is no other side to read the margin from): under the stat, `"market": {"2.5": {"Bet365": 2.9, "Sky Bet": 2.4, "others": [2.6, 2.55, 2.5, 2.4]}}`. Adam's books by name, every other book's price in `others`. The line must be among `lines`.
- Team props quoted both ways: under `teams.<side>.market.<stat>.<line>`, `"over": {book: price}`, `"under": {book: price}` and `"consensus": {"over": .., "under": .., "books": n}` (StatsHub's average price per side and how many books are in it). A team line quoted over-only takes the player form.

What the command does with them:
- Market chance, over-only: the best price at the OTHER books (a price is never judged against itself), with the margin taken off as a power: (1 / price)^1.07. That removes about 2% at 1.4, 5% at 2.0 and 9% at 4.0. Measured on 8 Dec 2026 against results: 2,387 Premier League player lines in 40 matches, 95% interval 1.02 to 1.115 (`reports/Fair price backtest.md`). It replaces v2's flat 7% on the second-best price, which was never measured.
- Market chance, both ways: the consensus with the margin divided out. Needs 4 or more books in the consensus.
- Fewer than 3 other books: no market chance, so the line cannot pass. Report it as "too few books to judge", never as a pick.
- Rule differences between Adam's own books are converted before one is used as the other's reference (by the ratio of the fair chances under the two rules). Prices in `others` are taken as like for like: if you know one of those books settles differently on this market, leave it out and say so.
- Final chance = 0.9 x market + 0.1 x model. Adam's decision on 8 Dec 2026 after the backtest (v3 was 0.4 / 0.6, untested when set). On those 40 matches the fair price did not beat the market: the weight that fitted results was 0.93 (interval 0.65 to 1), every step from the market toward the model scored worse, and the 289 bets the model called value lost 11p to 15p in the pound, the same as backing everything. The weight is measured on Premier League shots, shots on target and fouls only; on other stats, team props and other leagues it is the same setting, untested: say so beside such a pick.
- No independent model (e.g. team goals lines priced off the book's own main line): nothing to blend, no pick.
- No player bet at Sky Bet or Paddy Power before the XI is confirmed: the command refuses to judge one. Their bets stand once he plays any part, and Sky Bet's prices on players who then came off the bench implied 60% and landed 11% (244 bets).

Measured on the same 40 matches, for context beside any pick: margin on starters (implied chance less how often it landed) bet365 7.3 points, Paddy Power 10.4, Sky Bet 12.9 (20 matches); the best price at any book 2.0. The best of Adam's three averaged 6.7% below the best price anywhere. Long prices cost most: bet365 lost 10p in the pound at 1.5 to 2 and 28p at 3 and over.

### 10. The gate (one test)
A bet passes when **price x final chance - 1 >= 3%**. The command works it out for every price in `market` and returns `edge`, `bet_at_or_better` and `passes`. Never by hand.

That is the only edge requirement. There is no higher bar for one-sided markets or long odds (the power margin already takes more off long prices), no separate test that model and market agree, and no cap on the number of picks. Step 2 and the backtest marks decide whether a price is real and like for like and what to say beside it; they do not add to the edge needed.

What it takes to pass: with the model neutral, a price about 6% above the next best book at 1.4 and about 8.5% above it at evens; less when the model also likes the bet, more when it does not. A model edge on its own, at a price no better than the other books', does not pass. On Premier League shots, shots on target and fouls expect none on most days: zero is a valid answer.

Output, best edge first: Match | Bet | Book, price, age | Next best elsewhere | Model chance | Market chance | Final chance | Edge | Bet at X or better | Basis (rule assumed for that book, XI status, backtest mark, the command's warnings, `check` if present and what was confirmed, mechanism in one line). One risk line each; flag same-match correlation.
Then the count, every scan: outlier rows read, candidates from the step 1 command, lines judged, passed, too few books to judge, waiting on line-ups. End with StatsHub links.

## Legs for multiples and bet builders
Principle: a multiple is only value if every leg is value. Margin compounds: four legs each 4% below fair make a multiple about 15% below fair. Short prices also hide model error: at 1.25 the difference between 80% and 85% is the whole edge. So legs go through the same pricing and the same gate (steps 2-10) as singles, just at short odds.

### Finding legs
- Pool: `getPropScreener` (oddsFrom 1.15, oddsTo 1.7, hitRateFrom 70), `getPlayerTrends` (oddsFrom 1.15, oddsTo 1.7, minWindow 10), `getTeamPropScreener` / `getTeamTrends` (minOdds 1.15, maxOdds 1.7) for team shots, SoT, corners, cards.
- Only nailed starters: confirmed XI, or predicted XI AND started >= 4 of his side's last 5. A pre-lineup leg is at most one per multiple.
- Run steps 2-10 on each. Keep a leg only if it passes the gate at the price available AS A MULTIPLE LEG at that book (some books price a leg differently inside an acca or builder). That needs a price clear of the other books (step 10): expect zero on most days and say so.
- A leg that fails only the gate (nailed starter, fresh rule-matched price, a market chance from 3 or more other books) is builder-eligible: usable in a bet builder, never in a multiple.
- Prefer legs with low variance mechanisms: high-volume shooters on low lines (o0.5 / o1.5 shots), team shots/corners overs for a heavy favourite. Avoid set-piece-only CBs and sub-risk players on short legs.

### Multiples (different matches)
- Legs from different matches only (treat as independent). 2-4 legs max.
- Every leg has passed the gate. Combined EV = product(price_i x final chance_i) - 1; there is no further bar on the combination.
- Output: legs, each leg's "at X or better", combined fair odds and "multiple at Y or better". Note the book's void rule for non-starters (leg removed, multiple recalculated).

### Bet builders (same match)
StatsHub has no builder prices: compute a fair joint price and Adam checks the book's builder (bet365 mainly; half + full-match legs allowed).
- Correlation is the whole game. Model it with one simulation per match, never by multiplying single probabilities:
```python
import numpy as np
rng = np.random.default_rng(0); N = 200_000
# shared match factor: tempo / game state; var_g = (var/mean - 1)/mean of the team's shots over its last 10-15 games, shrunk toward 0.05 (about 0.03-0.06)
g = rng.gamma(1/var_g, var_g, N)
team_shots   = rng.poisson(exp_team_shots * g)
team_corners = rng.poisson(exp_team_corners * g**0.7)
opp_shots    = rng.poisson(exp_opp_shots / g**0.5)
# a player's shots = thinning of team shots by his shrunk share (x minutes fraction; mix in sub risk)
p_shots = rng.binomial(team_shots, share * mins_frac)
# share-noise check: share_i = rng.beta(share*12, (1-share)*12, N)  (size N: one draw per simulation), re-solve share for the same marginal, quote the LOWER joint
p_sot   = rng.binomial(p_shots, on_target_share)
# set-piece player (step 4): shots tied to corners instead
cb_shots = rng.binomial(team_corners, shots_per_corner)
# first-half legs: simulate halves separately with teamStats firstHalf shares
joint = np.mean((p_shots >= 2) & (team_corners >= 5))
fair = 1 / joint
```
- Calibrate exp_team_* so the simulated team leg matches its devigged market p (step 3; for a builder the book's own two-way price is enough, say when fewer than 4 books quote it), and solve the player share so his simulated marginal equals his final chance from the gate (step 10), not the raw model p. Use common random numbers when solving.
- Legs must be builder-eligible (see Finding legs). They do not need single-leg EV: the edge tested here is the book's correlation pricing, and the joint gate below decides.
- Builder margins are large (UK PL builders measured around 20-40%). Take a builder only if price >= fair x 1.10. Expect few to qualify; zero is a valid answer.
- Best candidates: positively correlated legs the book may under-correlate (player shots + his team's shots/corners overs; CB shots + team corners over; player SoT + team SoT over). Avoid mixing legs that pull against each other (his team's overs with the opponent's overs on a lopsided match).
- Show for each builder: legs, my joint p, product of single fair p (to show the correlation effect), fair odds, "builder at X or better".

### Testing legs, multiples and builders
- Log every leg with its single price at the time and its snapshot close (Snapshot section). Multiple CLV = product of leg CLVs.
- Builders have no closing price: judge them on calibration of my joint p (Brier and log loss in bins) and on builder price / product of single prices (what the book charges for correlation). Needs 150+ builders before any verdict: say so.
- Keep legs, multiples and builders as separate arms in Review.

## Logging
If Adam says to log: `savePick` (odds, bookmaker) before kick-off, plus a CSV block: timestamp, match, kickoff, bet, book, price, min_odds, my p, market p, StatsHub model p + model name, edge, mechanism tag, XI status, rules version (v5 draft from 8 Dec 2026: fair prices from the step 8 command with measured constants, one price per settlement rule, step 7 an optional note, and from the same day one gate: final p = 0.9 market + 0.1 model, market p from the best price at the other books to the power 1.07, edge 3%; log `constants_version`, the rule assumed and the security mark; v4 from 24 Nov 2026: step 7 position-vs-opponent required for every finalist, cap +/-15% or +/-30% with n >= 10 agreeing with the team factor; log the step 7 factor and n; v3 from 21 Nov 2026: final p = 0.4 market + 0.6 model; v2, same day: second-best-price anchor at 7%, builder-eligible legs, final p = 0.6 market + 0.4 model; v1 and v2 picks are separate arms), variant id. Log the raw model p and the market p as well as the final p, so either weighting can be re-scored in review. Fill check: only count a bet if the price was still there after ~10 min.

## Snapshot (closing price)
StatsHub's stored historical player-prop prices are NOT reliable as a close (pilot calibration, 3 matches: implied 48% vs 27% hit; several books last updated 9 h+ before kick-off; ladders that look line-shifted). So at ~T-30 min run `checkBet` (bets, 6 at a time) for each logged pick and record every book's price with age <= 30 min. That snapshot is the close. If it wasn't taken, use `getMatchOdds` movement only when the last recorded move is within 2 h of kick-off; otherwise mark CLV unknown.

## Review
1. `getMyStatsHub` savedPicks + Adam's CSV + snapshots.
2. CLV = price taken x closing market p - 1, with closing market p from the snapshot worked out as in step 9 (best price at the other books, margin off as a power); also raw beat-close % vs snapshot best and median.
3. Report n, mean CLV, t (cluster by match), fill rate, yield with 95% CI, Brier/log loss of my p vs market p; split by market, mechanism tag, source (outlier / screen / StatsHub model / consensus), pre/post-lineup, and bet type (single / multiple leg / builder).
4. Pre-registered rules (changing them restarts the count): Stop at 150 bets with mean CLV <= 0, or 200+ with log loss worse than market. Scale at 300+ bets with CLV t > 2.5 (2.8 if ~20 variants tried), then 0.5% -> 1% stakes. Profit alone proves nothing under ~1,000-2,500 bets at 3-5% edges; say so.

## Calibrate (forward)
Each matchday, for 2-3 matches, snapshot every starter's price for shots o1.5 and SoT o0.5 at T-30 (`getPlayerStatsWithOdds` per team; ignore its statValue fields, they are computed as of today), then settle from `getMatchDetails` (starters only). After 300+ rows: bin implied vs observed, effective margin by price band and book, Brier/log loss. Record each book's price plus the best and second-best fresh price per row, so the margin is measured on the step 9 reference and per book. The margin is now measured once (power 1.07, 8 Dec 2026): use new rows to re-measure it, and flag any book or price band that is systematically mispriced.

## Rules
- Quote hit rates with window and scope; no short best-run or competition-only rate as form.
- Every price comes from the step 8 command, quoted with the settlement rule assumed for that book, the security mark and any warnings. The step 7 lookup is an optional note and never moves a price.
- Name the bookmaker and price age with every price; predicted XI is never "confirmed".
- Validation staking: flat 0.5-1% bankroll, capped per match; multiples and builders at half a single's stake. No Kelly until scaled.
- One gate for singles and for multiple legs: price x final chance - 1 >= 3%, worked out by the command. Multiples only from legs that passed it. Builders only from builder-eligible legs and only at price >= fair joint x 1.10. Never pad a multiple or builder to reach a target price.