---
name: "statshub-value-finder"
description: "Price football player/team props from StatsHub data and find bets above fair price, plus short-priced legs for multiples and bet builders; log and test on closing line value. Use for value bets, prop picks, accas/bet builders or reviewing CLV."
---

# StatsHub value finder

Principle: StatsHub supplies data and UK prices, not edges. Hit-rate screens, outliers and StatsHub's own models are a CANDIDATE POOL. A pick exists only when my fair probability beats a fresh, rule-matched price by the required edge. The second job is to produce evidence (CLV) that the picks are value.

Adam needs 5-10 minutes to place a bet: every pick is "bet at X or better", never "grab it now". Platinum gives the full slate days ahead: prefer scans the day before / morning of, when prices move slowly, plus a re-check about 60 min before kick-off once XIs are out.

## Modes
- `scan` (default): picks for a date / competition / matches.
- `snapshot`: record fresh prices for logged picks at ~T-30 min (this is the closing price for CLV).
- `review`: CLV and calibration on logged picks.
- `calibrate`: forward calibration of the UK close (see below).
- `legs`: short-priced legs (about 1.15-1.70) for multiples and bet builders (see "Legs for multiples and bet builders").

## Scan

### 1. Candidate pool
- `getOutliers` (minBookmakers 4), `getPropScreener` (hitRateFrom 40, odds 1.6-4.0, selectedDates for days ahead), `getPlayerTrends` (minWindow 10), `getTeamPropScreener` / `getTeamTrends` for team cards, corners, shots.
- If `checkBet` returns `model` / `matchup` (paid plan), add StatsHub model picks to the pool and record their model p and which model (Franko / Hugo / Theo / consensus) where shown. StatsHub publishes no track record for these: they are inputs to test, never the verdict. If both come back null, say so once (the connector may not see the paid plan) and carry on without them.
- Keep 10-15. Drop anyone not in the predicted/confirmed XI or with < 3 starts in his side's last 5 (`checkBet` availability, `recentRole`; batch 6 at a time). Run this check before any pricing: on 21 Nov 2026, 22 of 30 outlier-priced short legs were out of the predicted XI or fringe starters.

### 2. Price hygiene (before believing any gap)
- Only prices with age <= 2 h. Older = stale, ignore. `checkBet` and `getOutliers` can lag a book's screen: before quoting a price, run `getMatchOdds` with movement true (movementMarket = the stat, playerId, selection over, line) and use `nowOnScreen` when it differs from `current`.
- Compare like with like. Settlement differs: some books void non-starters (historically bet365, William Hill, Coral), others stand once he plays; sub promos (bet365 Super Sub / Sub On Play On in the Big 5, Sky Bet Super Sub, Betfair Safe Sub, BoyleSports Sub Swap, Betfred Sub Switch, WH Impact Sub on selected games). Use `checkBet` `superSub` for the book in question. Price Super Sub books with the super-sub figures, others with his own starts.
- Stats are Opta-settled at most books: blocked shots count as shots, not as SoT; woodwork is not on target.
- Outlier gap >= 25% over the average, or a best price >= 10% above the second-best fresh price = rules, lineup or stale price until proven otherwise. Never a pick on its own.

### 3. Team anchor (opponent stats are ALWAYS in the model)
`getMatchOdds` (1X2, totals, team corners/shots/cards lines if priced) + `getTeamPerformance` (last 10, opponent figures) + `getTeamStatistics` -> expected team shots, shots inside/outside box, corners, cards for each side. Favourites and high totals mean more attacking volume.

Every team mean (and every player mean that scales off it) must use the opponent's stats. Never price off the team's own average alone, and never use a remembered league average:
1. `getLeagueTable` stageId with stats [shots, shotsAgainst, cornersFor, cornersAgainst] -> league averages + each side's season for/against per match.
2. Season model: league avg x venue factor (home 1.08 / away 0.92, an assumption until measured) x shrink(team_for / avg) x shrink(opp_against / avg).
3. Venue model: `getTeamPerformance` with stageId (league games only) for the team at this venue and the opponent at the opposite venue; base = league avg x venue factor; same two shrunk ratios.
4. Mean = average of the two models. Shrink n/(n+10) toward 1.
5. Shrinkage sensitivity (required): reprice at k = 0, 5 and 10. Only a pick if the edge clears the threshold at all three; if it only appears at one k, it is a shrinkage artefact, not value.
6. Sanity check against the other side's line and the match total from the same book (e.g. home line + away line should be about the match total).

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

### 5. Player rate (shrunk)
rate/90 = (games x player_rate + k x prior)/(games + k); prior = position-group average for his team (or his 40-start rate). k: shots 10, SoT 25, tackles/fouls 25. Never use raw accuracy %. Recent club/position change (`changes`): current-club/position starts only.

### 6. Minutes
Expected minutes from `recentRole`, recent minutes; x P(start) before XIs. Typical starter exits ~65', ~77', ~85'. If the book doesn't settle Super Sub, early subs count against overs.

### 7. Position-vs-opponent (REQUIRED for every finalist, every scan)
Question it answers: how did players in HIS SLOT do in THIS STAT against THIS OPPONENT at THIS VENUE? Run it for every finalist (player props, singles and legs) before pricing; a pick without it is incomplete.
1. His slot: `getLineups` matchId (predicted or confirmed XI) -> his position (e.g. RCB in a back four).
2. Opponent's recent games at the same venue type (his side away -> opponent's home games): `getTeamPerformance` opponent, venue, limit 8; keep this season's games first (aim for 5+).
3. Who filled his slot in each: `getLineups` per matchId (both XIs, positions). Same slot = same position group AND same side (RCB matches RCB, or the right CB of a back three; RB matches RB/RWB; wingers by side). Note formation differences.
4. Each slot player's stat vs the opponent: `getPlayerStats` playerId, statType = the market's stat, opponentTeamId = opponent, appearances played, limit 5. Keep only rows from the games in step 3 as the primary sample (this season); older rows vs the same opponent at the same venue are a secondary sample, reported separately. Note minutes (subbed at 45' etc.). Match player rows from `getMatchDetails` do NOT include fouls / fouls won: use `getPlayerStats`.
5. Baseline: the same players' own rate, `getPlayerStats` playerId, statType, limit 10 (no opponent filter). Factor = sum(stat vs opponent) / sum(their own per-game rate over the same games). Never use a remembered league average as the baseline; if baselines can't be pulled, say the factor is unscaled.
6. Report every time: per-slot table (opponent, player, value), total, games with the line hit (e.g. "1 of 5 RCBs won 1+ foul at the Bernabéu this season"), per-game vs baseline, n player-games.
7. Use in the price: shrink the factor n/(n+20) (n = player-games) toward the team-level factor (step 3). Cap at +/-15% normally; allow up to +/-30% when n >= 10 AND the direction agrees with the team-level factor. If `matchup` is populated, run this anyway and compare the two.
Widening the sample (other CBs in a back three, the other side) is a secondary check, labelled as such. Call cost: about 1 + 8 + 2 per finalist slot player; StatsHub allows at most 4 tools at once (a 6-bet `checkBet` uses 3), and `getPlayerStats` can fail transiently: wait ~45 s and retry once.

### 8. Price it (in code, never mental maths)
```python
import math
from scipy.stats import nbinom, poisson
def p_over(mean, line, disp=1.2):
    k = math.floor(line)            # over 1.5 -> P(X>=2)
    if disp <= 1.02: return 1 - poisson.cdf(k, mean)
    var = mean*disp; r = mean**2/(var-mean); p = r/(r+mean)
    return 1 - nbinom.cdf(k, r, p)
# mean = mechanism-based expectation (step 4) x shrinkage (5) x minutes (6) x matchup (7) x referee (cards/fouls)
# disp from his last 10-15 values if available; SoT = shots mean x shrunk on-target share
```
On 0.5 lines Poisson overstates the over; use NB. checkBet's `shape` / `breakevenAverage` is a sanity check only.

### 9. Market fair price and blend
- Player props are over-only in StatsHub: no devig. On short overs the books split into two groups: bet365, Unibet, BetVictor and All British Casino price long; Sky Bet, Paddy Power, 10bet, Betway, BetMGM, Betfred, Coral, Ladbrokes and BoyleSports price far shorter. A median across all books is mostly retail margin, not a fair price (v1 used it, so a leg only passed when one book sat about 18% over the median, which was nearly always a lineup gap). Anchor on the top of the market instead: market p = (1 / second-best fresh rule-matched price) x (1 - assumed margin), from >= 4 fresh books; with fewer, use the best price and say the anchor is thin. Until forward calibration gives a figure, assume 7% margin on that anchor (v2 placeholder set on 21 Nov 2026 from bet365 prices against long-run hit rates on a handful of legs, not a calibration).
- Team props with both sides quoted: devig with the POWER method, median across >= 4 books (StatsHub returns book averages per side: use those and say so).
- Final p = 0.4 x market + 0.6 x my model (v3, Adam's call on 21 Nov 2026; v2 was 0.6 market / 0.4 model, and neither weighting has been tested yet). Where there is no independent model (e.g. team goals lines priced off the book's own main line), the figure is market-only: say so. A StatsHub model p is logged separately, not blended in until review shows it beats the close.
- Prefer unders when quoted: overs carry most of the margin (corners evidence).

### 10. Decision and output
min_odds = (1 + edge)/p; edge 5% two-way, 8-10% one-sided or odds > 3.0. Max 8 picks; zero is valid.
Table, best edge first: Match | Bet | Best price (book, age) | Fair odds | Edge | Bet at X or better | Mechanism + basis (mean, factors, n games, XI status, Super Sub yes/no) | Vs-opponent (same-slot hits on the line / n games at this venue, per-game vs baseline, factor used). Show the price with and without the step 7 factor when it moves the edge across the threshold. One risk line each; flag same-match correlation. End with StatsHub links.

## Legs for multiples and bet builders
Principle: a multiple is only value if every leg is value. Margin compounds: four legs each 4% below fair make a multiple about 15% below fair. Short prices also hide model error: at 1.25 the difference between 80% and 85% is the whole edge. So legs must clear the same pricing (steps 2-9) as singles, just at short odds.

### Finding legs
- Pool: `getPropScreener` (oddsFrom 1.15, oddsTo 1.7, hitRateFrom 70), `getPlayerTrends` (oddsFrom 1.15, oddsTo 1.7, minWindow 10), `getTeamPropScreener` / `getTeamTrends` (minOdds 1.15, maxOdds 1.7) for team shots, SoT, corners, cards.
- Only nailed starters: confirmed XI, or predicted XI AND started >= 4 of his side's last 5. A pre-lineup leg is at most one per multiple.
- Run steps 2-9 on each. Keep a leg only if EV >= 3% at the price available AS A MULTIPLE LEG at that book (some books price a leg differently inside an acca or builder) and my model p and the market-anchored p agree within 5 points. With the v2 anchor that needs a price about 8% or more above the second-best fresh price for a reason that is not lineup, rules or staleness: expect zero on most days and say so.
- A leg that fails only the EV test (nailed starter, fresh rule-matched price, model within 5 points of market p) is builder-eligible: usable in a bet builder, never in a multiple.
- Prefer legs with low variance mechanisms: high-volume shooters on low lines (o0.5 / o1.5 shots), team shots/corners overs for a heavy favourite. Avoid set-piece-only CBs and sub-risk players on short legs.

### Multiples (different matches)
- Legs from different matches only (treat as independent). 2-4 legs max.
- Combined EV = product(price_i x p_i) - 1. Require >= 10% and every leg >= 3%.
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
- Calibrate exp_team_* so the simulated team leg matches its devigged market p (step 3; for a builder the book's own two-way price is enough, say when fewer than 4 books quote it), and solve the player share so his simulated marginal equals his final blended p (step 9), not the raw model p. Use common random numbers when solving.
- Legs must be builder-eligible (see Finding legs). They do not need single-leg EV: the edge tested here is the book's correlation pricing, and the joint gate below decides.
- Builder margins are large (UK PL builders measured around 20-40%). Take a builder only if price >= fair x 1.10. Expect few to qualify; zero is a valid answer.
- Best candidates: positively correlated legs the book may under-correlate (player shots + his team's shots/corners overs; CB shots + team corners over; player SoT + team SoT over). Avoid mixing legs that pull against each other (his team's overs with the opponent's overs on a lopsided match).
- Show for each builder: legs, my joint p, product of single fair p (to show the correlation effect), fair odds, "builder at X or better".

### Testing legs, multiples and builders
- Log every leg with its single price at the time and its snapshot close (Snapshot section). Multiple CLV = product of leg CLVs.
- Builders have no closing price: judge them on calibration of my joint p (Brier and log loss in bins) and on builder price / product of single prices (what the book charges for correlation). Needs 150+ builders before any verdict: say so.
- Keep legs, multiples and builders as separate arms in Review.

## Logging
If Adam says to log: `savePick` (odds, bookmaker) before kick-off, plus a CSV block: timestamp, match, kickoff, bet, book, price, min_odds, my p, market p, StatsHub model p + model name, edge, mechanism tag, XI status, rules version (v4 from 24 Nov 2026: step 7 position-vs-opponent required for every finalist, cap +/-15% or +/-30% with n >= 10 agreeing with the team factor; log the step 7 factor and n; v3 from 21 Nov 2026: final p = 0.4 market + 0.6 model; v2, same day: second-best-price anchor at 7%, builder-eligible legs, final p = 0.6 market + 0.4 model; v1 and v2 picks are separate arms), variant id. Log the raw model p and the market p as well as the final p, so either weighting can be re-scored in review. Fill check: only count a bet if the price was still there after ~10 min.

## Snapshot (closing price)
StatsHub's stored historical player-prop prices are NOT reliable as a close (pilot calibration, 3 matches: implied 48% vs 27% hit; several books last updated 9 h+ before kick-off; ladders that look line-shifted). So at ~T-30 min run `checkBet` (bets, 6 at a time) for each logged pick and record every book's price with age <= 30 min. That snapshot is the close. If it wasn't taken, use `getMatchOdds` movement only when the last recorded move is within 2 h of kick-off; otherwise mark CLV unknown.

## Review
1. `getMyStatsHub` savedPicks + Adam's CSV + snapshots.
2. CLV = price taken x closing market p - 1, with closing market p from the snapshot on the step 9 anchor (second-best fresh rule-matched price, margin-adjusted); also raw beat-close % vs snapshot best and median.
3. Report n, mean CLV, t (cluster by match), fill rate, yield with 95% CI, Brier/log loss of my p vs market p; split by market, mechanism tag, source (outlier / screen / StatsHub model / consensus), pre/post-lineup, and bet type (single / multiple leg / builder).
4. Pre-registered rules (changing them restarts the count): Stop at 150 bets with mean CLV <= 0, or 200+ with log loss worse than market. Scale at 300+ bets with CLV t > 2.5 (2.8 if ~20 variants tried), then 0.5% -> 1% stakes. Profit alone proves nothing under ~1,000-2,500 bets at 3-5% edges; say so.

## Calibrate (forward)
Each matchday, for 2-3 matches, snapshot every starter's price for shots o1.5 and SoT o0.5 at T-30 (`getPlayerStatsWithOdds` per team; ignore its statValue fields, they are computed as of today), then settle from `getMatchDetails` (starters only). After 300+ rows: bin implied vs observed, effective margin by price band and book, Brier/log loss. Record each book's price plus the best and second-best fresh price per row, so the margin is measured on the step 9 anchor and per book. Replace the assumed 7% margin with the measured one, and flag any book or price band that is systematically mispriced.

## Rules
- Quote hit rates with window and scope; no short best-run or competition-only rate as form.
- Every player-prop finalist carries the step 7 same-slot-vs-opponent lookup; skip it only if the data can't be pulled, and say so.
- Name the bookmaker and price age with every price; predicted XI is never "confirmed".
- Validation staking: flat 0.5-1% bankroll, capped per match; multiples and builders at half a single's stake. No Kelly until scaled.
- Multiples only from legs that passed the `legs` checks, EV included. Builders only from builder-eligible legs and only at price >= fair joint x 1.10. Never pad a multiple or builder to reach a target price.