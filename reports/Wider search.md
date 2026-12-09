# Wider search: do prices that stand clear of the market win?

Milestone 4. This file grows as the trial runs. No vendor prices are reproduced here: counts, dates and summaries only.

Labels: **[F]** read from the vendor's own API or spec, **[M]** measured here, **[I]** inferred, **[U]** not known.

## 1. Probe, trial day 1 (9 December 2026)

17 requests spent of the plan's ~50 [M: the client's spend ledger].

**Account.** Pro tier: 5,000 requests an hour, 84 a minute in bursts, 120,000 a day [F: `/v1/account/me`].

**Endpoints.** The API publishes an OpenAPI description at `/openapi.json` (version 0.1.0) [F]. Event lists cost nothing. A capture list costs 1 request. A snapshot costs 1 with `package=core` and 2 with `package=full` [F: the spec]. The snapshot takes `captured_at`, `match` (`exact`, `nearest`, `at_or_before`, `at_or_after`) and `package`. It does not take `odds_format`, which the Part A plan sent and no longer does. Prices come back as decimals [F].

**The three books are in the feed:** Bet365 (`UO004`), Sky Bet (`UO022`) and Paddy Power (`UO019`), among 34 books. Betfair, Matchbook and SpreadEX are listed as exchanges [F: `/v1/bookmakers`]. Premier League events carry about 26 books [F: event list].

**League filter.** `league=premier league` matches by substring and also returns the Armenian, Bosnian and Saudi leagues. The pull keeps `league_name == "English Premier League"` only [F].

**Player markets in full snapshots, 40 minutes before kick-off,** on three Premier League matches [M]. Each cell gives which owner books price the market, then how many books price it in total.

| Market | Everton v Fulham, 6 Dec | Sunderland v Chelsea, 8 Nov | Hull v Man Utd, 22 Aug |
|---|---|---|---|
| Shots | all three, 23 books | all three, 22 | all three, 23 |
| Shots on target | all three, 24 | all three, 23 | all three, 25 |
| Fouls | all three, 21 | all three, 20 | all three, 21 |
| Fouls won | all three, 10 | all three, 8 | all three, 6 |
| To be carded | all three, 23 | all three, 22 | all three, 25 |
| Tackles | Bet365 only, 14 | Bet365 only, 17 | Bet365 and Sky Bet, 16 |

- **Full ladders.** For example, shots run from 0.5 to 7.5 and fouls from 0.5 to 4.5, a ladder per player at each book [M].
- **Almost only Overs.** Of about 2,900 shots and on-target prices on 22 Aug, 10 were Unders; on the other two matches there were none. This is the one-sided case the gate's power rule was built for [M].
- **Fouls won is thin**, with 6 to 10 books. With at least three other books required, many fouls-won lines may be "too few other books" [I].
- **Prices carry no time of their own.** Each snapshot has one capture time, and a price in it is taken as current at that time. Whether a book's price can be stale inside a capture is not stated [U].

**History reaches the start of the season** [M: capture lists].

| Match | Capture times | First | Last |
|---|---|---|---|
| Hull v Man Utd, 22 Aug, 11:30 | 154 | 15 Aug | 10:59, 31 min before kick-off |
| Sunderland v Chelsea, 8 Nov, 14:00 | 588 | 17 May | 13:59, 1 min before |
| Everton v Fulham, 6 Dec, 14:00 | 574 | 1 Dec | 13:59, 1 min before |

- **Captures were sparse in August**, about hourly. Asked for 40 minutes before kick-off, the August snapshot resolved to 1 hour 31 minutes before, which is before line-ups. Asked for the same, the November and December snapshots resolved within a minute of the time asked [M].
- **This is why a staleness rule was fixed before the pull** (9 December, before any test result). A snapshot stands for its offset only if its capture is before kick-off and no more than a set gap earlier than the time asked for:
  - 40-minute snapshot: 20 minutes, so captured 40 to 60 minutes before kick-off;
  - 3-hour snapshot: 1 hour;
  - 24-hour snapshot: 3 hours.

  Matches that fail are counted and reported, not silently dropped. The rule is `backtest/ukodds/pull.py` `counts`.

**Decision:** the trial can answer the question. History is deep enough for Task 6, so Task 5b (live snapshots) is not needed.

**Size.** A full snapshot is about 4 MB, or about 160 KB gzipped. Bodies are stored gzipped under the git-ignored `data/ukodds/` [M].

## 2. The pull (trial day 1)

- **Snapshots.** 140 Premier League matches, 21 August to 6 December 2026, each read at 24 hours, 3 hours and 40 minutes before kick-off: 420 full snapshots, none failed [M].
- **Requests.** 854 spent in all, probe included, against the client's cap of 1,500 and the plan's 5,000 an hour [M: spend ledger].
- **Stale snapshots.** All 140 snapshots stand for the 24-hour and 3-hour times. 15 do not stand for the 40-minute time: early-season captures were too far before it. That leaves 125 matches at 40 minutes [M].
- **Matching names.** Names are matched only among players who appeared in that match. In the first 34 matches checked, 98% of starters got a price from at least one of the owner's books [M]. About 3 priced names a match match no one. Most of these should be players who did not appear [I]. A few are spellings the matcher does not join, such as "Damian Martinez" for Emiliano Martínez, kept apart on purpose [M].
- **Two matcher fixes made during the pull:**
  - Letters like ø, ß and ı, and apostrophes, are now spelled out ("Ødegaard", "O'Shea").
  - A one-word short name no longer matches a different first name. "Jack Fletcher" had been matched to Tyler Fletcher, and "Morgan Gibbs-White" to Ben White.

  The second gap was also in milestone 3's matcher. A wrong match there that did not collide with another would not have been caught, so milestone 3's figures may carry a few mismatched names [U].

## 3. The pre-registered test

The gate as the skill ships it: 0.9 market, power 1.07, 3% edge, at least three other books, exchanges left out. Starters only. One bet per player, stat and line at the owner's best price. Errors are clustered by match. Source: `reports/backtest/stand_clear.json`, rebuilt by `python -m backtest.ukodds.verdict`.

| Snapshot | Matches | Bets passed | Landed | Gate's chance | Return per £1 | 95% interval | Verdict |
|---|---|---|---|---|---|---|---|
| **40 minutes (the test)** | 125 | 2,215 | 27.3% | 27.5% | **+3.0p** | −9.3p to +15.4p | **consistent with value, not proven** |
| 3 hours | 140 | 2,733 | 29.5% | 29.1% | +4.4p | −4.9p to +13.8p | consistent with value, not proven |
| 24 hours | 140 | 3,095 | 30.3% | 29.6% | +9.7p | −0.2p to +19.6p | consistent with value, not proven |

[M] What this says:
- **The gate's chance is honest.** At every time, passed bets landed within one standard error of the chance the gate gave them, about 0.7 to 0.8 points. The market-heavy chance does what it claims.
- **The return is positive at every time but proven at none.** At 40 minutes, the interval runs from losing 9p to winning 15p per £1.
- **This is not milestone 3's result.** There, the bets the model called value lost 11 to 15p per £1 against StatsHub's reference [M: milestone 3]. The difference is the reference: this one is the best UK sportsbook price, exchanges out, with full ladders [I].

**Where passed bets come from,** at 40 minutes [M]:
- **By book:** Bet365 1,760, Paddy Power 271, Sky Bet 184.
- **By stat:** fouls won 1,276, fouls 380, shots on target 261, shots 206, cards 92.

**How often each book's price is above the market's chance** (all judged lines at 40 minutes) [M]:

| Book | Lines judged | Share above the market's chance |
|---|---|---|
| Bet365 | 30,924 | 9.5% |
| Paddy Power | 29,562 | 3.9% |
| Sky Bet | 33,710 | 1.0% |

**Volume.** About 18 bets a match pass at 40 minutes, so about 175 in a full round. That is far above the target of 15 a week. Volume is not the constraint; whether they are value is [M, I].

## 4. Exploratory only: decides nothing

These are cut after the fact. There are 2 thresholds × 3 times, plus 2 splits × 3 times, plus 5 stats × 3 times: 27 cuts. One or two would look good by chance alone [I].

- **Threshold.** At 2%, returns were −1.0p, −0.2p and +5.2p at 40 minutes, 3 hours and 24 hours. At 5%, they were +9.1p, +8.5p and +15.1p. The 24-hour cut at 5% clears zero: +2.3p to +28.0p, 2,401 bets. It is one cut of many and is not adopted [M].
- **The skill's check flag** (10% or more above the next best book), at 40 minutes:
  - Flagged: 1,885 bets, landing 19.5%, +2.8p, interval −11.6p to +17.3p.
  - Not flagged: 330 bets, landing 72.1%, +4.2p, interval −3.1p to +11.5p.

  At 24 hours, the not-flagged cut clears zero: +7.0p, interval +0.2p to +13.8p, 548 bets [M]. The flagged bets are long shots, and the skill confirms them on screen before betting [F: SKILL.md step 2].
- **By stat,** at 40 minutes:
  - Fouls: +29.5p (−5.8p to +64.9p, 380 bets).
  - Fouls won: +0.0p (1,276).
  - Shots: +5.0p (206).
  - Shots on target: −24.3p (261).
  - Cards: too few (92).

  Shots on target was negative at every time, and "not value" at 3 hours [M].
- **By price,** passed bets, return per £1 [M]. These are 6 more bands × 3 times, so the cuts above now number 45:

  | Price | 24 h | 3 h | 40 min | Bets at 24 h |
  |---|---|---|---|---|
  | up to 1.5 | +9.4p | +8.3p | +9.1p | 416 |
  | 1.5 to 2 | +10.8p | +12.3p | +11.5p | 221 |
  | 2 to 3 | +17.3p | +12.5p | +11.2p | 324 |
  | 3 to 5 | +27.0p | +28.5p | +20.4p | 348 |
  | 5 to 10 | +3.9p | −2.7p | −13.2p | 876 |
  | over 10 | +5.8p | −3.6p | +5.4p | 910 |

  Prices of 5 and under were positive in every band at every time; above 5, about 60% of the bets, they were mixed. No intervals were worked out for these bands. Not adopted.

## 5. The feed checked against StatsHub's archive

On the 40 matches of milestone 3: the share of the archive's owner-book prices the feed matches exactly, for the same player, stat and line [M].

| Book | 24 hours | 3 hours | 40 minutes | Archive prices compared at 40 min |
|---|---|---|---|---|
| Bet365 | 66% | 83% | 84% | 3,652 |
| Paddy Power | 70% | 71% | 76% | 2,234 |
| Sky Bet | 52% | 58% | 65% | 1,104 |

- **When StatsHub stored its prices.** Agreement is highest at 40 minutes for every book, so its prices are most likely from close to kick-off rather than a day before. That closes the open question from milestone 3 only partly [I].
- **Why Sky Bet agrees less.** Sky Bet quotes fractions, and rounding them to decimals may differ between the two sources. That was not checked [U].
- **What the check shows.** The two feeds agree on most prices, which supports both as records of what was offered [I].

## 6. What this does not show

- **One season, one league, five stats,** 21 August to 6 December. Other leagues were not pulled.
- **Prices are as captured, not as placed.** A price in a snapshot may already have moved, or been limited, when a bet goes on. Bet365's ladders standing clear 9.5% of the time may partly be slow updates in the feed [U].
- **Books other than the owner's three are assumed to settle like the judged book** (ratio 1, as the gate assumes). Bet365 carries the count over. If the others mostly do not, the comparison favours Bet365 less than it looks [I].
- **The fair chances carry 10% weight.** The result is mostly about the market reference, not the model.

## 7. Decisions taken without asking (all before any result)

- **Exchanges left out** of the reference, matching StatsHub's book list.
- **The staleness rule** in section 1.
- **The 10-match floor** for a verdict.
- **Tackles not settled**, as FPL 2026/27 has no tackle counts.
- **Lines beyond the walk-forward ladder** (for example shots 4.5 and up) counted as "line not priced".

## 8. Recommendation on the feed (milestone 7)

- **The question.** Is £149 a month (the Pro plan, [F: vendor page, 9 Dec]) worth it for this?
- **What the trial settled.** On the evidence so far, the feed did not prove value. The bets the gate passes held their chance and made small, unproven gains.
- **More time will not settle it.** At 40 minutes the standard error is about 6p per £1 over 125 matches. Proving a true +3p edge would need roughly 17 times as many matches, about 2,100, or five to six full seasons [I: arithmetic on the interval].
- **What the feed does that StatsHub does not:** full ladders at all three books, and a way to replay any time before kick-off.
- **For the live search (Task 10),** StatsHub's `getOutliers` and `getPlayerStatsWithOdds` give the owner's three prices against other books without a subscription.

**Recommendation: cancel before the trial converts.** Keep the code: the client and the test can be re-run in a later trial or season [I].

## 9. The live search (Task 10, 9 December)

- **The pool now starts from `getOutliers`,** restricted to the owner's three books, four or more books, and shots, shots on target, fouls and fouls won. Its other books are UK sportsbooks only, as in the test [F: the tool's own filter note]. It has no card market and caps prices at 10 by default [F].
- **A new command, `fairprice.candidates`,** ranks the rows by the market alone: the owner's best price against the best other price to the power 1.07, at the 3% threshold. On the season's bets this screen kept 92.3% to 93.4% of the bets the full gate passed (by scan time), and 78.7% to 80.6% of the lines it kept went on to pass [M].
- **No stopping rule.** getOutliers sorts by its own edge, the best price ÷ the average − 1. On 5 rows checked by hand, the average covered exactly the books the row lists, the judged one included. With 4 or more books, a line then clears 3% only if that edge is at least about 2.2% [I: worked out from the two formulas]. Neither assumption is confirmed by StatsHub, and the rule would rarely end a scan: on the 12 to 14 December round, row 650 of 1,415 still showed 6.9% [M]. So the skill reads a fixed 3 pages instead.
- **Dry run,** 9 December, first page (30 rows) for the 12 to 14 December Premier League round: 23 candidates, 7 under the threshold [M]. All 23 were at Bet365, all marked `check`, most priced 5 to 10 and 20% to 80% above the next best book. One row listed Ezri Konsa in Arsenal v Bournemouth, which looks like a StatsHub team error; the XI check in step 1 would catch it [U].
- **Not aligned on purpose.** Step 9 still uses every book StatsHub lists, including books outside the UK. That is stricter than the test's reference, so some candidates will fail there [I].

- **Live run of the packaged skill,** 9 December, Man City v Chelsea (12 December). It was run by a separate agent reading the skill from scratch, not through the claude.ai upload. The steps ran as follows [M]:
  - 120 outlier rows from 4 pages gave 10 candidates, all at Bet365, all shots on target, all marked `check`.
  - 8 of the 10 went at the XI check: injured, or not starting.
  - Pedro Neto's two shots-on-target lines both passed the gate, at Bet365 10.0 and 2.375.
  - Both pass on the price gap alone: the model's chance was below the market's.

  Bet365 had not moved those prices since 8 December, while getMatchOdds' header said Bet365 was last refreshed a day earlier. They are more likely stale than value [I]. Sky Bet and Paddy Power had no player prices yet. The run found these faults in the skill, all fixed:
  - Step 2 named a field StatsHub does not return (`nowOnScreen`).
  - Step 9 credited checkBet with price ages it does not give.
  - Step 1 dropped the player ids the XI check needs, had no page limit, and ran the XI check after the price fetch.
