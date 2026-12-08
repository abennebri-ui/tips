# Smart Betting Club podcast: two episodes read as transcripts

Added 8 December 2026, after the main report.

## How these were obtained

YouTube captions could not be fetched (bot check). Both recordings are also episodes of the Smart Betting Club podcast, so the audio was downloaded from the podcast's own public feed and transcribed by machine in this session (NVIDIA Parakeet TDT 0.6b v2 through sherpa-onnx, with voice-activity segmentation). The full transcripts are not stored in this repository because the repository is public and the recordings are the publisher's copyright.

Reliability of the text: machine transcription, not checked against the audio by ear. Proper names are often garbled (the guest's name comes out several ways; "Abelson" appears as "Ableson", "Aberson"), and speaker turns are not labelled, so attribution below rests on context. Quotes are given as transcribed, with obvious mis-hearings corrected in square brackets. Timestamps are minutes:seconds into the podcast audio, which may differ from the YouTube video by a few seconds.

| Episode | Speakers | Length | Published |
|---|---|---|---|
| SBC Podcast 88, "Jeevan Jeyaratnam on Player Markets, Pricing, & Goal Scorer Odds" ([episode page](https://smartbettingclub.com/blog/%f0%9f%8e%99-sbc-podcast-episode-88-jeevan-jeyaratnam-on-player-markets-pricing-goal-scorer-odds/)) | Peter Ling (host); Jeevan Jeyaratnam, Chief Betting Officer, Abelson | 51 min | 5 May 2025 |
| "Smart Bash Live: Getting Down Is The Real Edge" ([episode page](https://smartbettingclub.com/blog/getting-money-down-is-the-real-edge-smart-bash-2026-live-sbc-podcast/)) | Peter Ling (host); Jeevan Jeyaratnam; Phil Smith (professional bettor, ex Betfair trader); Varun Sudhakar (chief executive of a betting exchange and brokerage) | 35 min | June 2026 |

Jeyaratnam's credential: about 20 years compiling player-market prices, first at Super Soccer Oddsfeed and, since a 2017 acquisition, at Abelson (ep. 88, 02:06-05:26, his own account).

## What the transcripts establish

Everything in this section is a statement by Jeyaratnam unless marked otherwise. "Ep. 88" and "Bash" give the source.

### Who prices the three target bookmakers' player markets

- **Sky Bet and Paddy Power take Abelson's feed.** Asked which operators Abelson works with: "we count Flutter, so Sky Bet, Paddy Power, Betfair plus all of their other global brands. Entain, so that's [bwin], [Ladbrokes], Coral, [Sportingbet] ... Evoke, William Hill and 888, Playtech ... [Betsson], Betway, [Kaizen], which is Betano and [Stoiximan] ... Hong Kong Jockey Club" (ep. 88, 06:58-07:39). This upgrades the earlier show-notes claim to the speaker's own words and names the Flutter brands.
- **Bet365 prices in-house.** "I think Bet365 are probably the only ones that remain of the top tier bookmakers that keep all of this in house" (ep. 88, 09:44). His opinion as a competitor's supplier, not Bet365's statement.
- **Operators do not all use the feed the same way.** Some tweak prices for the Premier League and let Abelson's prices "flow through with margin" for lesser leagues; Sky Bet "certainly for the top competitions" has an internal platform giving "full control over" which players to tweak or show; some take raw prices and apply their own margin; some take only the player expectancies and run their own algorithms (ep. 88, 10:16-11:46). So Sky Bet and Paddy Power sharing a supplier does not by itself prove identical prices; the owner reports that in practice they do share prices.
- **Boosted prices are set by the operator's own trading and marketing teams**, not by Abelson (ep. 88, 11:46).
- **Outsourcing is the norm below the top tier.** "pretty much everyone bar the very top tier one operators have largely outsourced pricing [and] risk management" (Bash, 04:20).

### How the feed is built

- **Coverage.** Goalscorer prices for "150 plus competitions" and "over seventeen thousand matches per season". For bigger competitions ("Premier League or the top leagues in Europe, MLS, Brazil [Serie A]") the stats markets are added: "56 different player markets per player per match" (ep. 88, 08:05-08:47).
- **Stats markets come from a model.** Shots, shots on target, tackles and similar are offered "in conjunction with Twenty First Group", a data analytics firm that "crunch the data to provide expectancies for a lot of our stats-based markets. And then we polish that output" (ep. 88, 01:32 and 15:44-16:04). He draws a distinction: goalscorer patterns are "fairly easy to discern", while fouls won, tackles and shots need modelling at scale (ep. 88, 15:20-15:56).
- **Structure: team total times player share, summing to 100%.** "we like to work to a framework of these metrics should be priced to one hundred percent of the expected metric total", with adjustments to other players when one is priced artificially short (ep. 88, 18:42-19:08). The feed carries each player's expectancy and "the player share figure ... percentage of that team's expected total" (ep. 88, 11:19-11:46).
- **New or thin-data players are priced from league-specific benchmarks** (ep. 88, 16:30-17:07).
- **Compilers update each player's stats by hand after every match**, to review "who played where" and who is suspended next (ep. 88, 12:40-13:14). Fifteen compilers split the competitions between them.
- **Abelson does not see bets.** "we don't [see] bet flow"; it relies on feedback from operators (ep. 88, 17:27-17:46).

### Where he says the prices are wrong

- **Players out of position.** "the one that I always say to people [as the] thing to look out for is players playing out of position ... If you've got the left back priced up as a left back and he's in at 3.5% ... but he's actually playing as a left forward, there's almost a 10%, 12% differential there ... that's going to overcome all of your margin" (ep. 88, 38:21-38:57). A year later: "every week there'll be players that are playing in a different position to expected. Those are the best ways of gaining an edge", with Patrick Dorgu moving to the left wing as his example: "We had also priced him as a left back, but we saw the news [and adjusted] him. Others are slower. And that's really where the edge is" (Bash, 17:16-18:04). All his examples are goalscorer prices.
- **The window between lineups and kick-off.** "The most important phase ... is when the team news comes out ... That 45 minutes to an hour is crucial" (ep. 88, 19:35-20:03). For matches Abelson trades in play, shares are rescaled to 100% automatically once Opta passes the lineup through. For matches it does not trade in play, "we aren't necessarily snapping everything to 100% ... from the time the lineups are announced to the kickoff, there's going to be bits of value. The difficult thing is ... [to] find it fast enough" (ep. 88, 22:05-22:53). His examples of uncovered leagues are Italy's Serie B and Bulgaria.
- **You need a view before the lineup lands.** Lineups reach Abelson through Opta or Genius, which can be later than social media. "you've got to be fast and you've got to have an inkling before ... for a particular player in a particular match", because checking every lineup after release is "too late" (ep. 88, 23:52-24:54).
- **A dominant player is absent.** When one player takes a very large share of a team's goals (his examples: 60% and 42%), his replacement is "just not going to be worth 40% of the market", so the share has to be spread across the others, and the lower team total only partly accounts for it (ep. 88, 29:44-30:25). The host, not Jeyaratnam, calls this "a bit of a tip".
- **A player priced wrong repeatedly.** "if you find a player that is consistently priced wrong or priced in the wrong position, you need to follow that for as long as you can until it's changed" (ep. 88, 41:12-41:48).
- **Penalty takers.** Abelson keeps a sheet of penalty and likely free-kick takers; when it is unclear, his view is that "the majority of the punters don't know either" (ep. 88, 25:44-26:13; Bash, 18:04-18:27).
- **Cards and suspensions.** Operators asked Abelson to shorten card prices on Barcelona players thought likely to take a booking to serve a suspension early, producing "really quite artificial prices" (ep. 88, 17:46-18:42). In Brazil's Serie A, loaned players one booking from a ban were booked at close to "100% hit rate" before the fixture against their parent club, until prices went to 1/5 and 1/7 (ep. 88, 45:44-47:08).
- **Bet365 leaves stale players in minor competitions.** On a Copa Libertadores match Bet365 was "showing the injured Edinson Cavani as favourite" with two more injured or suspended players listed: "It's just poor management of the market" (Bash, 09:23-11:38). A single example from a competitor.
- **Prices bent by popularity.** Recreational money concentrates on Haaland, Kane and Mbappé, including shots on target, and tipster selections "snowball" (his example is a player's 3+ shots) (ep. 88, 27:33-28:25). Prices on such players are shortened on operator feedback.
- **Margin against error.** "The opportunity to find a [rick], or ... just a price that is too big in a goal [scorer] market is far more likely [than in match odds], even though the margins in those products are far greater" (ep. 88, 38:09-38:21).

### Rules and substitute promotions

- **Bet365's non-starter rule.** He refers to "the void if not starting rule, which Bet365 have now [brought] in" (Bash, 10:10). This agrees with the owner's report.
- **Substitute promotions.** "365 and Paddy Power did it first, I think. [Hills] do it too ... if your player comes off ... the player who comes on assumes the bet" (ep. 88, 44:19-44:53). He says five substitutes had "really not done the punter any favours". Nothing on which markets or leagues each covers.
- **Same price, different rules.** Books that copy Bet365's prices without its void rule are mispriced for their own rules: "this is the price if you're offering all of these concessions. This is not the price if you're offering your rules" (Bash, 10:17-11:18). The books he names are outside the owner's three; the principle is the same one the report draws on settlement rules.

### Accounts and closing prices

- **Competition tier decides how visible a bet is.** Bookmakers tier competitions; in a low tier such as the Dutch second division a bet "will stick out a bit more". "if you think you've got a small edge on a Premier League [anytime scorer] then I think you're going to have a pretty, pretty large [rope]" (ep. 88, 39:57-40:44).
- **Tier-one books score accounts on closing prices.** Reading a note from a former employee of an unnamed tier-one operator: accounts are "often ... flagged on registration before a bet has been placed", and bets "are scored on their profitability long term using closing line value and other metrics to derive an overall shrewdness score"; "AI will pick up your bet as soon as you put the good bet on" (Bash, 22:40-23:33). He adds that many other UK bookmakers have "nowhere near this level of sophistication" (Bash, 23:33-24:17).
- **Props specifically.** "betting a closing line value bet may get you limited on, you know, soccer props, but it might not get you limited on horse racing or golf" (Bash, 27:18-27:32).
- **Niche markets.** "you've got to be very careful betting on niche markets where there's little liquidity ... it is important not to overstake" (Bash, 15:15-15:45).
- **Other panellists.** Phil Smith uses anytime-scorer legs inside accumulators to make an account look like a losing one, avoids bet builders as "quite tricky", and says accounts last "six to twelve months" that way against "a few weeks" for daily singles (Bash, 07:57-08:24, 20:42-21:09, 24:17-24:36). Varun Sudhakar says derivative markets of high-liquidity events, including cards, corners and anytime scorer, are where his brokerage still gets bets accepted (Bash, 15:55-16:31, 26:06-26:43, 32:01-32:30). Both concern larger stakes than the owner's.

### Bet builders

- Player markets grew because of bet builders, and he describes player cards and goalscorers as "[not] really correlated", so combining them "almost multiplies the price" (ep. 88, 43:04-44:11). Abelson was launching its own player-first bet builder product in mid-2025 (ep. 88, 48:19-49:32). Nothing on how correlation is priced.

## What this changes in the report

Inferences drawn from the above, not statements by the speakers.

1. **The "one opinion" finding is firmer.** The report marked Abelson supplying Flutter as show-notes only. The supplier's own chief betting officer names Sky Bet and Paddy Power as clients and says Bet365 prices in-house. With the owner's report that Sky Bet and Paddy Power share prices, the owner faces two independent opinions: Bet365's, and Abelson's as resold by Flutter. A gap between Bet365 and the Flutter pair is a disagreement between two models and is the main market signal available.
2. **The supplier's method is the method's own.** Abelson prices a team expectancy and a player share that sum to 100%. The skill's step 4 does the same. An edge therefore has to come from a better share or a better team total, and the cases he names (position, absence, set-piece duty) are all share errors. That supports building the candidate pool from share-changing events.
3. **The trigger list moves from opinion-in-summary to opinion-in-transcript**, but his concrete examples are goalscorer and card prices. For shots, shots on target, fouls and tackles the expectancies come from Twenty First Group's model, and he gives no example of that model being wrong. Extending the triggers to stats markets remains an inference.
4. **Timing.** His account favours having a prepared list before lineups (who would be mispriced if he starts in which role) and acting in the 45-60 minutes after they land, and it says the slack is larger in matches the supplier does not trade in play. That agrees with the report's "player props at confirmed lineups" and adds the need for preparation beforehand.
5. **Closing prices.** Nothing here bears on whether closing prices prove a method works. It does confirm that at least one tier-one bookmaker uses them to score accounts, football props included. That is a reason accounts get restricted, not a reason to track them.
6. **Not answered by either episode:** margins on stats markets, how correlation is priced in builders, what Super Sub is worth, and whether Twenty First Group's stats model has known weaknesses.
