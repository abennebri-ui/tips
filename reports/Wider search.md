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
