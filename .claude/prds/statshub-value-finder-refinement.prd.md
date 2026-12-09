# StatsHub value finder refinement

Source research: `reports/Football prop value finding.md` (8 December 2026, with an addendum from two podcast transcripts). Evidence marks used below are the report's: [F] full text read, [T] machine transcript of the speaker's own words, [S] search summary or show notes only, [M] measured by the research on public match data, [C] computed arithmetic, [I] inferred, [U] unverified.

## Problem
The owner of the StatsHub value finder skill runs it on most matchdays and it rarely returns a bet, so there is little to act on. The research shows this is a design outcome, not a market finding: the skill's stacked safety rules require the model to beat the best bookmaker price by 13% on two-way markets and 18-21% on over-only player props, and its rules for multiple legs cannot be met at all at equal prices [C]. Separately, several of the constants behind its fair prices are measurably wrong, so some bets it should pass are rejected and some it should reject are admitted [M].

## Evidence
- Owner's report: regular use over several weeks, "rarely finds picks". Not measured: picks were bet but never recorded, and the StatsHub account holds one saved pick. Assumption on the size of the problem; needs validation via a count of qualifying bets per scan once the new gate is in use.
- Required model edge under the current rules, recomputed in code: 13.0% / 18.0% / 21.3% at the 5% / 8% / 10% thresholds, at every price from 1.3 to 4.0 [C]. A bet cannot pass on price alone, because that needs a best price 12.9-18.3% above the second-best and the skill treats 10% or more as suspect [C].
- Published thresholds are far lower: Data Golf's total profit peaked at a raw model edge of 8% (golf) [F]; Buchdahl used 2% against a sharp price on football main markets [F]. Both are other markets; transfer to UK football props is an inference [I].
- Measured against match outcomes, the single dispersion figure is materially wrong for 8 of 11 stats, the venue factor has the wrong sign for fouls and cards, the position-vs-opponent step makes forecasts worse on all five stats tested, and a match-odds term improves team shots, shots on target and corners [M]. The shots, shots-on-target and tackles measurements rest on one partial season [U].
- No source read shows that 15 or more genuine value bets a week is attainable at Bet365, Sky Bet and Paddy Power, and no study tests UK player-prop prices against outcomes [U].
- No sharp reference price exists anywhere for player shots, fouls or tackles [F]. For team corners and cards, StatsHub already carries Pinnacle and Betfair Exchange prices that the skill does not use by name [F].
- Sky Bet and Paddy Power take their player-market prices from one supplier, Abelson, and Bet365 prices in-house, according to Abelson's chief betting officer [T]. That feed is a team expectancy times a player share. He names where it goes wrong: players out of position, the 45-60 minutes after lineups, matches not traded in play, an absent high-share player, and cards around suspensions [T]. His examples are goalscorer and card prices; applying them to shots, fouls and tackles is an inference [I].

## Users
- **Primary**: the skill's owner. UK recreational bettor, hands-on on matchdays, bets under £10 a time at Bet365, Sky Bet and Paddy Power only, needs 5-10 minutes to place a bet. Triggered whenever there are fixtures with prop prices, in any league those three books price.
- **Not for**: anyone betting at other bookmakers or exchanges, bettors wanting main match markets (result, goals, handicaps), or anyone needing audited proof of profitability.

## Hypothesis
We believe **one decision gate set near a raw model edge of 8-10%, fair prices built on measured per-stat constants, and a candidate pool built from pricing-error situations and priced across every line at all three books** will **turn scans that return almost nothing into scans that return a usable list of genuine value bets** for **the skill's owner**.
We'll know we're right when **matchday scans produce 15 or more qualifying bets a week over four consecutive matchweeks, and the fair probabilities behind them are shown to be calibrated against historical match outcomes in a one-off backtest**.

## Success Metrics
| Metric | Target | How measured |
|---|---|---|
| Qualifying bets per week | 15 or more, over four consecutive matchweeks | Count stated at the end of each scan and tallied for four weeks (agreed by the owner; no other logging) |
| Calibration of fair probabilities | Predicted and observed frequencies agree within TBD points per bin, for each stat | One-off walk-forward backtest against historical match outcomes. Tolerance TBD — needs validation via the first backtest run |
| Improvement over current constants | Lower forecast error than the v4 constants on every stat priced | Same backtest, old constants against new |
| Scan cost | More players priced per scan than v4 at the same call budget | Count of players fully priced per scan. Baseline TBD — needs validation via one v4 scan |
| Time to act | A pick can still be placed 5-10 minutes after it is shown | Owner's judgement during the four-week trial |

## Scope
**MVP** — a revised skill in which (1) a single gate replaces the stacked ones, (2) fair prices use measured per-stat constants in place of single placeholders, and (3) the one-off backtest has been run and its result is stated in the skill. This is the minimum that tests both halves of the hypothesis: more bets pass, and the prices behind them are checked against outcomes.

**In scope after the MVP**
- Candidate pool built from pricing-error situations (role or position change, set-piece or penalty duty, absent teammates, transfers, match-odds moves, settlement-rule differences) instead of hit-rate screens.
- A watchlist prepared before lineups are announced, saying which players would be mispriced if they start in which role, so the owner can act in the window after team news.
- Disagreement between Bet365 and the Sky Bet / Paddy Power pair treated as the main market signal, since they are the only two independent opinions.
- Every line of a player's ladder priced at all three books from one distribution.
- A separate fair price per bookmaker settlement rule (non-starter, substitute and extra-time treatment).
- Player-prop scanning timed to confirmed lineups; team props earlier.
- Team corners and cards priced against the Pinnacle and Betfair Exchange prices StatsHub already carries.
- Multiples built only from bets that passed the singles gate; bet builder joint prices that reflect measured correlations.
- Any outside data source, free or paid, where it measurably improves prices or coverage.

**Out of scope**
- Closing-price tracking on props — the owner considers prop closing prices useless; the evidence read is mixed and the current review rule would show a 7% loss by construction [C].
- An ongoing logging, snapshot or proof regime — the owner declined it. Consequence recorded under Risks.
- Main match markets (result, goals, both teams to score, handicaps) — not wanted.
- Betting at other bookmakers or exchanges — other books' prices are reference only.
- Designing around account restrictions — stakes are under £10 and the owner accepts the risk for now.
- Staking changes — flat small stakes stay.

## Delivery Milestones
<!-- Business outcomes, not engineering tasks. /plan turns each into a plan. -->
<!-- Status: pending | in-progress | complete -->

| # | Milestone | Outcome | Status | Plan |
|---|---|---|---|---|
| 1 | One gate | A bet passes on a single stated edge requirement, with the setting chosen by the milestone 3 backtest; scans stop returning empty because of stacked rules | complete (8 December 2026): one test, price x (0.9 market + 0.1 model) - 1 >= 3%, worked out by the pricing command; the stacked rules are gone. On the owner's choice it is market-heavy, so scans of mainstream Premier League lines will still mostly return nothing until milestone 4 | built directly on the owner's decision; design recorded in `reports/Fair price backtest.md` |
| 2 | Corrected fair prices | Fair odds for each stat use measured constants, match odds and realistic minutes, and differ by bookmaker where settlement rules differ | complete (upload check passed 9 December 2026: claude.ai ran the bundled command on the step 8 example, 5 prices judged, 1 passed, as expected) | `.claude/plans/statshub-value-finder-refinement.plan.md` |
| 3 | Prices checked against outcomes | The owner can see, per stat and league tier, whether the fair probabilities are calibrated, and which to trust | complete (8 December 2026; `reports/Fair price backtest.md`) | `.claude/plans/statshub-value-finder-refinement-m3-backtest.plan.md` |
| 4 | Wider, better-aimed search | Each scan prices several times as many players and lines, starting from situations where prices are likely wrong, at the time of day prices are most actionable | complete (9 December 2026): the pool now starts from `getOutliers` at the owner's books, ranked by a new candidates command. The pre-registered season test (Premier League, 125 to 140 matches, `reports/Wider search.md`) was consistent with value at all three scan times but not proven: +3.0p in the pound 40 minutes before kick-off, +9.7p at 24 hours, neither interval clear of zero. Dry run on the 12 to 14 December round: 23 candidates from the first 30 rows, all at Bet365 and all marked `check` | `.claude/plans/statshub-value-finder-refinement-m4-search.plan.md` |
| 5 | Team props against a sharp price | Corners and cards bets are judged against Pinnacle and the exchange where StatsHub has them | pending | — |
| 6 | Multiples and builders that can pass | Multiples and bet builders are offered when genuinely priced above fair, instead of never | pending | — |
| 7 | Open market facts settled | The owner knows whether a paid feed of the three books' prop prices exists and is worth keeping, and how much each book's margin varies by price | pending; partly answered by milestone 4: the feed exists (UK Odds API returns all three books' shots, shots on target, fouls, fouls won and cards) and the recommendation is to cancel it, owner to decide (`reports/Wider search.md` section 8) | — |

## Open Questions
- [x] Gate setting: the research gives two equivalent options (keep the 40% market weight with a 3% threshold, or 20% with 5%), both near a raw 8-10% model edge. Decided 8 December 2026: the backtest decides between them.
- [x] Gate setting after the backtest (8 December 2026). Decided by the owner the same day: the market-heavy gate (about 90% market weight), with volume to come from the wider search. The rule fixed in advance picks 40% market weight with a 3% threshold and accepts it on 36 bets, which is too few to separate anything. On all 40 matches both settings lost about 15p in the pound, the market weight that fits results is about 0.9, and bets the model called value lost as much as the rest [M: `reports/Fair price backtest.md`]. Following the evidence means a market-heavy gate that passes close to nothing on Premier League shots, shots on target and fouls, which conflicts with 15 bets a week. Owner to decide before milestone 1.
- [x] Backtest pass mark, fixed before results were seen: ten bins by fair chance; a bin passes within 2 points (2,100 lines or more) or two standard errors; "do not trust" if a bin holding a tenth of the lines misses by more than 3 points; "trust" if every bin passes; otherwise "caution". Verdicts ship in `constants.json` under `backtest`.
- [x] One-off backtest against historical match outcomes: accepted by the owner, 8 December 2026.
- [x] Per-scan count of qualifying bets for four weeks: accepted by the owner, 8 December 2026.
- [x] Sky Bet and Paddy Power share prices (owner-reported, 8 December 2026), except that Sky Bet is typically a little shorter on markets where it offers Super Sub. So the owner has two independent price sources, Bet365 and the Sky Bet / Paddy Power pair, not three; agreement between Sky Bet and Paddy Power is not confirmation. Where both offer a market and only Sky Bet's carries Super Sub, the two are different bets at different prices.
- [x] Bet365 and Paddy Power rules. Owner-reported, 8 December 2026 (from the owner's experience; no clear published source, and not checked against rule pages):
  - Non-starters: Bet365 voids a player bet if he does not start; Paddy Power does not.
  - Extra time: not counted at Bet365 or Paddy Power. (Sky Bet: 90 minutes unless the market says "Including Extra Time" [F].)
  - Super Sub at Bet365: shots, shots on target and goals in at least the top five European leagues; nearly all player props in the Premier League.
  - Super Sub at Sky Bet: nearly all player props in all top five leagues. Sky Bet's own page lists more competitions as well (EFL, Scottish Premiership, UEFA club competitions, domestic cups) [F]; its market list could not be read.
  - Super Sub at Paddy Power: Premier League only, all markets. A search summary read during the research suggested more competitions [S]; the owner's report is taken as the working rule.
  - Treat the coverage lists as working rules that can change; the skill should say which rule it assumed for each fair price.
- [x] UK Odds API seven-day trial: the owner agreed to run it, 8 December 2026. Start it only when the checks it feeds are ready, since the trial lasts seven days. First thing to establish: whether it returns Bet365 shots and fouls, which is the vendor's own untested claim.
- [ ] Should the margin assumed on over-only props rise with price? The direction is supported on main markets [F]. On Premier League shots, shots on target and fouls it is now measured in the same direction: the best price anywhere returned +£0.04 per £1 at odds under 1.5 and -£0.19 at 3 and over; Bet365 -£0.14 and -£0.28 (40 matches, 8 December 2026) [M]. Not yet built into the skill. The season test (9 December 2026) points the same way for passed bets only: positive in every band at 5 and under, mixed above 5 [M, exploratory: one of 45 cuts, not adopted].
- [x] Lower leagues: softer in the owner's experience (owner-reported, 8 December 2026; no source read confirms or denies it), but not a priority. Cover them where prices exist; do not build anything specifically for them.
- [x] YouTube transcripts: resolved 8 December 2026. The two most relevant recordings were transcribed from the podcast's audio feed; findings are in the report's addendum.
- [ ] Do the supplier's known weak points (position, lineups, absences) show up in shots, fouls and tackles prices as they do in goalscorer prices? Untested [I]. The API trial did not test it either: it had no lineup or absence data beyond who started. The four-week trial can show it.
- [x] UK Odds API trial: decided by the owner, 9 December 2026: cancel at the end of the week, before it converts to the £149 Pro plan (as recommended in `reports/Wider search.md` section 8). The owner cancels it; no reminder set.
- [x] Cap candidates at a price of 5? Decided by the owner, 9 December 2026: no cap. The season test's price bands are exploratory and stay a note beside picks.

## Risks
| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| The lower gate admits bets that are not value because the model is wrong | Medium | High | Milestone 3 before the wider search is trusted; state per stat which prices passed the backtest |
| No feedback loop: with logging and closing prices out of scope, results will not show within a season whether the method works (about 1,600 bets needed at a 5% edge and odds of 2.0 [C]) | High | High | One-off backtest in bulk; owner informed of the limit |
| 15 genuine bets a week is not attainable at three books | Medium | Medium | Treat 15 as a target to test over four weeks, not a guarantee; report the count honestly, including zero |
| Accounts restricted: 46.78% of restricted UK accounts were in profit [F]; a tier-one operator is reported to score bets on closing prices, props included [T]; sources disagree on whether small stakes help [U] | Medium | High | Out of scope by the owner's choice; revisit if a restriction occurs |
| Measured constants for shots, shots on target and tackles rest on one partial season | Medium | Medium | Re-measure when more data is available; mark those stats as less secure |
| Substitute and settlement rules are owner-reported, have no clear published source, and can change | Low to medium | Medium | State the assumed rule beside each fair price; the owner corrects it when a book changes |
| Only two independent price sources (Bet365, and Sky Bet / Paddy Power together), with Sky Bet shading Super Sub markets, so apparent gaps between books may be rule differences, not value | High | Medium | Separate fair price per settlement rule (milestone 2); never count Sky Bet and Paddy Power as two confirmations |
| Remote betting duty rises on 1 April 2027 and may widen margins [S] | Low | Medium | Re-check assumed margins after that date |

---
*Status: DRAFT — requirements only. Implementation planning pending via /plan.*
