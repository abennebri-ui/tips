# Verification of practitioner claims on prop value finding, and arithmetic check of the method

All pages were fetched and read on 8 December 2026. This file checks claims made in `professional_methods.md` and `external_data_sources.md` (both written from search snippets) against the full text of the primary sources, and recomputes the notes' own arithmetic.

How to read each finding:

- Read status: FULL (whole article read), PARTIAL, or FAILED.
- Verdict against the earlier notes: CONFIRMED, CORRECTED (old -> new), UNVERIFIED, or NEW (a point the earlier notes did not have).
- Type: "source states" (data or a description published by the source), "opinion" (a named professional's view), or "my computation" / "my inference".
- "US" marks material from American sports that is being transferred to football by analogy.
- "The method" means the rules in the local skill file `statshub-value-finder/SKILL.md` (over-only player props; market probability = 0.93 / second-best fresh price; final probability = 0.4 x market + 0.6 x model; required edge 5%, 8% or 10% on the best price).

## 1. Joseph Buchdahl: value betting against Pinnacle's fair price, margin removal, the crowd as reference, account life, props

### Takeaway
Buchdahl's method and 2% threshold are confirmed, but the earlier note paired the wrong yield with it: 3.4% was the yield for every price above Pinnacle's fair price (a 0% threshold), while at the 2% threshold his backtests gave 5.7% to 6.6% and his long-run record is 4.90% on 26,960 selections, with about a third of the value gone by the close. He did compare four margin-removal models (equal margin is clearly worst; the other three are close), he gives no figure for how long accounts last, and nothing he has published on the reachable sites covers props, corners or cards.

### Cited Findings

**The method and the threshold**
- CONFIRMED. The live selections page says it showed bets "specifically where at least 2% value can be found" against Pinnacle's margin-removed price. NEW: the service has stopped. "Since Pinnacle have discontinued their free API odds feed, from the 2025/26 season I am no longer posting the weekly Wisdom of Crowd value selections on this page." Last selections 30 May 2025. Page updated 7 Dec 2026. Read: FULL (the linked results spreadsheet was not opened). Source states. — [football-data.co.uk, Wisdom of Crowd bets](https://www.football-data.co.uk/wisdom_of_crowd_bets)
- CONFIRMED. Fair-odds formula for a three-way market: "Of = 3O/(3-MO)"; his example turns 6.25 into 7.5 at an 8% margin. Posted 19 Aug 2015. Read: FULL. Source states. — [football-data.co.uk blog, The Wisdom of the Crowd](https://www.football-data.co.uk/blog/wisdom_of_the_crowd.php)

**Yield figures**
- CORRECTED. Old: "about 3-4% yield at a 2% threshold". New: the 3.4% figure is for a 0% threshold. The 2015 article (seasons 2012/13 to 2014/15, 22,318 games, 66,954 odds) says: "Betting every home, draw or away price (22,281 in total out of the possible 66,954) where the best market price was longer than the fair Pinnacle price ... gave a yield of 3.4%", and "The average advantage over the modelled fair prices was 2.2%". The 22,281 bets and 3.4% are CONFIRMED as numbers. Read: FULL. Source states. — [football-data.co.uk blog, The Wisdom of the Crowd](https://www.football-data.co.uk/blog/wisdom_of_the_crowd.php)
- NEW. The same article's table by threshold (bets / actual yield / average expected advantage): over 0%: 22,281 / 3.40% / 2.23%; over 1%: 14,837 / 4.60% / 3.07%; over 2%: 9,196 / 6.63% / 4.04%; over 3%: 5,474 / 8.83% / 5.11%; over 4%: 3,243 / 12.70% / 6.26%; over 5%: 1,927 / 13.22% / 7.51%. Prices shorter than Pinnacle's fair price: 44,673 bets, yield -3.08%. Blind betting at Pinnacle's fair prices: 0.08%. Source states. — [football-data.co.uk blog, The Wisdom of the Crowd](https://www.football-data.co.uk/blog/wisdom_of_the_crowd.php)
- NEW. Long-run record at the 2% threshold: "26,960 1X2 bet selections ... (minimum expected value of 2%) ... final yield of 4.90% (average odds 3.83)", against an expected 4.13% measured when the bet was found and 2.88% when re-measured against Pinnacle's closing odds. "After nearly 16,000 live-published bet selections, the methodology works". The blog archive lists this article under May 2022. Read: FULL. Source states. — [football-data.co.uk blog, Wisdom of the Crowd betting system and closing odds](https://www.football-data.co.uk/blog/wisdom_of_crowd_betting_system_closing_odds.php)
- UNVERIFIED. Old: "3.7% profit over about 18,000 live suggestions since 2015". That figure came from pinnacleoddsdropper.com, which could not be reached. The primary site's own figures are the two in the bullet above (nearly 16,000 live selections; 4.90% on 26,960 including the back-test years). — [football-data.co.uk blog, closing odds article](https://www.football-data.co.uk/blog/wisdom_of_crowd_betting_system_closing_odds.php)
- NEW. Value decays before kick-off: "as much as a third of the bets shown to have some positive expected value will lose all of it by closing". His t-test gave p = 0.05 for actual returns against the closing-odds expectation and 0.47 against the expectation when the bet was found, so the actual results sat closer to the value measured at the time of the bet. Source states. — [football-data.co.uk blog, closing odds article](https://www.football-data.co.uk/blog/wisdom_of_crowd_betting_system_closing_odds.php)
- NEW. Many "value" prices are also arbitrage positions, which is what bookmakers watch for: arbitrage existed in 19.0% of all 74,100 matches, but in 48.8%, 60.3% and 73.0% of the bets at 2%, 3% and 5% value. Source states. — [football-data.co.uk blog, closing odds article](https://www.football-data.co.uk/blog/wisdom_of_crowd_betting_system_closing_odds.php)

**Which margin-removal method is most accurate**
- CORRECTED. Old: "Buchdahl's ranking of his four variants was not read". New: the updated paper (dated 23 June 2017) tests four models on Pinnacle closing 1X2 odds, 11 Aug 2007 to 4 Jun 2016, 136,876 games, 410,628 odds. Blind-bet yield at each model's "fair" odds (zero is perfect): Pinnacle's raw odds -3.36%; equal margin -0.56%; margin proportional to odds +0.1%; odds ratio -0.20%; logarithmic +0.07%. Read: FULL. Source states. — [football-data.co.uk, The Wisdom of the Crowd updated (PDF)](https://www.football-data.co.uk/The_Wisdom_of_the_Crowd_updated.pdf)
- NEW. Value-bet test of the four models (22 divisions, 27 Jul 2012 to 17 May 2017, 37,303 matches, best prices from Betbrain). Bets / actual yield / expected yield / average odds:
  - Equal margin: over 0%: 37,157 / 1.57% / 2.73% / 4.15; over 2%: 16,119 / 3.34% / 5.16% / 5.31; over 5%: 5,107 / 6.77% / 9.43% / 8.02.
  - Margin proportional to odds: over 0%: 36,395 / 2.51% / 2.27% / 3.31; over 1%: 24,057 / 3.59% / 3.19% / 3.49; over 2%: 14,967 / 5.71% / 4.23% / 3.82; over 3%: 9,065 / 8.30% / 5.39% / 4.32; over 4%: 5,519 / 12.05% / 6.63% / 4.95; over 5%: 3,400 / 11.78% / 7.98% / 5.74.
  - Odds ratio: over 0%: 36,529 / 2.36% / 2.44% / 3.7; over 2%: 15,213 / 4.47% / 4.61% / 4.54; over 5%: 4,038 / 8.84% / 8.67% / 7.21.
  - Logarithmic: over 0%: 36,496 / 2.32% / 2.31% / 3.36; over 2%: 15,169 / 5.36% / 4.28% / 3.94; over 5%: 3,508 / 13.45% / 8.10% / 6.11.
  Source states. — [football-data.co.uk, updated PDF](https://www.football-data.co.uk/The_Wisdom_of_the_Crowd_updated.pdf)
- NEW. His own verdict is cautious. "Based on actual returns the 'odds ratio' model appears to fit expectation best of all, although it's impossible to determine if that is simply the result of chance"; "it is not clear which model ... offers the best means"; the equal-margin model "fails to accurately define the 'true' odds". He keeps margin-proportional-to-odds "for the sake of simplicity". Opinion based on his data. — [football-data.co.uk, updated PDF](https://www.football-data.co.uk/The_Wisdom_of_the_Crowd_updated.pdf)
- Scope limit. Every test is on 1X2 (three-way) match odds. The paper has nothing on two-way, one-sided or prop markets. — [football-data.co.uk, updated PDF](https://www.football-data.co.uk/The_Wisdom_of_the_Crowd_updated.pdf)

**The sharp market as reference**
- CONFIRMED (with a qualifier). Old: his position is "effectively 100% weight on the sharp market". The primary paper treats Pinnacle's margin-removed closing odds as the "true" price and says bet365, Betvictor, Ladbrokes and William Hill "are not efficient and do not provide an accurate measure of 'true' outcome probabilities". Sample margins: Pinnacle 2.7%, Betvictor 4.1%, bet365 5.5%, William Hill 7.4%, Ladbrokes 7.8%. The qualifier is the closing-odds result above: a third of the value measured at bet time disappears by the close. Source states / opinion. — [football-data.co.uk, updated PDF](https://www.football-data.co.uk/The_Wisdom_of_the_Crowd_updated.pdf)
- CONFIRMED. Old: "more high-value opportunities at longer odds". The paper: "more higher-value opportunities exist at longer betting prices ... greater variance in the ratio between best market odds and 'true' Pinnacle odds the longer they are". Average odds rise from 3.31 at a 0% threshold to 5.74 at 5% (margin-proportional model). — [football-data.co.uk, updated PDF](https://www.football-data.co.uk/The_Wisdom_of_the_Crowd_updated.pdf)
- NEW. How often value appears: "Typically about a third of books in my sample had some sort of value price"; "Around 60% of these value opportunities were found in books that were still overround" at best prices (best-price books averaged 100.6%). — [football-data.co.uk, updated PDF](https://www.football-data.co.uk/The_Wisdom_of_the_Crowd_updated.pdf)
- CORRECTED. Old: a Pinnacle article "reports that only 6.6% of odds on average hold 10% or more value and 1.8% hold 20% or more"; author and basis unknown. New: the author is Joseph Buchdahl, dated 24 June 2021. The percentages describe Pinnacle's own opening prices measured against Pinnacle's own margin-removed closing prices (158,092 matches, 474,276 1X2 odds), not soft-book prices: 29.7% of opening odds had expected value above 0, 21.7% above 2%, and "By the time we reach the threshold of 10%, only 6.6% of odds will hold such value on average, and at 20% it's just 1.8%." Read: FULL. Source states. — [Pinnacle Betting Resources, How much value is there in soccer betting markets?](https://www.pinnacle.com/betting-resources/en/betting-strategy/how-much-value-is-there-in-soccer-betting-markets/b3d266z5ruaaxjna)
- NEW. Best price at a soft book is itself a signal. Across 16,974 matches and 299,619 closing 1X2 odds since 2019/20 (Pinnacle, bet365, Bwin, Interwetten, William Hill, BetVictor), losses were "much reduced for bet365, Interwetten, and BetVictor, and indeed has actually turned profitable for Bwin and William Hill" when that book was best in the market (p = 0.1% for the five recreational books combined, 79% for Pinnacle). Dated 12 Nov 2021. Read: FULL. Source states. — [Pinnacle Betting Resources, A tale of two bookmakers](https://www.pinnacle.com/betting-resources/en/educational/a-tale-of-two-bookmakers-sharp-vs-recreational-models/mc22s4yrepqa8uhh)

**Value retention by Pinnacle limit and by time before kick-off (NEW)**
- Published on Buchdahl's site on 9 Oct 2026 (no byline visible on the page, so authorship is not confirmed). Data: 61,979 settled value bets logged by the ValueBetFactory tool, May 2025 to Oct 2026, of which 33,525 football. "Retention" is average closing line value divided by the expected value logged when the bet was placed. Retention by Pinnacle's stake limit on the market: under $250: 30% (6,178 bets, logged value 9.2%, closing value 2.8%); $250 to $500: 28%; $500 to $1,000: 42%; $1,000 to $2,000: 62%; $2,000 to $5,000: 78%; over $5,000: 73%. Read: FULL. Source states. — [football-data.co.uk blog, Pinnacle's Limit as a Confidence Meter](https://www.football-data.co.uk/blog/pinnacle_limit.php)
- Same article, by time: for bets found more than 24 hours before kick-off, retention across the six limit bands was 6%, 12%, -1%, 3%, 11% and 26%. "More than 24 hours before kick-off, almost all logged value disappeared, whatever the limit." "A bet showing 3% EV was worth roughly nothing at the close if Pinnacle's limit was below $250, but around 2% if it was above $2,000." Source states. — [football-data.co.uk blog, Pinnacle's Limit as a Confidence Meter](https://www.football-data.co.uk/blog/pinnacle_limit.php)
- Same article, advice: "Treat logged EV as an upper bound, and discount it more heavily when Pinnacle's limit is low."; "Raise your minimum EV threshold for low-limit markets."; "Be sceptical of value found a day or more before kick-off."; "Track your own retention." Opinion. The data are main markets from one tool, not props. — [football-data.co.uk blog, Pinnacle's Limit as a Confidence Meter](https://www.football-data.co.uk/blog/pinnacle_limit.php)

**Volume against a high threshold (NEW)**
- Buchdahl, 24 Apr 2023: with 1,000 bets at odds 2 and 5% expected value, the standard deviation of yield is 3.16% and the chance of a loss is "about 6%"; with 100 bets it is "about 31%". He found "roughly 20 times the available number of betting opportunities where expected value was at least 5%, compared to where it was at least 20%", and concluded "there isn't a sufficient availability of higher expected value opportunities to fully justify this more selective strategy relative to one that seeks to maximise volume and reduce variance" ("a narrow 3-2 victory for volume"). Read: FULL. Source states / opinion. — [Pinnacle Betting Resources, To bet high volume or high value](https://www.pinnacle.com/betting-resources/en/educational/to-bet-high-volume-or-high-value-that-is-the-question/ueh2jtz9rg3cf84e)
- UNVERIFIED wording. Old: "it might take several thousand bets before chance can be confidently ruled out" for a 5% edge at evens (from pinnacleoddsdropper.com, unreachable). The primary article above gives the same order of size: 1,000 bets still leave about a 6% chance of loss. — [Pinnacle Betting Resources, To bet high volume or high value](https://www.pinnacle.com/betting-resources/en/educational/to-bet-high-volume-or-high-value-that-is-the-question/ueh2jtz9rg3cf84e)

**How long accounts last**
- No number is given anywhere read. The strongest statements: bookmakers offering such prices "won't like a customer consistently exploiting such generosity ... they can often expect to have their betting activity curtailed" (2015), and "try it for a few months with stakes larger than your 7-year-old's pocket money with no other attempt to disguise your activity, and if you don't find yourself restricted by any bookmakers, I'll wager you must be the betting equivalent of the Invisible Man" (2022). Opinion. — [2015 article](https://www.football-data.co.uk/blog/wisdom_of_the_crowd.php); [closing odds article](https://www.football-data.co.uk/blog/wisdom_of_crowd_betting_system_closing_odds.php)
- "It's actually easier to systematically find expected value at a recreational bookmaker"; "Many recreational numbers, after all, are intentionally inefficient and designed to attract more customers"; "the estimated 5% of customers who know this and try to exploit it"; "It's much easier to look sharp at a recreational bookmaker than at Pinnacle." Dated 5 June 2020. Read: FULL. Opinion. — [Pinnacle Betting Resources, To restrict or not to restrict](https://www.pinnacle.com/betting-resources/en/educational/to-restrict-or-not-to-restrict-that-is-the-question/7h72dyzcczxjzdzs)
- Bookmakers judge customers by "how the odds move after the bettor bets on them and the bettor's closing line value." Opinion. — [Pinnacle Betting Resources, A tale of two bookmakers](https://www.pinnacle.com/betting-resources/en/educational/a-tale-of-two-bookmakers-sharp-vs-recreational-models/mc22s4yrepqa8uhh)
- His site's page promoting an odds-drop alert tool (an affiliate page) lists disguises: "making multiple rather than single bets, avoiding best-in-market prices, and keeping stakes to smallish 2-figure sizes." Undated. Read: FULL. Opinion in a commercial context. — [football-data.co.uk, Pinnacle Odds Dropper page](https://www.football-data.co.uk/pinnacle_odds_dropper.php)

**Props, corners, cards, derivatives**
- Nothing found. His Pinnacle author page lists 73 articles; none is about props, corners, cards or derivative markets by title. — [Pinnacle Betting Resources, author page](https://www.pinnacle.com/betting-resources/en/author/joseph-buchdahl)
- His blog archive has two pieces with relevant titles, "Beyond the Scoreline: Why Corners, Cards, and Shots Matter for Gamblers" (Jul 2025) and "5 Tips for Creating a Build-a-Bet" (Feb 2024). They look like guest or sponsored posts and were not read. — [football-data.co.uk blog archive](https://www.football-data.co.uk/blog/archive.php)

### Inferences
- My inference: the fair comparison for the method's thresholds is Buchdahl's 2% threshold producing a 4% to 5% expected edge and a 4.9% realised yield on main markets with a sharp reference. The method demands 5% to 10% after blending, with no sharp reference at all.
- My inference: Buchdahl's finding that equal-margin removal overstates value on longer prices (expected 2.73% against actual 1.57%, and 9.43% against 6.77% at the 5% threshold) is a warning about the method's flat 7% haircut, which is an equal-margin adjustment applied to prices from about 1.3 to 4.0. If prop margins also load more heavily on longer prices, a flat haircut is too harsh on short prices and too generous on long ones. Section 7 (table G) shows the size of the difference. This transfers a 1X2 result to one-sided props and is not tested.
- My inference: the Oct 2026 retention study bears directly on props even though it used main markets. Props are the lowest-limit markets there are, and the method's scan usually runs well before line-ups. On that evidence, an edge logged a day ahead in a low-limit market should be assumed to keep only a small part of its value.
- My inference: the 2023 volume-versus-value article argues against very high thresholds when they cut the number of bets sharply. The method's 8% to 10% blended thresholds (13% to 21% on the raw model, section 7) put it at the low-volume end.

### Gaps
- No Buchdahl figure for how long soft-book accounts last, and no results split by soft bookmaker beyond the best-in-market study above.
- Nothing by Buchdahl on props, corners, cards or one-sided markets. The margin-model comparison has not been repeated on two-way or over-only markets in anything read.
- The live results spreadsheet on the Wisdom of Crowd page was not opened, so the final live record to May 2025 is not recorded here.
- Downloaded but not read for lack of time: his blog pieces on opening-price wisdom, Pinnacle efficiency, closing odds, the favourite-longshot bias, model testing and back-testing.
- pinnacleoddsdropper.com is not on the allowed host list, so the two claims sourced from it stay UNVERIFIED.

## 2. Pinnacle Betting Resources: margin removal, props, corners and bookings, closing line value, and which football prop markets Pinnacle lists

### Takeaway
Pinnacle's own articles contain no margin-removal method and no Poisson or negative binomial treatment of corners, cards or player stats; what they add is a statement that football player props are "small stakes" with accounts limited for finding value, and useful base rates for corners and cards. Pinnacle's site shows corners and bookings as league-level categories (handicap, total, money line, team total) and a generic player-prop glossary; no shots, fouls or tackles player markets were seen, though match pages could not be loaded.

### Cited Findings

**Player props (football)**
- NEW. Luke Petty, 4 June 2020: "The market is also generally a small stakes one, with bookmakers often limiting accounts that have shown they can find value in Player Props markets, so finding a sustainable strategy can become difficult." Also: "Occasionally, lines can also be found on player cards, assists, total passes and many other actions."; "In some ways, substitutes act as an extra margin for bookmakers"; value comes from "a player playing further forward than expected, taking over penalty duty or becoming the target of a team's set piece routines"; "probabilities are often line-up-related". 84 of 1,072 Premier League goals in 2018/19 were penalties. Read: FULL. Opinion plus one statistic. — [Pinnacle Betting Resources, Soccer player props](https://www.pinnacle.com/betting-resources/en/soccer/soccer-player-props-goalscorer-betting-in-soccer/4yyjg2tjsuh4nlcz)
- NEW. Pedro Calderón, 8 July 2026 (promotional, no numbers): names "anytime goal scorers, first goalscorers, or players to be booked" and "goals, shots on target, assists, tackles, or passes completed"; "Pinnacle offers a variety of player prop markets" (only goalscorer markets are described); "Minutes played are equally important"; "Rather than focusing solely on season averages, bettors should evaluate tactical matchups and likely game flow". Checklist: expected line-ups, set-piece duties, penalty takers, recent form, tactical match-ups, likely possession. Read: FULL. Opinion. — [Pinnacle Betting Resources, Which player prop markets offer the most value](https://www.pinnacle.com/betting-resources/en/soccer/which-player-prop-markets-offer-the-most-value-during-the-world-soccer-cup)

**Corners**
- NEW. "Pinnacle offers two different markets for corners betting - Total and Handicap - across the major soccer leagues in Europe and the Champions League." Example price: over 10 corners 1.909, under 1.917 (my computation: a 104.5% book). Premier League 2016/17 to 2020/21: the favourite won 55.6% of matches but had most corners in 63.6%; the average side won 5.7 corners at home and 4.7 away; the home side won the corner count in 54% of matches and the away side in 38%; rank correlation of goals scored with corners won 0.761 (0.662 for goals conceded); "fewer than 3% of corners have been converted into a goal". Game state and crossing style are named as drivers. Dated 21 Dec 2023. Read: FULL. Source states. No statistical model is given. — [Pinnacle Betting Resources, Corners betting in soccer](https://www.pinnacle.com/betting-resources/en/soccer/corners-betting-in-soccer-value-in-a-lesser-known-market/uty25tp3e3tfmlz5)
- A 9 June 2026 update says "Pinnacle offers two main corners betting markets: Total Corners and Handicap Corners" and mentions team corner totals. Read: FULL. — [Pinnacle Betting Resources, Corners betting in the World Cup](https://www.pinnacle.com/betting-resources/en/soccer/corners-betting-in-the-world-soccer-cup-finding-value-in-a-lesser-known-market)

**Cards and bookings**
- NEW. Calderón, 6 July 2026: Pinnacle "offers several cards betting markets": total cards, handicap cards, money line bookings, team total cards. Drivers named: defensive workload, pressing, the referee, game state. "Cards can also arrive in clusters." Read: FULL. Qualitative. — [Pinnacle Betting Resources, How to bet on cards in soccer](https://www.pinnacle.com/betting-resources/en/soccer/how-to-bet-on-cards-in-soccer)
- NEW. Andrew Beasley, 11 Mar 2022: "Pinnacle offers Handicap and Total cards markets for the Champions League, Premier League, La Liga, Bundesliga, and Serie A - all of these markets use a points system." Suggested inputs: tackles per game, fouls per game, cards per game, and the referee. Read: PARTIAL (key passages). — [Pinnacle Betting Resources, How to bet on cards](https://www.pinnacle.com/betting-resources/en/soccer/how-to-bet-on-cards-a-guide-to-betting-on-cards-in-soccer/ety2nhdtzvqgha2l)
- NEW. Beasley, 10 July 2023, Premier League base rates: 0.11 red cards per match; referees Gillett, Madley and Scott under 3 yellows a game against Attwell, Coote and Pawson over 3.5; in 2022/23 West Ham's matches had 98 yellows (2.6 a game) against Crystal Palace's 159 (4.2); about three quarters of bookings were for fouls; average minute of a time-wasting yellow 77, dissent 70, celebration 85. Read: FULL. Source states. — [Pinnacle Betting Resources, The data behind bookings](https://www.pinnacle.com/betting-resources/en/soccer/the-data-behind-bookings-in-soccer-what-to-consider-ahead-of-the-2023/2024-season/h6g28jzdl9plqbgb)

**Margins and margin removal**
- Pinnacle's two margin articles (15 Aug 2016 and 7 Nov 2018) explain how to calculate a margin only. Neither describes a method for removing it. The 2018 piece puts Pinnacle's Premier League 1X2 margin at 2% to 2.5% against up to 10% elsewhere and an industry average of 6%. Read: FULL. — [How to calculate betting margins](https://www.pinnacle.com/betting-resources/en/educational/how-to-calculate-betting-margins/sz9jzegz3nn9fvwt); [Learn more about Pinnacle's margins](https://www.pinnacle.com/betting-resources/en/betting-strategy/learn-more-about-pinnacles-margins/lah22jal3xrpkq42)

**Closing line value, top-down betting, short prices**
- NEW. "At recreational sportsbooks, consistently achieving CLV is a key factor in whether your account gets limited." Dated 15 Sep 2025. Read: FULL. Source states. — [Pinnacle Betting Resources, What is closing line value](https://www.pinnacle.com/betting-resources/en/educational/what-is-closing-line-value-clv-in-sports-betting)
- The top-down explainer (11 June 2025) is a generic description with no thresholds and nothing on props. Read: PARTIAL. — [Pinnacle Betting Resources, Top-down betting explained](https://www.pinnacle.com/betting-resources/en/educational/top-down-betting-explained-is-this-the-best-approach-for-a-new-sports-bettor)
- NEW, relevant to short-priced legs. Bryan Nicholson (Pinnacle), 18 July 2024: "The lower the odds and higher the potential strike rate means you realize your equity much quicker and eradicate a lot of the variance, hence why the big pro bettors love a good +EV short-priced favorite." Dan Abrams, 16 Mar 2026: "relative to the difficulty of finding sizable value on longshots, it really is harder to find an equivalent edge on big favorites." Read: PARTIAL (key passages). Opinion. — [Short-priced value bets](https://www.pinnacle.com/betting-resources/en/educational/short-priced-value-bets-are-they-worth-it); [The value of betting short odds](https://www.pinnacle.com/betting-resources/en/educational/what-bettors-need-to-know-about-the-value-of-betting-short-odds)
- US. Scott Cullen, 8 Dec 2025, on NFL props: "Because player prop markets are generally less efficient than main markets, there's often more room for variance in pricing"; "the limits are much higher for sides and totals compared to player props because sportsbooks tend to have greater confidence in pricing those main markets." Read: PARTIAL. Opinion. — [Pinnacle Betting Resources, How to find value in NFL player props](https://www.pinnacle.com/betting-resources/en/educational/how-to-find-value-in-nfl-player-props)

**Which football prop markets Pinnacle lists**
- CORRECTED. Old (external_data_sources.md): Pinnacle's bets-offered page "lists, for soccer, an anytime goalscorer market and an 'Over/Under Shots on Goal' player prop". New: the page is a glossary covering all sports and does not tie entries to a sport. Its player-prop list includes Anytime Goalscorer, First Goalscorer, Over/Under Goals, Over/Under Assists and Over/Under Shots on Goal next to basketball, baseball and American football entries; nothing says "Shots on Goal" is offered for football. It has no entry for player fouls, tackles or cards. CONFIRMED from the same page: "BOOKINGS ... can take the form of a Handicap, Money Line or Total ... In soccer a yellow card is worth one point and a red card is worth two"; "CORNERS ... can take the form of a Handicap, Money Line or Total". Read: FULL (rendered in a headless browser). Source states. — [Pinnacle, Bets and sports offered](https://www.pinnacle.com/en/future/bets-sports-offered)
- NEW. Pinnacle's sportsbook sitemap has 3,319 football league URLs, of which 853 end in "-corners" and 460 in "-bookings" (for example england-premier-league-corners and -bookings, england-championship-corners and -bookings, uefa-champions-league-corners and -bookings). There is no league category for player shots, fouls, tackles or player props in general. My count from the sitemap. — [Pinnacle sitemap](https://www.pinnacle.com/sitemap/sitemap.en.xml)

### Inferences
- My inference: Pinnacle can serve as a reference for match corners and bookings (totals, handicaps, team totals) in the major leagues, which supports what the earlier notes said about team props. Nothing read suggests it prices football player shots, shots on target, fouls or tackles.
- My inference: the Petty quote is the only football-specific statement from a sharp bookmaker's own site that prop winners get limited. It agrees with the US professionals in section 3 and conflicts with the SBC line in section 6 that cards and corners bets are "welcomed by bookmakers".
- My inference: the base rates above (home 5.7 and away 4.7 corners, a home/away ratio of about 1.21) can be set against the method's venue factors of 1.08 and 0.92 (ratio 1.17). They are close, though the Pinnacle figure covers five Premier League seasons ending 2020/21 and only corners.

### Gaps
- Match pages on pinnacle.com did not load their odds in the headless browser (the page shell loaded, the market data did not), so the player markets inside a live Premier League match could not be listed. Pinnacle's prop limits and prop margins for football were not found on its own site.
- No Pinnacle article was found that models corners, cards or player stats with a Poisson or negative binomial distribution. The one Poisson article read (29 May 2026) covers match scores only.
- Pinnacle has no article of its own on removing the margin; the method comparison exists only in Buchdahl's paper (section 1).

## 3. Unabated: top-down betting on props, the missing sharp reference, mean versus median, alternate lines, closing line value on low-limit props

All Unabated material is about US sports (NFL, NBA) and is transferred to football by analogy. The dates shown on the pages (31 July, 3 August, 6 October and 12 November 2026) look like republication dates; original dates are not shown.

### Takeaway
The key quotes are confirmed word for word, with two corrections: several closing-line quotes sit in a video transcript, not the article the notes cited, and one quote about de-vigging a single market maker could not be found. The important addition is a stated blend weight from a named professional: Unabated recommends 10% to 20% weight on a market-based projection and 80% to 90% on the bettor's own projection, and says prop edges are only "directionally correct".

### Cited Findings

**No sharp reference for props; top-down does not work on props**
- CONFIRMED and extended. Jack Andrews: "There is no sharpest sportsbook for props. At least, not yet."; "The sharpest sportsbooks in the world, such as Pinnacle and Bookmaker, typically hang low limits on NFL player props. $250 before gameday, and maybe $500 or above on gameday."; "Pinnacle doesn't even make their own prop lines. They outsource to Swish Analytics. If you've been told that the perfect line you should use for top-down betting in props is Pinnacle, you've been sold a load of jam."; "I stick with my assertion that there are no sharp prop books." Read: FULL. Opinion. US. — [Unabated, The biggest mistake you're making when betting NFL player props](https://unabated.com/post/the-biggest-mistake-youre-making-when-betting-nfl-player-props)
- NEW. Andrews: "You can't effectively use top-down betting on props."; "Don't bet the mean, you have to bet the median."; "Be careful with big edges you find in prop betting ... I'd advise that when betting props you use a stake size you are comfortable with but Kelly staking might not be the best way to go." Read: FULL. Opinion. US. — [Unabated, Profitable prop betting in 3 easy steps](https://unabated.com/post/profitable-prop-betting-in-3-easy-steps)
- NEW. Same NFL props article: "Given the inefficiency of prop markets, it's not unusual to find vastly different lines available in markets. Just shopping odds alone can give you a huge edge."; "you should always be willing to be suspicious of edges that appear too large"; "I wouldn't blindly trust any single player projection source ... blending all sources together is not a strong method either." Opinion. US. — [Unabated, NFL player props article](https://unabated.com/post/the-biggest-mistake-youre-making-when-betting-nfl-player-props)

**Mean versus median**
- CONFIRMED. "Sportsbooks aren't making their line based on the mean ... Instead, they use the median."; using mean projections "results in betting far too many overs". The note dated this "mid-2026 per search listing"; the page shows 31 July 2026, probably a republication. Read: FULL. Opinion. US. — [Unabated, NFL player props article](https://unabated.com/post/the-biggest-mistake-youre-making-when-betting-nfl-player-props)
- CONFIRMED. The props simulator runs a projection 10,000 times to give "fair prices for every total in the distribution"; "most sportsbooks price props based on the Median while your projection is based on the Mean. This is also why you shouldn't use a sportsbook's line as your projection." Read: FULL. Vendor description. US. — [Unabated, Learn about the props simulator](https://unabated.com/post/learn-about-the-props-simulator)

**Model against market weighting (NEW; the earlier note had read the title only)**
- "Prop lines are set somewhere around a player's median performance."; "We blend the median prop lines at various sportsbooks and work the distribution backwards in order to convert these median numbers to the mean projection implied by the lines."; "We weigh books with more recent moves somewhat heavier than books that haven't moved their lines." Read: FULL. Vendor description. US. — [Unabated, Introducing market-based prop projections](https://unabated.com/post/introducing-market-based-prop-projections)
- CORRECTED. Old: "No named professional's statement of a model/market weight for props was found." New: "We recommend starting with a 10- to 20-percent blend of market-based projection with an additional single projection source. If you're using multiple projection sources, decrease the weight of market-based projections accordingly." Andrews: "It's for regressing to the market and using the market as one of your blended sources of truth ... One person who popularized this approach is Bill Benter." "These aren't intended to be used strictly as a 'source of truth.'" Opinion / vendor recommendation. US. — [Unabated, Introducing market-based prop projections](https://unabated.com/post/introducing-market-based-prop-projections)
- Worked example in the same article (NBA): a projection of 12 points against an under 14.5 at -120 is a "nearly 29 percent edge ... It could be worth a bet if our threshold for firing prop edges is 25 percent or more. But if we blend in his market-based projection of 14.47 at 20 percent, we get a new projection of 12.51 points. The edge is down to 21.81 percent." The blend is applied to the projected mean, not to the win probability. Source states (an illustration, not a recommended threshold). US. — [Unabated, Introducing market-based prop projections](https://unabated.com/post/introducing-market-based-prop-projections)
- Andrews on how far to trust a prop edge: "This is such an inefficient market that you really can't say a 20 percent edge is a 20 percent edge. You know it's directionally correct and it's more correct than if it said a 5 percent edge, but don't bet 20 percent of your bankroll." Also: "Prop markets tend to not be as liquid. The jury is still out as to which, if any, books are truly sharp for props."; "Market-based projections are most likely to identify value against numbers that are outliers to the market if you're using them as your sole projection." Opinion. US. — [Unabated, Introducing market-based prop projections](https://unabated.com/post/introducing-market-based-prop-projections)

**The Unabated Line**
- CONFIRMED. "The Unabated Line is a blend of market-making books, curated on a sport-by-sport basis."; weights are proprietary; "our data science team examines which books reach the closing line the fastest"; "no one book is the sharpest at any single sport". Market makers named in this article: "Circa Sports, Bookmaker, Pinnacle and others". Read: FULL. Vendor description. US. — [Unabated, What is the Unabated Line?](https://unabated.com/post/what-is-the-unabated-line)
- UNVERIFIED. The quote "de-vigging one market maker line does not a sharp consensus make" and the list "Bookmaker, Circa, 3et, and a feed approximating Pinnacle" were not found in this article or in any Unabated page downloaded. — [Unabated, What is the Unabated Line?](https://unabated.com/post/what-is-the-unabated-line)

**Closing line value on props**
- CONFIRMED. Andrews: "People trip themselves up on props ... (CLV) doesn't mean anything in props. There are very few market-making books when it comes to props. There are very few market signals. There's not a lot of sharp money to the point where there's enough liquidity in the market. Sharp money is going to move the market more than it should, and that makes it less efficient." Also: "Closing line value is something that bettors feel they need to attain but it's not so much gospel as it is a guidepost"; "CLV is a comfort, not a crutch". Read: FULL. Opinion. US. — [Unabated, Getting precise about closing line value](https://unabated.com/post/getting-precise-about-closing-line-value)
- CORRECTED (source location only). Old: the phrases "limits are too low for the sharpest of the sharp", "the more esoteric the prop, the more likely its CLV is meaningless" and "truth serum" were attributed to the article above. New: they are in the transcript of Unabated's video (speaker not named in the text): "When it's reliable, CLV is a truth serum for most bettors."; "The biggest culprit is prop markets. No book is truly sharp when it comes to props. There's too much surface area for sharp books to defend and the limits are too low for the sharpest of the sharp to make props a significant part action. Books do tend to move their lines on prop action, but it's more to protect their liability rather than booking to sharp action. So, the more esoteric the prop, the more likely its CLV is meaningless. Here's a good rule of thumb. If you can't find your market on a sharp book like Pinnacle or Circa, then it's probably not a market where CLV matters." Read: FULL. Opinion. US. — [Unabated video, You're using closing line value wrong](https://unabated.com/content/videos/you-re-using-closing-line-value-wrong)
- NEW, same transcript: "getting limited on props is very easy to do if you show any resemblance of being sharp. So, if just action moves props and sharp action is restricted, the movement you see could be misleading."; sides and totals in the "English Premier League in Europe" pass the test; "even more important than gaining positive CLV is knowing why the line moved". Opinion. US. — [Unabated video](https://unabated.com/content/videos/you-re-using-closing-line-value-wrong)

**Alternate lines, over and under timing, origination**
- The alt-lines calculator prices spreads and totals from historical distributions for listed leagues only; it does not cover props. For props, alternate lines are priced by the simulator from one projected distribution. Read: FULL. Vendor description. US. — [Unabated, alt lines calculator](https://unabated.com/tools/calculators/alt-lines-calculator); [props simulator](https://unabated.com/post/learn-about-the-props-simulator)
- NEW. Rufus Peabody's NFL process: project team plays, split run and pass by expected game state from the spread, give each player his share ("what percentage of the pie he's had"), adjust for participation (snap and route percentages), then "a lot of simulation for distributions". "It's unlikely we've found that the market is wildly off just by using back-of-the-envelope math." Timing: "bet Overs early and Unders late. Once the lines are released, sharp action and arbitrage players scoop up the Overs." Read: FULL. Opinion. US. — [Unabated, Pie for dinner: Rufus Peabody's NFL player prop process](https://unabated.com/post/pie-for-dinner-rufus-peabodys-nfl-player-prop-process)

**Limits, account cover, same-game parlays**
- NEW. "Don't solely bet props ... Books will grow tired of someone who only bets props."; "sportsbooks will still limit you if they think you have an edge and you're only looking to pick off their weak prop lines". Opinion. US. — [Unabated, NFL player props article](https://unabated.com/post/the-biggest-mistake-youre-making-when-betting-nfl-player-props)
- NEW. Sharp "tells": betting early, a skew to unders and underdogs, betting to win round numbers, straight bets only, and closing line value ("Nothing is a stronger indicator of threat for operators than a player who gets consistent CLV"). Read: FULL. Opinion. US. — [Unabated, Eliminate these five sharp betting tells](https://unabated.com/post/eliminate-these-five-sharp-betting-tells-from-your-game)
- NEW. "SGPs create a ton of surface area for operators to defend. They are hard to price properly, have a high hold ... SGPs can be beatable but most bettors lack the skills to do so."; "Prop limits are relatively low". Read: FULL. Opinion. US. — [Unabated, Knowing the limits of same game parlays](https://unabated.com/post/knowing-the-limits-of-same-game-parlays)
- Football: Unabated's only football piece read says a team corner total "is usually correlated with the game's total and a team's expected shots". Nothing on shots, fouls or tackles props. Read: FULL. — [Unabated, How to bet soccer](https://unabated.com/post/how-to-bet-soccer-a-beginners-guide-to-world-cup)

### Inferences
- My inference: the method's 40% market weight is two to four times the 10% to 20% Unabated recommends, but the two are not directly comparable. Unabated blends projected means and its market input is a multi-book consensus backed out of two-way lines. The method blends probabilities and its market input is a single price with an assumed margin.
- My inference: the earlier note's conclusion that a 13% to 21% raw model edge is "far stricter than any published practice" needs qualifying. Unabated's own example treats 25% as a plausible firing threshold for a raw prop edge and a 21.8% edge after a 20% market blend. US prop professionals appear to work with large nominal model edges and then distrust their size. The difference from the method is that they apply one threshold to one number, and they are betting two-way lines where the under is available.
- My inference: mean versus median matters less for the method than for US props, because the method prices a probability directly from a count distribution rather than comparing a mean with a line. The "too many overs" warning still applies to any step that compares a per-game average with a line.
- My inference: the "bet overs early, unders late" pattern cannot be used in an over-only market, but its cause can. If arbitrage players and sharp money take the good overs soon after release, an over still standing at a long price close to kick-off is more likely to be a lineup or rules problem than value. That supports the method's "suspect" rule for a best price 10% or more above the second-best.
- My inference: both Unabated and the Oct 2026 retention study (section 1) say closing prices in low-limit markets are weak evidence. The method's stop and scale rules rest on closing line value measured from soft-book prop prices, so they inherit this weakness (see also section 7).

### Gaps
- Original publication dates of the Unabated articles are not shown.
- Not read: the "Interception" book review and its two excerpt pieces, the NFL props primer, "To find edge, question certainty", "Who sets the sports betting line", and "Beyond CLV".
- Nothing from Unabated on one-sided (over-only) markets or on football player props.
- betstamp.com (Circles Off) returned HTTP 403 with a "Vercel Security Checkpoint" page, so nothing was read there.

## 4. Establish The Run: shared prop suppliers and how prop value is found

### Takeaway
Establish The Run could not be read: the site returned a bot check to both curl and the headless browser, so every ETR claim in the earlier notes remains unverified. One related claim was confirmed from a different named professional: Jack Andrews states that Pinnacle outsources its prop lines to a supplier.

### Cited Findings
- FAILED. The page returned HTTP 403 with a Cloudflare "Just a moment..." challenge to curl, and "Performing security verification" in the headless browser. No attempt was made to get round it. — [ETR, Understanding the current ecosystem of NFL player props](https://establishtherun.com/understanding-the-current-ecosystem-of-nfl-player-props/)
- UNVERIFIED (all from the earlier notes, read there as snippets only): that the top-down method "isn't really possible with props"; that finding several books at the same number and betting the one that differs is a popular approach; that many books take prop lines from the same supplier ("many prominent offshores also use an identical tool"); that a book with higher prop limits reaches efficient prices sooner; that props are re-posted after news only once market-making books have found a price. — [ETR, same page](https://establishtherun.com/understanding-the-current-ecosystem-of-nfl-player-props/)
- Partial support from another source for the shared-supplier point. Andrews: "Pinnacle doesn't even make their own prop lines. They outsource to Swish Analytics." Opinion. US. — [Unabated, NFL player props article](https://unabated.com/post/the-biggest-mistake-youre-making-when-betting-nfl-player-props)
- Partial support for the consensus-outlier point. Unabated: market-based projections "are most likely to identify value against numbers that are outliers to the market"; Andrews: "Just shopping odds alone can give you a huge edge." Opinion. US. — [Unabated, market-based prop projections](https://unabated.com/post/introducing-market-based-prop-projections); [Unabated, NFL player props article](https://unabated.com/post/the-biggest-mistake-youre-making-when-betting-nfl-player-props)

### Inferences
- My inference: the shared-supplier concern in the earlier notes (several UK books agreeing may be one opinion counted several times) is supported in principle by the Andrews quote, but only for US props and only for Pinnacle. No source read names the supplier behind any UK bookmaker's football player props.

### Gaps
- All ETR content, including the figure quoted in the earlier notes about same-game-parlay legs, is unverified because of the bot check.
- Which UK bookmakers share a football prop supplier is not established by any source read here.

## 5. The Odds API and UK Odds API: bookmakers, football prop markets, UK coverage of Bet365, Sky Bet and Paddy Power, update frequency, history, prices and terms

### Takeaway
The Odds API cannot supply UK football player props: by its own documentation football player props come from US bookmakers only, and Bet365 is not in its UK list at all. UK Odds API claims exactly what the method needs (Bet365, Sky Bet and Paddy Power; player shots, shots on target, fouls and tackles; history) at £149 a month, but these are the vendor's own untested claims and no terms of use were found.

### Cited Findings

**The Odds API (the-odds-api.com), from its own pages, all read in full**
- CONFIRMED: "Coverage of player props is mainly limited to US sports and US bookmakers at this time." NEW: "Soccer player props are available for EPL, French Ligue 1, German Bundesliga, Italian Serie A, Spanish La Liga, and MLS. Coverage is currently limited to US bookmakers." — [The Odds API, betting markets](https://the-odds-api.com/sports-odds-data/betting-markets.html)
- NEW. Football player market keys: player_goal_scorer_anytime, player_first_goal_scorer, player_last_goal_scorer, player_assists, player_shots, player_shots_on_target (the last three as over/under with alternate versions), player_to_receive_card, player_to_receive_red_card. There are no fouls or tackles markets. Other football markets: alternate_totals_corners, alternate_spreads_corners, alternate_team_totals_corners, corners_1x2, alternate_totals_cards, alternate_spreads_cards, btts, correct_score, double_chance, halftime_fulltime, to_qualify. These "additional" markets are fetched one event at a time. — [The Odds API, betting markets](https://the-odds-api.com/sports-odds-data/betting-markets.html)
- NEW. UK region bookmakers (21): 888sport, Betano (UK), Betfair Exchange, Betfair Sportsbook, Betfred (UK), Bet Victor, Betway, BoyleSports, Casumo, Coral, Grosvenor, Ladbrokes, LeoVegas, LiveScore Bet, Matchbook, Paddy Power, Sky Bet, Smarkets, Unibet, Virgin Bet, William Hill. Bet365 is not in the UK region; the only bet365 entry is "bet365_au" in the Australian region. Pinnacle is in the EU region. — [The Odds API, bookmakers](https://the-odds-api.com/sports-odds-data/bookmaker-apis.html)
- NEW. Update intervals: featured markets 60 seconds before the match and 40 seconds in play; additional markets (player props, alternates, periods) 60 seconds and 60 seconds; outrights 5 minutes and 60 seconds; betting exchanges 20 seconds and 10 seconds. The interval shortens from six hours before the start. — [The Odds API, update intervals](https://the-odds-api.com/sports-odds-data/update-intervals.html)
- NEW. Historical data: featured markets from 6 June 2020 (10-minute snapshots, 5-minute from September 2022); additional markets including player props from 3 May 2023 at 5-minute intervals. "Historical odds data is only available on paid usage plans". Cost is 10 credits per region per market. — [The Odds API, historical odds](https://the-odds-api.com/historical-odds-data/)
- CONFIRMED. Prices per month in US dollars: free (500 credits), $30 (20,000), $59 (100,000), $119 (5 million), $249 (15 million). A live request costs markets x regions. — [The Odds API, home and pricing](https://the-odds-api.com/)
- NEW. Terms: "Do not resell, repackage, or redistribute our data as a standalone data product"; "errors or additional delays may be present"; "It is your responsibility to independently verify the accuracy of the data with the respective wagering operator before acting on it." Payments are non-refundable. — [The Odds API, terms](https://the-odds-api.com/terms-and-conditions.html)

**UK Odds API (ukoddsapi.com), from its own pages, all read in full. Everything here is a vendor claim and none of it was tested.**
- Prices: Starter £79 a month (10 UK bookmakers, core markets only, 1,000 requests an hour); Pro £149 a month with a 7-day trial (34 UK bookmakers, core and advanced markets "such as corners, cards, team props, player props, specials", 5,000 requests an hour, historical odds, price boosts, bet builders); Business £359 a month (20,000 requests an hour, arbitrage API). Football only, with a "7-day fixture window". — [UK Odds API, home and pricing](https://ukoddsapi.com/)
- Bookmakers (34: 31 bookmakers and 3 exchanges), with the vendor's codes: Bet365 UO004, Paddy Power UO019, Sky Bet UO022, William Hill UO028, Ladbrokes UO017, Coral UO016, Betfred UO007, BetVictor UO011, Betano UO030, Parimatch UO032, talkSPORT BET UO033, IvyBet UO034, Betway UO012, Unibet UO026, 32Red UO031, LiveScore Bet UO029, Virgin Bet UO027, 888sport UO002, BoyleSports UO013, 10Bet UO001, AK Bets UO003, BetAhoy UO005, BetGoodwin UO008, BetMGM UO009, BetTom UO010, BresBet UO014, Casumo UO015, PricedUp UO020, QuinnBet UO021, Sporting Index UO023, Star Sports UO025; exchanges Betfair UO006, Matchbook UO018, Spreadex UO024. — [UK Odds API, bookmaker coverage](https://ukoddsapi.com/bookmaker-coverage)
- Markets: 100 in total (29 core, 71 on the full package). Player markets (10, full package only): Goalkeeper Saves, Player Assists, Player Fouls, Player Fouls Won, Player Headed Shots On Target, Player Passes, Player Shots, Player Shots On Target, Player Shots On Target Outside Box, Player Tackles. Cards (10, full package): First Player Booking, First Team Booking, Most Cards, Sending Off In Match, To Be Sent Off, To Be Shown A Card, Total Away Team Cards, Total Cards, Total Cards 3-Way, Total Home Team Cards. Corners (8, core): Corner Handicap, First Corner, Most Corners, Total Away Corners, Total Corners, Total Corners 1st Half, Total Corners 3-Way, Total Home Corners. Shots (6, full package): Match Shots On Target, Match Total Shots, Total Away and Home Shots, Total Away and Home Shots On Target. Scorer: 12 markets. — [UK Odds API, market coverage](https://ukoddsapi.com/market-coverage)
- Per-bookmaker coverage is not guaranteed: "Availability follows the bookmakers. If they offer it, we return it." "Full odds count as two requests." "Player props odds are included on the Pro plan." — [UK Odds API, player props](https://ukoddsapi.com/player-props-api)
- Bet365: "Bet365 does not publish a public odds API of its own. UK Odds API gives you Bet365's pre-match football odds through one standard REST API"; "Pre-match REST data, refreshed on a schedule, not a scrape of the live site"; "Pro plans with the full odds package extend coverage to player markets such as goalscorer and cards odds". The Bet365 page names goalscorer and cards; it does not name shots, fouls or tackles. — [UK Odds API, Bet365 page](https://ukoddsapi.com/bet365-api)
- Sky Bet and Paddy Power: both pages say the bookmaker has no public developer API and that UK Odds API delivers its pre-match football odds; neither page lists which player markets are returned for that bookmaker. — [UK Odds API, Sky Bet page](https://ukoddsapi.com/sky-bet-api); [UK Odds API, Paddy Power page](https://ukoddsapi.com/paddy-power-api)
- Update frequency (pre-match only; "not a live trading feed"): under 2 hours to kick-off "Odds refresh roughly every minute"; 2 to 12 hours out "every 3 to 5 minutes"; 12 to 72 hours out "every 10 to 15 minutes, then hourly further out". — [UK Odds API, latency page](https://ukoddsapi.com/odds-api-latency-comparison)
- Historical data: endpoints for capture times, a snapshot at a given time, and a price timeline per selection and bookmaker; "Use package=full on snapshots when you need player market depth"; "Pro and Business (History feature). Starter keys receive 403 plan_restricted." The page does not say how far back the history goes. — [UK Odds API, historical odds](https://ukoddsapi.com/historical-odds-api)
- Bet builders: the product returns bookmakers' ready-made multi-leg offers and their prices, not a price for a builder the user composes. — [UK Odds API, bet builders](https://ukoddsapi.com/bet-builders-api)

### Inferences
- My inference: The Odds API is of no use for the method's player props (no UK book prices them there, and Bet365 UK is absent). It could still supply Pinnacle and exchange prices for corners and cards, but the earlier notes say StatsHub already carries those.
- My inference: UK Odds API is the only source found that claims Bet365, Sky Bet and Paddy Power player shots, fouls and tackles with history. If true, its snapshot history at one-minute refresh in the last two hours would give the closing prices that the method's notes say StatsHub's stored prices cannot. The 7-day trial is the cheap way to test three things: whether Bet365 player shots and fouls are actually returned, how old the prices are, and how far back history goes.
- My inference: the vendor says the bookmakers have no public API and does not say how it obtains their prices or under what permission. That is a continuity risk (the feed could stop without notice) and the pages read contain no accuracy guarantee.

### Gaps
- No terms of use, licence or acceptable-use page was found on ukoddsapi.com. Its API documentation is on other hosts (docs.ukoddsapi.com, api.ukoddsapi.com) that are not on the allowed list.
- Depth of UK Odds API history, and which player markets it returns for each of Bet365, Sky Bet and Paddy Power, are not stated.
- No independent review of UK Odds API's accuracy was read.

## 6. Smart Betting Club: value betting at UK soft bookmakers, bet builders and props, verified prop services

### Takeaway
Smart Betting Club's public pages confirm that it has independently reviewed a specialist football props service (21.1% return from 1,257 bets across player cards, shots on target, saves and fouls, June 2026) and several soft-bookmaker value tools, but the service's name, its method and all review detail are behind the members' log-in. Nothing public from SBC covers bet builders.

### Cited Findings
- NEW. SBC Magazine 164 (post dated 1 June 2026) contains "A detailed look at a specialist football props service that has delivered a 21.1% ROI from 1,257 bets. Covering player cards, shots on target, goalkeeper saves, fouls and other player performance markets, this is a growing area of betting where sharp analysis can still uncover significant value." The service is not named in the public post. Read: FULL (public post); the review itself is members only. Source states (an independent reviewer's summary; ROI means profit divided by total staked). — [SBC, Bet Hero review and Issue 164 contents](https://smartbettingclub.com/blog/bet-hero-review-is-this-the-best-value-betting-software-available-today/)
- NEW. SBC Magazine 167 (2 Sep 2026) notes that the Bookie Bashing toolset includes "Shots on Target and Bookings opportunities" among its trackers. Read: FULL (public post). — [SBC, Issue 167](https://smartbettingclub.com/blog/football-betting-service-with-a-10-65-roi-sbc-167/)
- NEW. A cards-related verified service: SBC 163 (1 May 2026) reviews a service run by a former referee, "Focused on Over/Under goals, BTTS, correct score and cards markets ... niche and lower profile markets where bookmakers are vulnerable"; "Over more than 1800 bets, this tipster has delivered a 13.03% ROI"; "66% of bets available at Pinnacle and no issues getting bets down". A later SBC post (15 Sep 2026) names former Danish referee Benjamin Leander with the same 1,800 bets and 13.03% figure and says he looks for value in "Danish Cup matches, youth football, lower divisions, international competitions, cards markets and unusual motivational situations". Read: FULL (public posts). — [SBC, Issue 163](https://smartbettingclub.com/blog/ex-referee-betting-service-review-13-roi-edge-in-sbc-magazine-163/); [SBC, Benjamin Leander podcast](https://smartbettingclub.com/blog/benjamin-leander-from-elite-referee-to-profitable-football-bettor/)
- NEW. Soft-bookmaker value tools reviewed by SBC (headline figures only; method detail is members only): Bet Hero, "proprietary fair odds modelling ... goes far beyond simple Pinnacle comparisons", 16,488 bets, profitable "in every month we tracked" (June 2026); an odds-drop tool "combining Pinnacle price moves with a built in EV Scanner using Betfair data", "6.89% ROI from 5,391 bets" (1 Apr 2026); Pinnacle Odds Dropper, a "345,000 logged bets dataset" (29 Aug 2025). — [SBC, Bet Hero review](https://smartbettingclub.com/blog/bet-hero-review-is-this-the-best-value-betting-software-available-today/); [SBC, odds dropping software](https://smartbettingclub.com/blog/best-odds-dropping-software-6-89-roi-from-5391-bets-reviewed/); [SBC, Pinnacle Odds Dropper review](https://smartbettingclub.com/blog/pinnacle-odds-dropper-review/)
- NEW. A model-led service that depends on soft books: Footy Star (mainly "both teams will NOT score") has "446.42 points profit at an ROI of 11.42% from 3,909 bets" since 2022, with results "recorded using the advised prices available with bookmakers such as Paddy Power, Betfair Sportsbook, William Hill, BetVictor and Unibet"; "having access to a good selection of soft bookmaker accounts, and particularly Paddy Power and Betfair Sportsbook, can make a significant difference". Read: FULL (public page, modified Sep 2026). — [SBC, Footy Star Premium](https://smartbettingclub.com/footy-star-premium/)
- NEW. SBC's general position: soft bookmakers' "odds and concessions are often very generous and instead of operating in a 'sharp' fashion by frequently changing their odds, they restrict or ban customers who demonstrate any kind of skill"; "By betting in the right way and 'going under the radar', you can make some serious profits before being shut down." On an in-play service: "Moneylines, handicaps, goalscorers, cards and corners are all staples of what Monetos do and as an additional benefit, these bets are welcomed by bookmakers as they are typically reserved for use by losing punters!" Read: FULL (page modified 9 Nov 2026). Opinion. — [SBC, Beating soft bookmakers](https://smartbettingclub.com/beating-soft-bookmakers/)
- NEW. Multiples as cover: SBC's Sharp Betting material lists "Multiples Edge – how combination betting helps you profit quietly under the bookmaker's radar" (31 Oct 2025, with "David's Daily" at "2,624 bets, 12.54% ROI in under a year") and "How multiples (accas, Yankees, Lucky 15s) act as camouflage for sharp bettors" (11 Nov 2025; "over £200,000 in profit from soft bookmakers alone"). Read: FULL (public posts; these are show notes). Opinion / self-reported. — [SBC, Sharp Betting review](https://smartbettingclub.com/blog/sharp-betting-reviewed-small-stakes-sharp-profits-inside-sbc-187/); [SBC, David Hipkin podcast](https://smartbettingclub.com/blog/how-to-bet-like-a-sharp-david-hipkin-on-200k-profits-multiples-and-beating-bookmaker-limits/)
- FAILED (log-in wall, not bypassed): the pages for "Goalscorer Edge" and "Value Bet Factory" show only a members' log-in. — [SBC, Goalscorer Edge](https://smartbettingclub.com/goalscorer-edge/); [SBC, Value Bet Factory](https://smartbettingclub.com/value-bet-factory/)

### Inferences
- My inference: the props service is the first evidence in these notes that football player-stat props (cards, shots on target, fouls) have produced a record that an independent UK reviewer was willing to publish. It is not proof of a repeatable edge: SBC chooses which services to review, the sample is 1,257 bets, and the prices, average odds, bookmakers and method are not public.
- My computation: if the 1,257 bets averaged odds of 2.0 the standard error of yield would be about 2.8 points, and at odds of 3.0 about 4.0 points, so a 21.1% return is five or more standard errors above zero on either assumption. Chance alone is an unlikely explanation; selection of a successful service for review is the more relevant caveat.
- My inference: sources disagree on whether prop and cards bets protect an account. SBC says such bets are "welcomed by bookmakers"; Pinnacle's Petty says bookmakers are "often limiting accounts that have shown they can find value in Player Props markets"; Andrews says getting limited on props "is very easy". The views can be reconciled if the bet type gives cover only until the account shows a pattern of beating the price.

### Gaps
- The name, method, average odds, bookmakers used and closing-price record of the 21.1% props service are in SBC Magazine 164, which needs membership.
- No public SBC article on bet builder value was found in its sitemap of about 1,950 pages.
- SBC podcast pages already covered in `pro_video_transcripts.md` and `verification_bookmakers.md` (for example the Jeyaratnam episode and the restrictions data) were not re-read.

## 7. Arithmetic check: model edge the method's rules require, and the staking-variance figures

### Takeaway
The earlier notes' arithmetic is confirmed: with 40% market weight and a 7% assumed margin, the raw model edge needed is 13.0%, 18.0% and 21.3% for thresholds of 5%, 8% and 10% when the best price equals the second-best, at every price from 1.3 to 4.0, and a market-only pick can never qualify. The variance figures are also confirmed to within rounding, and at true edges of 2% or 3% a year of 780 bets leaves a 19% to 35% chance of a loss.

### Cited Findings
- The rules checked, quoted from the method: "market p = (1 / second-best fresh rule-matched price) x (1 - assumed margin) ... assume 7% margin"; "Final p = 0.4 x market + 0.6 x my model (v3 ...; v2 was 0.6 market / 0.4 model, and neither weighting has been tested yet)"; "min_odds = (1 + edge)/p; edge 5% two-way, 8-10% one-sided or odds > 3.0"; "a best price >= 10% above the second-best fresh price = rules, lineup or stale price until proven otherwise"; for multiple legs, "Keep a leg only if EV >= 3% ... and my model p and the market-anchored p agree within 5 points"; "CLV = price taken x closing market p - 1"; "Stop at 150 bets with mean CLV <= 0"; "Profit alone proves nothing under ~1,000-2,500 bets at 3-5% edges". — local skill file `statshub-value-finder/SKILL.md` (read 8 Dec 2026; no URL)
- The claims checked, from `professional_methods.md` lines 37 and 215: raw model edge needed 13%, 18% and 21% when best equals second-best, and 10%, 15% and 18% when best is 5% above; a market-only pick "would need a best price 13-18% above second-best"; at odds 2.0 and 780 bets the standard error of yield is 3.6 points, with about an 8% chance of a losing year at a true 5% edge and about 20% at 3%; at odds 3.0, 16% and 28%; bets needed for a two-standard-error result on a 5% edge about 800 at odds 1.5, 1,600 at 2.0 and 3,200 at 3.0. — local notes file (no URL)
- Published cross-check for the variance formula: Buchdahl gives a standard deviation of yield of 3.16% and "about 6%" chance of loss for 1,000 bets at odds 2 and 5% expected value; the code below reproduces 3.16% and 5.7%. — [Pinnacle Betting Resources, To bet high volume or high value](https://www.pinnacle.com/betting-resources/en/educational/to-bet-high-volume-or-high-value-that-is-the-question/ueh2jtz9rg3cf84e)

### Inferences

Everything in this subsection is my computation or my inference.

#### Formula
With market weight w, assumed margin m, threshold t, best price B and second-best price S:

- market p = (1 - m) / S
- the pick qualifies when (w x market p + (1 - w) x model p) x B - 1 >= t
- so the raw model edge on the best price must be at least ((1 + t) - w x (1 - m) x B / S) / (1 - w) - 1

The price level cancels out. Only the ratio B / S matters.

#### Verdicts
- CONFIRMED: 13.0%, 18.0% and 21.3% when best equals second-best, identical at every price from 1.3 to 4.0 (table A).
- CONFIRMED: 9.9%, 14.9% and 18.2% when best is 5% above second-best (the note rounded to 10%, 15%, 18%). At 3% above: 11.1%, 16.1%, 19.5%. At 6% above: 9.3%, 14.3%, 17.6% (table A2).
- CONFIRMED: a market-only pick needs the best price 12.9%, 16.1% or 18.3% above the second-best for thresholds of 5%, 8% and 10% (table A3). All three are above the 10% gap that the method treats as suspect, so no pick can come from the market side alone.
- CONFIRMED: standard error of yield 3.58 points at odds 2.0 over 780 bets; chance of a losing year 8.1% at a 5% edge and 20.1% at 3% (normal approximation; the exact binomial figures are 7.6% and 19.1%). At odds 3.0: 16.5% and 27.8% (exact 15.5% and 26.6%) (table D).
- CONFIRMED to within rounding: bets needed for a two-standard-error result on a 5% edge are 756 at odds 1.5, 1,596 at 2.0 and 3,276 at 3.0 (the note's 800, 1,600 and 3,200 used a standard deviation of sqrt(odds - 1) and ignored the edge) (table E).
- CORRECTED (the method's own statement): "Profit alone proves nothing under ~1,000-2,500 bets at 3-5% edges" holds for a 5% edge at odds 1.5 to 2.5. At a 3% edge the numbers are 2,152 bets at odds 1.5, 4,440 at 2.0 and 9,018 at 3.0.

#### New results
- In probability terms the requirement is steepest at short prices. With best equal to second-best and a 5% threshold, the model must say 86.9% where the market-anchored figure is 71.5% (price 1.3, a gap of 15.4 points), 56.5% against 46.5% at 2.0 (10.0 points), and 28.3% against 23.2% at 4.0 (5.0 points). At price 1.3 and a 10% threshold the model must say 93.3% (table A).
- Alternative settings (table B, best equal to second-best). Raw model edge needed:
  - market weight 0 (model only): equal to the threshold, 2%, 3% or 5%.
  - market weight 0.2, margin 7%: 4.2%, 5.5%, 8.0% for thresholds 2%, 3%, 5%.
  - market weight 0.4, margin 7% (current weights): 8.0%, 9.7%, 13.0%.
  - market weight 0.4, margin 4%: 6.0%, 7.7%, 11.0%.
  - market weight 0.6, margin 7% (the earlier v2 weights): 15.5%, 18.0%, 23.0%.
  - Each point of assumed margin adds w / (1 - w) points to the required model edge: 0.25 at weight 0.2, 0.67 at 0.4, 1.5 at 0.6. Each 1% the best price sits above the second-best removes about the same amount multiplied by (1 - m).
- Multiple legs (table C). The two leg rules pull against each other. With the model at the full 5 points above the market-anchored probability, a leg in the method's stated range of 1.15 to 1.70 still needs the best price to be 5.0% to 6.8% above the second-best to reach 3% expected value. With the model equal to the market it needs 10.8%, which the suspect rule excludes. So a leg can only pass when the best price is roughly 5% to 10% above the second-best and the model also sits above the market. The two rules become compatible at equal prices only from a price of about 3.34.
- Closing line value under the method's definition. CLV = price taken x 0.93 / closing second-best price - 1. If nothing moves, a bet taken at the second-best price shows -7.0%, a bet taken 3% above it shows -4.2%, and 6% above shows -1.4%. Mean CLV above zero therefore needs the closing second-best price to be more than 7% shorter than the price taken. Every pick that qualified through model disagreement starts below zero on this measure and passes the "stop at 150 bets with mean CLV <= 0" rule only if the market moves towards the model by several percent on average.
- Staking variance at lower true edges, 780 bets a year (table D): at a 2% edge the chance of a losing year is 21% at odds 1.5, 29% at 2.0 and 35% at 3.0; at a 3% edge 11%, 20% and 28%. Bets for a two-standard-error result (table E): at 2%, 4,896 at odds 1.5, 9,996 at 2.0 and 20,196 at 3.0 (6, 13 and 26 years at 15 bets a week); at 3%, 2,152, 4,440 and 9,018 (2.8, 5.7 and 11.6 years).
- Flat haircut against a margin that grows with the price (table G, an illustration that borrows Buchdahl's 1X2 rule for a two-outcome market with an assumed 7.5% overround): the equivalent haircut would be 4.9% at a price of 1.3, 7.5% at 2.0, 11.3% at 3.0 and 15.1% at 4.0, against the method's flat 7%. If prop margins behave this way, the flat rule understates fair probability on short overs and overstates it on long ones.

#### Reading across to the practitioner evidence
- The required raw model edge (13% to 21%) is far above Buchdahl's 2% threshold against a sharp price, but it is in the same range as the raw prop edges Unabated uses in its example (25% before blending, 21.8% after). The practical difference is that the method then adds a second gate (the edge must survive three shrinkage settings) and has no under side to bet.
- Lowering the market weight changes the requirement more than lowering the margin or the threshold. Moving from 0.4 to 0.2 market weight (the top of Unabated's suggested range) cuts the requirement at a 5% threshold from 13.0% to 8.0%; cutting the assumed margin from 7% to 4% at the current weight cuts it to 11.0%.

#### Code
Run with `python3 -I arith_check.py` (standard library only).

```python
"""Arithmetic check of the value-finder rules. Standard library only."""
import math
import random
from statistics import NormalDist

N = NormalDist()


def model_p_needed(best, second, w_mkt, margin, thr):
    """Model probability needed so that blended edge on the best price = thr."""
    p_mkt = (1 - margin) / second
    return ((1 + thr) / best - w_mkt * p_mkt) / (1 - w_mkt), p_mkt


def model_edge_needed(ratio, w_mkt, margin, thr):
    """Closed form; ratio = best / second-best. Price level cancels out."""
    return ((1 + thr) - w_mkt * (1 - margin) * ratio) / (1 - w_mkt) - 1


print("A. Current rules (w_mkt 0.4, margin 7%): raw model edge needed on the best price")
print("   second  gap  best   thr  mkt_p  model_p  model_edge  model-mkt(pts)")
for second in (1.3, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0):
    for gap in (0.0, 0.03, 0.06):
        best = second * (1 + gap)
        for thr in (0.05, 0.08, 0.10):
            pm, pk = model_p_needed(best, second, 0.4, 0.07, thr)
            print(f"   {second:5.2f} {gap:4.0%} {best:5.3f} {thr:4.0%} {pk:6.3f} {pm:7.3f}"
                  f" {pm * best - 1:9.1%} {100 * (pm - pk):10.1f}")

print("\nA2. Same thing, closed form (does not depend on the price)")
print("   gap   thr5%  thr8%  thr10%")
for gap in (0.0, 0.03, 0.05, 0.06, 0.10):
    print(f"   {gap:4.0%} " + " ".join(
        f"{model_edge_needed(1 + gap, 0.4, 0.07, t):6.1%}" for t in (0.05, 0.08, 0.10)))

print("\nA3. Market-only pick: best/second-best gap needed = (1+thr)/(1-margin) - 1")
for m in (0.04, 0.07, 0.10):
    print(f"   margin {m:3.0%}: " + ", ".join(
        f"thr {t:3.0%} -> gap {(1 + t) / (1 - m) - 1:5.1%}" for t in (0.02, 0.03, 0.05, 0.08, 0.10)))

print("\nB. Alternative settings: raw model edge needed (rows: market weight, margin; cols: threshold)")
for gap in (0.0, 0.03, 0.06):
    print(f"   best price {gap:.0%} above second-best")
    print("   w_mkt margin   thr2%   thr3%   thr5%")
    for w in (0.0, 0.2, 0.4, 0.6):
        for m in (0.04, 0.07, 0.10):
            print(f"   {w:5.1f} {m:6.0%} " + " ".join(
                f"{model_edge_needed(1 + gap, w, m, t):7.1%}" for t in (0.02, 0.03, 0.05)))

print("\nC. Multiple legs (EV >= 3% on blended p AND model within 5 points of market p), w 0.4, margin 7%")
print("   second  min gap best/second needed when model sits the full 5 points above market")
for second in (1.15, 1.25, 1.40, 1.55, 1.70, 2.00, 3.00, 3.34):
    pk = 0.93 / second
    final = 0.4 * pk + 0.6 * min(pk + 0.05, 1.0)
    print(f"   {second:5.2f}   {1.03 / final / second - 1:6.1%}")


def sd_bet(odds, ev):
    p = (1 + ev) / odds
    return odds * math.sqrt(p * (1 - p))


def p_loss_exact(odds, ev, n):
    """Exact binomial P(profit < 0) at flat 1-unit stakes."""
    p = (1 + ev) / odds
    k_max = math.ceil(n / odds) - 1  # largest win count with k*odds < n
    logq, logp = math.log(1 - p), math.log(p)
    return sum(math.exp(math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
                        + k * logp + (n - k) * logq) for k in range(0, k_max + 1))


def p_loss_sim(odds, ev, n, runs=20000, seed=1):
    rng = random.Random(seed)
    p = (1 + ev) / odds
    losses = 0
    for _ in range(runs):
        wins = sum(1 for _ in range(n) if rng.random() < p)
        losses += wins * odds < n
    return losses / runs


print("\nD. Flat stakes, 780 bets (15 a week x 52): chance of a losing year")
print("   odds  edge  sd/bet  SE_yield  P(loss) normal  exact  simulated")
for odds in (1.5, 2.0, 3.0):
    for ev in (0.02, 0.03, 0.05):
        sd = sd_bet(odds, ev)
        se = sd / math.sqrt(780)
        print(f"   {odds:4.1f} {ev:5.0%} {sd:6.3f} {se:8.2%} {N.cdf(-ev / se):10.1%}"
              f" {p_loss_exact(odds, ev, 780):9.1%} {p_loss_sim(odds, ev, 780):8.1%}")

print("\nE. Bets needed for yield to be 2 standard errors above zero: n = (2 x sd / edge)^2")
print("   odds   edge2%   edge3%   edge5%   (weeks at 15 bets a week in brackets)")
for odds in (1.5, 2.0, 3.0):
    cells = []
    for ev in (0.02, 0.03, 0.05):
        n = (2 * sd_bet(odds, ev) / ev) ** 2
        cells.append(f"{n:7,.0f} ({n / 15:4.0f})")
    print(f"   {odds:4.1f} " + " ".join(cells))

print("\nF. Cross-check against Buchdahl's published example (1,000 bets, odds 2, EV 5%)")
se = sd_bet(2.0, 0.05) / math.sqrt(1000)
print(f"   SE of yield {se:.2%}, z {0.05 / se:.2f}, P(loss) {N.cdf(-0.05 / se):.1%}")

print("\nG. Illustration: flat 7% haircut vs Buchdahl's margin-proportional-to-odds rule")
print("   fair = n*O/(n - M*O) with n = 2 outcomes and overround M = 1/0.93 - 1 (7.5%), an assumed figure")
print("   price  flat fair  flat factor  prop-to-odds fair  equivalent factor")
M = 1 / 0.93 - 1
for o in (1.3, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0):
    fair = 2 * o / (2 - M * o)
    print(f"   {o:4.1f} {o / 0.93:9.3f} {0.93:11.3f} {fair:16.3f} {o / fair:16.3f}")
```

#### Output
```text
A. Current rules (w_mkt 0.4, margin 7%): raw model edge needed on the best price
   second  gap  best   thr  mkt_p  model_p  model_edge  model-mkt(pts)
    1.30   0% 1.300   5%  0.715   0.869     13.0%       15.4
    1.30   0% 1.300   8%  0.715   0.908     18.0%       19.2
    1.30   0% 1.300  10%  0.715   0.933     21.3%       21.8
    1.30   3% 1.339   5%  0.715   0.830     11.1%       11.5
    1.30   3% 1.339   8%  0.715   0.867     16.1%       15.2
    1.30   3% 1.339  10%  0.715   0.892     19.5%       17.7
    1.30   6% 1.378   5%  0.715   0.793      9.3%        7.8
    1.30   6% 1.378   8%  0.715   0.829     14.3%       11.4
    1.30   6% 1.378  10%  0.715   0.854     17.6%       13.8
    1.50   0% 1.500   5%  0.620   0.753     13.0%       13.3
    1.50   0% 1.500   8%  0.620   0.787     18.0%       16.7
    1.50   0% 1.500  10%  0.620   0.809     21.3%       18.9
    1.50   3% 1.545   5%  0.620   0.719     11.1%        9.9
    1.50   3% 1.545   8%  0.620   0.752     16.1%       13.2
    1.50   3% 1.545  10%  0.620   0.773     19.5%       15.3
    1.50   6% 1.590   5%  0.620   0.687      9.3%        6.7
    1.50   6% 1.590   8%  0.620   0.719     14.3%        9.9
    1.50   6% 1.590  10%  0.620   0.740     17.6%       12.0
    2.00   0% 2.000   5%  0.465   0.565     13.0%       10.0
    2.00   0% 2.000   8%  0.465   0.590     18.0%       12.5
    2.00   0% 2.000  10%  0.465   0.607     21.3%       14.2
    2.00   3% 2.060   5%  0.465   0.540     11.1%        7.5
    2.00   3% 2.060   8%  0.465   0.564     16.1%        9.9
    2.00   3% 2.060  10%  0.465   0.580     19.5%       11.5
    2.00   6% 2.120   5%  0.465   0.515      9.3%        5.0
    2.00   6% 2.120   8%  0.465   0.539     14.3%        7.4
    2.00   6% 2.120  10%  0.465   0.555     17.6%        9.0
    2.50   0% 2.500   5%  0.372   0.452     13.0%        8.0
    2.50   0% 2.500   8%  0.372   0.472     18.0%       10.0
    2.50   0% 2.500  10%  0.372   0.485     21.3%       11.3
    2.50   3% 2.575   5%  0.372   0.432     11.1%        6.0
    2.50   3% 2.575   8%  0.372   0.451     16.1%        7.9
    2.50   3% 2.575  10%  0.372   0.464     19.5%        9.2
    2.50   6% 2.650   5%  0.372   0.412      9.3%        4.0
    2.50   6% 2.650   8%  0.372   0.431     14.3%        5.9
    2.50   6% 2.650  10%  0.372   0.444     17.6%        7.2
    3.00   0% 3.000   5%  0.310   0.377     13.0%        6.7
    3.00   0% 3.000   8%  0.310   0.393     18.0%        8.3
    3.00   0% 3.000  10%  0.310   0.404     21.3%        9.4
    3.00   3% 3.090   5%  0.310   0.360     11.1%        5.0
    3.00   3% 3.090   8%  0.310   0.376     16.1%        6.6
    3.00   3% 3.090  10%  0.310   0.387     19.5%        7.7
    3.00   6% 3.180   5%  0.310   0.344      9.3%        3.4
    3.00   6% 3.180   8%  0.310   0.359     14.3%        4.9
    3.00   6% 3.180  10%  0.310   0.370     17.6%        6.0
    3.50   0% 3.500   5%  0.266   0.323     13.0%        5.7
    3.50   0% 3.500   8%  0.266   0.337     18.0%        7.1
    3.50   0% 3.500  10%  0.266   0.347     21.3%        8.1
    3.50   3% 3.605   5%  0.266   0.308     11.1%        4.3
    3.50   3% 3.605   8%  0.266   0.322     16.1%        5.6
    3.50   3% 3.605  10%  0.266   0.331     19.5%        6.6
    3.50   6% 3.710   5%  0.266   0.295      9.3%        2.9
    3.50   6% 3.710   8%  0.266   0.308     14.3%        4.2
    3.50   6% 3.710  10%  0.266   0.317     17.6%        5.1
    4.00   0% 4.000   5%  0.232   0.283     13.0%        5.0
    4.00   0% 4.000   8%  0.232   0.295     18.0%        6.3
    4.00   0% 4.000  10%  0.232   0.303     21.3%        7.1
    4.00   3% 4.120   5%  0.232   0.270     11.1%        3.7
    4.00   3% 4.120   8%  0.232   0.282     16.1%        4.9
    4.00   3% 4.120  10%  0.232   0.290     19.5%        5.7
    4.00   6% 4.240   5%  0.232   0.258      9.3%        2.5
    4.00   6% 4.240   8%  0.232   0.270     14.3%        3.7
    4.00   6% 4.240  10%  0.232   0.277     17.6%        4.5

A2. Same thing, closed form (does not depend on the price)
   gap   thr5%  thr8%  thr10%
     0%  13.0%  18.0%  21.3%
     3%  11.1%  16.1%  19.5%
     5%   9.9%  14.9%  18.2%
     6%   9.3%  14.3%  17.6%
    10%   6.8%  11.8%  15.1%

A3. Market-only pick: best/second-best gap needed = (1+thr)/(1-margin) - 1
   margin  4%: thr  2% -> gap  6.2%, thr  3% -> gap  7.3%, thr  5% -> gap  9.4%, thr  8% -> gap 12.5%, thr 10% -> gap 14.6%
   margin  7%: thr  2% -> gap  9.7%, thr  3% -> gap 10.8%, thr  5% -> gap 12.9%, thr  8% -> gap 16.1%, thr 10% -> gap 18.3%
   margin 10%: thr  2% -> gap 13.3%, thr  3% -> gap 14.4%, thr  5% -> gap 16.7%, thr  8% -> gap 20.0%, thr 10% -> gap 22.2%

B. Alternative settings: raw model edge needed (rows: market weight, margin; cols: threshold)
   best price 0% above second-best
   w_mkt margin   thr2%   thr3%   thr5%
     0.0     4%    2.0%    3.0%    5.0%
     0.0     7%    2.0%    3.0%    5.0%
     0.0    10%    2.0%    3.0%    5.0%
     0.2     4%    3.5%    4.8%    7.3%
     0.2     7%    4.2%    5.5%    8.0%
     0.2    10%    5.0%    6.2%    8.7%
     0.4     4%    6.0%    7.7%   11.0%
     0.4     7%    8.0%    9.7%   13.0%
     0.4    10%   10.0%   11.7%   15.0%
     0.6     4%   11.0%   13.5%   18.5%
     0.6     7%   15.5%   18.0%   23.0%
     0.6    10%   20.0%   22.5%   27.5%
   best price 3% above second-best
   w_mkt margin   thr2%   thr3%   thr5%
     0.0     4%    2.0%    3.0%    5.0%
     0.0     7%    2.0%    3.0%    5.0%
     0.0    10%    2.0%    3.0%    5.0%
     0.2     4%    2.8%    4.0%    6.5%
     0.2     7%    3.6%    4.8%    7.3%
     0.2    10%    4.3%    5.6%    8.1%
     0.4     4%    4.1%    5.7%    9.1%
     0.4     7%    6.1%    7.8%   11.1%
     0.4    10%    8.2%    9.9%   13.2%
     0.6     4%    6.7%    9.2%   14.2%
     0.6     7%   11.3%   13.8%   18.8%
     0.6    10%   15.9%   18.4%   23.4%
   best price 6% above second-best
   w_mkt margin   thr2%   thr3%   thr5%
     0.0     4%    2.0%    3.0%    5.0%
     0.0     7%    2.0%    3.0%    5.0%
     0.0    10%    2.0%    3.0%    5.0%
     0.2     4%    2.1%    3.3%    5.8%
     0.2     7%    2.9%    4.1%    6.6%
     0.2    10%    3.6%    4.9%    7.4%
     0.4     4%    2.2%    3.8%    7.2%
     0.4     7%    4.3%    5.9%    9.3%
     0.4    10%    6.4%    8.1%   11.4%
     0.6     4%    2.4%    4.9%    9.9%
     0.6     7%    7.1%    9.6%   14.6%
     0.6    10%   11.9%   14.4%   19.4%

C. Multiple legs (EV >= 3% on blended p AND model within 5 points of market p), w 0.4, margin 7%
   second  min gap best/second needed when model sits the full 5 points above market
    1.15     6.8%
    1.25     6.5%
    1.40     6.0%
    1.55     5.5%
    1.70     5.0%
    2.00     4.0%
    3.00     1.0%
    3.34    -0.0%

D. Flat stakes, 780 bets (15 a week x 52): chance of a losing year
   odds  edge  sd/bet  SE_yield  P(loss) normal  exact  simulated
    1.5    2%  0.700    2.51%      21.2%     20.1%    20.3%
    1.5    3%  0.696    2.49%      11.4%     10.7%    10.7%
    1.5    5%  0.687    2.46%       2.1%      2.0%     1.9%
    2.0    2%  1.000    3.58%      28.8%     27.6%    27.7%
    2.0    3%  1.000    3.58%      20.1%     19.1%    19.2%
    2.0    5%  0.999    3.58%       8.1%      7.6%     7.7%
    3.0    2%  1.421    5.09%      34.7%     33.5%    33.6%
    3.0    3%  1.424    5.10%      27.8%     26.6%    26.7%
    3.0    5%  1.431    5.12%      16.5%     15.5%    15.6%

E. Bets needed for yield to be 2 standard errors above zero: n = (2 x sd / edge)^2
   odds   edge2%   edge3%   edge5%   (weeks at 15 bets a week in brackets)
    1.5   4,896 ( 326)   2,152 ( 143)     756 (  50)
    2.0   9,996 ( 666)   4,440 ( 296)   1,596 ( 106)
    3.0  20,196 (1346)   9,018 ( 601)   3,276 ( 218)

F. Cross-check against Buchdahl's published example (1,000 bets, odds 2, EV 5%)
   SE of yield 3.16%, z 1.58, P(loss) 5.7%

G. Illustration: flat 7% haircut vs Buchdahl's margin-proportional-to-odds rule
   fair = n*O/(n - M*O) with n = 2 outcomes and overround M = 1/0.93 - 1 (7.5%), an assumed figure
   price  flat fair  flat factor  prop-to-odds fair  equivalent factor
    1.3     1.398       0.930            1.367            0.951
    1.5     1.613       0.930            1.590            0.944
    2.0     2.151       0.930            2.163            0.925
    2.5     2.688       0.930            2.760            0.906
    3.0     3.226       0.930            3.382            0.887
    3.5     3.763       0.930            4.031            0.868
    4.0     4.301       0.930            4.709            0.849
```

### Gaps
- The 7% margin itself is not checked here; only its consequences are. No source read gives a measured margin for UK over-only player props by price band.
- The shrinkage gate (the edge must clear the threshold at k = 0, 5 and 10) is not included in these figures; it can only raise the bar further, by an amount that depends on sample size per player.
- The variance figures assume flat stakes, independent bets and one common price. Several picks from one match are correlated, which widens the real spread.
- The variance of closing line value per bet was not estimated, so the method's "scale at 300+ bets with CLV t > 2.5" rule is not checked.
