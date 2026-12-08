# External data sources, sharp reference prices and tools for football prop pricing (state at 8 December 2026)

Access note for the report writer (read first). All research was done on 8 Dec 2026. This session's network policy blocked every provider site tried (the-odds-api.com, ukoddsapi.com, rebelbetting.com, awfulannouncing.com, readthedocs, github.io all refused); only github.com, raw.githubusercontent.com, pypi.org and the StatsHub connector could be read directly. The shared web-search budget also ran out part-way, so several key questions (lineup timing, referee sources, projection sites, OddsJam/OpticOdds/Unabated/Betstamp/Pikkit/Bet Hero/Oddspedia/Oddsportal/BetBurger detail, Smarkets/Matchbook, Asian books) got little or no evidence. No pricing or terms page of any odds vendor was read in full. Evidence tags used on every finding:

- **[FT]** full text read directly this session (GitHub file, cloned repo, PyPI metadata, or a live StatsHub connector result).
- **[SS]** search-engine summary/snippet only; the page itself could not be opened. Treat as unverified until the page is read.
- **direct** = the source states or shows it; **inference** = my reading of it.
- **weak** = affiliate, vendor marketing, forum or user review.

## 1. Sharp reference prices for props: Pinnacle, exchanges, Asian books

### Takeaway
A usable sharp reference exists for team props only, and part of it is already inside StatsHub: the connector carries Pinnacle and Betfair Exchange for match markets including match/team corners and cards, though on the one live fixture checked Pinnacle had not posted corners or cards about 11 hours before kick-off and the exchange showed corners only. For player props (shots, SoT, fouls, tackles) no two-sided or sharp price was found anywhere: Pinnacle's own market list shows only a shots-on-goal over/under and goalscorer props, and a developer's October 2026 probe of The Odds API found Pinnacle and the Betfair Exchange listing no Premier League player shots at all.

### Cited Findings
**StatsHub already carries Pinnacle and Betfair Exchange (direct, [FT], connector calls 8 Dec 2026 ~08:45 UTC)**
- The connector states: "Pinnacle and Betfair Exchange are priced here for match markets only (result, goals, both teams to score, handicaps, match and team corners, cards). Smarkets and Matchbook are not priced in getMatchOdds." Player markets come from Bet365, BetMGM UK, Paddy Power, Sky Bet, William Hill, Ladbrokes, Betfred, BetVictor, Unibet, 10bet, BoyleSports, Betway and Coral — [StatsHub getMatchOdds, Manchester United v RB Leipzig](https://www.statshub.com/fixture/manchester-united-vs-rb-leipzig-mvxqct/582657)
- Same fixture (UCL, kick-off 20:00 UTC, checked ~11 h before): Pinnacle 1X2 was present (2.00 / 4.24 / 3.37) and draw-no-bet (1.53 / 2.58), but for total corners and total cards the connector said "Pinnacle has not priced this yet" — [StatsHub getMatchOdds](https://www.statshub.com/fixture/manchester-united-vs-rb-leipzig-mvxqct/582657)
- Betfair Exchange total corners were present on three lines: over/under 8.5 at 1.53 / 2.48, 9.5 at 1.95 / 1.89, 10.5 at 2.54 / 1.52. No exchange price appeared on total cards or team cards. StatsHub's own explanation says exchange prices are "before commission and never best" — [StatsHub getMatchOdds](https://www.statshub.com/fixture/manchester-united-vs-rb-leipzig-mvxqct/582657)
- For comparison on the same 9.5 corners line: Bet365 1.83 / 1.83, Paddy Power 2.00 / 1.73, Sky Bet 2.00 / 1.73 (Sky Bet price a day old) — [StatsHub getMatchOdds](https://www.statshub.com/fixture/manchester-united-vs-rb-leipzig-mvxqct/582657)
- Player SoT 0.5 prices for the home team came from up to 19 books, including non-UK books (Winamax, Bwin, Codere, LeoVegas ES, Paf ES) but neither Pinnacle nor Betfair Exchange — [StatsHub getPlayerStatsWithOdds](https://www.statshub.com/fixture/manchester-united-vs-rb-leipzig-mvxqct/582657)

**Pinnacle: access and API**
- Pinnacle's own API documentation: "Access to Pinnacle API suite has been closed for the general public since July 23rd, 2025. We offer bespoke data services for select high value bettors & commercial partnerships. We also support academics and pregame handicapping projects." A funded account is required. (direct, [FT], read 8 Dec 2026) — [pinnacleapi documentation README](https://github.com/pinnacleapi/pinnacleapi-documentation)
- The Lines API specification has separate "specials" endpoints (`/v1/fixtures/special`, `/v1/odds/special`) with a `category` field; the examples shown are "1/4 Totals" and "Outright Winner", not football player props (direct, [FT]) — [Pinnacle Lines API OpenAPI spec](https://raw.githubusercontent.com/pinnacleapi/pinnacleapi-documentation/refs/heads/master/openapi-specification/linesapi-oas.yaml)
- UK access: Pinnacle left the UK in 2014 and withdrew its UK Gambling Commission licence application in 2018, saying "now is not the right time" (direct, [SS], trade press) — [SBC News 2018](https://sbcnews.co.uk/sportsbook/2018/05/02/pinnacle-withdraws-ukgc-licence-application/); [iGaming Business](https://igamingbusiness.com/legal-compliance/pinnacle-drops-licence-plans-in-uk/)
- A rating site that says it read the Anjouan licence register on 25 Oct 2026 lists the United Kingdom among territories excluded under Pinnacle's licence ([SS], weak, secondary) — [footboom1 Pinnacle rating](https://www.footboom1.com/en/rating/pinnacle). A tipster page about a year old says "Pinnacle is still not back in the UK" ([SS], weak) — [Kick Off Profits](https://kickoffprofits.com/systems/professional-under-shots-on-target-tips/)

**Pinnacle: which football props exist, margins, limits**
- Pinnacle's "bets and sports offered" page lists, for soccer, an anytime goalscorer market and an "Over/Under Shots on Goal" player prop, plus bookings (yellow = 1 point, red = 2) and corners as handicap, money line and total (direct, [SS], page undated) — [Pinnacle bets offered](https://www.pinnacle.com/en/future/bets-sports-offered)
- Developer probe of The Odds API, 9 Oct 2026, six leagues (Premier League, La Liga, Bundesliga, Serie A, Ligue 1, Championship): Pinnacle listed alternate goal totals, corner totals and BTTS in every league but no team goal totals; Pinnacle's median two-sided margin on corner totals was 5.4–6.2% in the top five leagues and 5.4% in the Championship, against 6.6–11% at other books (LeoVegas 8.8% in the Championship); on alternate goal totals Pinnacle was 3.6–4.8%. Player shots on target were listed by only 5–7 books in the top five leagues and not offered in the Championship. Single developer's data pull; page fetched and summarised by tool (direct, [FT]) — [phat-d0/Soccer_Stats PR #22](https://github.com/phat-d0/Soccer_Stats/pull/22)
- Same developer, 6 Oct 2026, one live and two historical snapshots across all five Odds API regions: "Pinnacle, the Betfair exchange, DraftKings and BetMGM show no EPL player shots"; "No book in the uk or au regions prices shots at all, apart from TABtouch (on target only)"; every book that lists player shots lists the over only (direct, [FT]) — [Soccer_Stats docs/edge.md](https://github.com/phat-d0/Soccer_Stats/blob/claude/soccer-stats-scaffold/docs/edge.md)
- Vendor blog: on a La Liga fixture Pinnacle carried 16 corner markets with a 4.73% margin on corners over/under 9.5, and opening base limits of $1,500 on 1X2 and Asian handicap, $1,000 on goals over/under, $250 on corners and $75 on correct score ([SS], weak, vendor marketing) — [OddsPapi La Liga post](https://oddspapi.io/blog/la-liga-odds-api/)
- Affiliate guides put Pinnacle player-prop margins at 3–5% and say props carry lower limits "meaning less sharp money shapes the line" ([SS], weak) — [agentbets Pinnacle prop bets](https://agentbets.ai/guides/pinnacle-prop-bets/); [betherosports](https://betherosports.com/blog/how-to-use-pinnacle)
- The Odds API notes Pinnacle odds "are from public website which may incur a delay" ([SS]) — [odds-api.io blog on the Pinnacle API shutdown](https://odds-api.io/blog/pinnacle-api-shutdown-alternatives); a third-party review says Pinnacle is 30 seconds behind on OddsPapi self-serve plans ([SS], weak) — [dino.markets OddsPapi review](https://dino.markets/compare/oddspapi-review/)

**Are sharp-book prop prices actually sharp?**
- An independent analysis of 12,624 NFL player props across DraftKings, ESPN BET, BetMGM and Pinnacle found Pinnacle "consistently exhibits the sharpest pricing in the dataset" by Brier score, with small gaps between books. NFL, not football; single blog-hosted study ([SS]) — [Shaan Chanchani, Measuring Sportsbook Accuracy](https://shaanchanchani.github.io/articles/sportsbook-props)
- A US props specialist site argues the opposite framing: "In truth, there is no sharp book for props"; soft prop lines persist because limits are low ([SS], US sports) — [Establish The Run](https://establishtherun.com/understanding-the-current-ecosystem-of-nfl-player-props/)
- A vendor notes Pinnacle does not price US player props at all, so the benchmark there is "whatever a handful of US soft books post" ([SS], weak) — [OddsPapi blog](https://oddspapi.io/blog/mlb-player-props-api/)

**Betfair Exchange**
- Margins on main markets, 2017/18–2025/26 football-data sample: Betfair Exchange after 5% commission 3.6% on 1X2 and 2.9% on over/under 2.5 at the close, against Pinnacle 2.6% and 3.0%, Bet365 5.5% and 5.1% (direct, [FT], one developer's computation) — [Soccer_Stats docs/edge.md](https://github.com/phat-d0/Soccer_Stats/blob/claude/soccer-stats-scaffold/docs/edge.md); the same developer measured the exchange at 0.7–1.2% on goal totals before commission — [PR #22](https://github.com/phat-d0/Soccer_Stats/pull/22)
- Betfair's historic data service holds "complete historic data for nearly all markets offered on the Exchange since 2016", soccer included, filterable by event, market type and country. Tiers: Basic (free; last traded price at 1-minute intervals, no volume), Advanced (1-second, top-3 ladder, volume; paid), Pro (50 ms, full ladder, volume; paid). Even free sets must be "purchased" through the site (direct, [FT]) — [Betfair Data Scientists: using the Historic Data site](https://github.com/betfair-datascientists/betfair-datascientists.github.io/blob/master/src/data/usingHistoricDataSite.md); [data sources page](https://github.com/betfair-datascientists/betfair-datascientists.github.io/blob/master/src/modelling/dataSources.md)
- Betfair's developer docs say market types are listed by the `listMarketTypes` operation and should be filtered by market type code ([SS]) — [Betfair Betting Type Definitions](https://betfair-developer-docs.atlassian.net/wiki/spaces/1smk3cen4v3lu3yomq5qye0ni/pages/2687465/Betting+Type+Definitions)
- Review sites say corners and bookings exist on the exchange for major matches with thinner liquidity than main markets, and that lower-league liquidity is often too low to get matched ([SS], weak, no volume figures) — [predictmarkets.com review](https://predictmarkets.com/betfair-exchange/); [bookmakers.bet review](https://www.bookmakers.bet/review/betfair/)
- Betfair support: exchange markets "tend to be more liquid ... when they are close to the start time of the event" ([SS]) — [Betfair support](https://support.betfair.bet.br/en/app/answers/detail/10460-general-information-about-exchange)

**Asian books**
- A 2018 trade piece says that for Asian books "the only markets that matter – and to a huge extent the only markets that are offered – are the supremacy and expected goals markets" ([SS], dated) — [SBC News](https://www.sbcnews.co.uk/features/2018/08/28/winning-post-the-complexities-of-the-asian-market/)

### Inferences
- The method currently builds its team-prop market probability from a power-devig of the median UK book. StatsHub already returns Pinnacle and Betfair Exchange on match/team corners and cards when they are priced, so the cheapest improvement is to read those two by name (`bookmakers: ["Pinnacle","Betfair Exchange"]`) and anchor on them when present. No new subscription is needed for this.
- On the one fixture checked, the exchange's back prices on corners summed to 104.2% (9.5 line), 105.7% (8.5) and 105.2% (10.5), my calculation from the prices above. That is a wide back-to-back spread: the mid-point is informative but the exchange is thin enough that a single side's price is not a fair price. Bet365's 1.83/1.83 is 109.3% and Paddy Power's 2.00/1.73 is 107.8% on the same line, so the exchange mid and Pinnacle's reported 5.4–6.2% corner margin are tighter than the target books but not by a large factor.
- Pinnacle posts side markets late and with low limits (vendor claim: $250 on corners at open; connector: not priced 11 h out). A reference that appears only close to kick-off fits the method's T-60 re-check better than its day-before scan.
- For player shots, SoT, fouls, fouls won and tackles there is no sharp or two-sided price in any source found. The fair price for those markets has to keep coming from the model plus the top-of-market anchor; an outside "sharp line" cannot replace forward calibration.
- UK residents cannot hold a Pinnacle account, so Pinnacle is a view-only reference via third parties (StatsHub, odds APIs). Whether viewing pinnacle.com from the UK is geo-blocked was not established.

### Gaps
- Pinnacle's UK status in 2026: no report of a new UK licence or return was found, and no Pinnacle page stating its current restricted territories was read; the 2026 exclusion rests on one weak secondary source.
- Pinnacle's current football prop menu by league (shots, tackles, fouls, cards per player), its prop limits and margins: no primary page could be opened. The only primary-origin statement is the search summary of Pinnacle's bets-offered page (shots on goal and goalscorer only).
- Whether Pinnacle ever appears in StatsHub for corners/cards, how often, and how long before kick-off: one fixture checked, not priced. Needs a forward log across a weekend of league fixtures.
- Betfair Exchange: which football market types exist in 2026 (corners odds, corners over/under, cards over/under, bookings odds, player "shown a card", any player shots market) and their matched volumes. Not confirmed from any primary source this session. Unverified background knowledge (not sourced here): the exchange has for years listed match corners and bookings markets on major fixtures and no player shots/fouls/tackles markets.
- Betfair API access cost and terms (delayed vs live application key), and Advanced/Pro historic data prices: not found.
- Smarkets and Matchbook corner/card/prop markets, liquidity and APIs: nothing found. StatsHub does not carry either.
- SBOBET, ISN, Singbet corners/bookings markets and broker access for UK residents: nothing found.
- No named professional (Buchdahl, Smart Betting Club, Unabated) statement on football prop sharpness was retrieved; the sharpness evidence above is all US-sport.

## 2. Odds aggregation APIs, screens and value-bet scanners

### Takeaway
No independent evidence was found that any odds API or value scanner covers Bet365, Sky Bet and Paddy Power football player props against a sharp reference. The best-known API (The Odds API) says its player props are "mainly limited to US sports and US bookmakers", and a live probe confirmed no UK-region book returned Premier League shots there; the only product claiming full UK player-prop coverage (UK Odds API, £149/month) is known from its own marketing alone, and RebelBetting's official market list contains no player props.

### Cited Findings
**The Odds API**
- Official markets page: coverage of player props "is mainly limited to US sports and US bookmakers at this time"; props are fetched one event at a time via `/events/{eventId}/odds`; `player_shots_on_target` appears in an EPL example request with `regions=eu` ([SS], direct) — [The Odds API betting markets](https://the-odds-api.com/sports-odds-data/betting-markets.html); [EPL odds page](https://the-odds-api.com/sports-odds-data/epl-odds.html)
- UK bookmakers named for match odds include Unibet, William Hill, Ladbrokes, Betfair, BetVictor and Paddy Power ([SS]) — [EPL odds page](https://the-odds-api.com/sports-odds-data/epl-odds.html)
- Pricing: free 500 credits a month; paid tiers $30, $59, $119 and $249 a month; historical snapshots "available for all sports and bookmakers covered" on paid plans ([SS] of the official homepage; third-party reviews disagree on whether the free tier includes history) — [The Odds API](https://the-odds-api.com/); [sportsapis.dev review](https://sportsapis.dev/apis/the-odds-api)
- Cost rules as used in practice: live event odds 1 credit × markets × regions; historical event odds 10 credits × markets × regions; a `bookmakers=` list of up to 10 books counts as one region (direct, [FT], developer notes dated 6–7 Oct 2026) — [Soccer_Stats docs/player_props.md](https://github.com/phat-d0/Soccer_Stats/blob/claude/soccer-stats-scaffold/docs/player_props.md)
- Who prices EPL `player_shots` / `player_shots_on_target` there: FanDuel (us), 1xBet (eu; 165 shot lines on 40 players in one snapshot), Kambi books BetRivers, BallyBet, Unibet, betPARX (about 50 lines on about 22 players), TABtouch (au, on target only). Over only at every book; zero lines with both sides in three snapshots (direct, [FT]) — [Soccer_Stats docs/edge.md](https://github.com/phat-d0/Soccer_Stats/blob/claude/soccer-stats-scaffold/docs/edge.md)

**UK Odds API (ukoddsapi.com) — vendor claims only**
- Claims 34 UK bookmakers (30+ on another page) including Bet365 (bookmaker code UO004) and Sky Bet; 10 player markets on the full package including shots, shots on target, fouls, fouls won, tackles, passes, assists and goalkeeper saves; pre-match football only; player props on the Pro plan at £149 a month, Business £359 a month with an arbitrage endpoint. Paddy Power player-prop coverage was not confirmed in the results ([SS], weak: vendor's own site and its own competitor comparison) — [UK Odds API player props](https://ukoddsapi.com/player-props-api); [market coverage](https://ukoddsapi.com/market-coverage/); [comparison blog](https://ukoddsapi.com/blog/ukoddsapi-vs-competitors)

**Other odds APIs**
- StatsHub sells its own odds API: "in-play and pre-match prices, player props and live scores from 400+ bookmakers, including Bet365, DraftKings, FanDuel and Betfair" ([SS], vendor; no price found) — [StatsHub odds API](https://statshub.com/odds-api)
- OddsPapi: claims 350+ bookmakers; corners and cards from a median of 92 bookmakers; player props are an extra-cost option per bookmaker; reviews cite a free tier of 250 requests a month and paid plans from about $49 a month, with conflicting accounts ([SS], weak) — [OddsPapi markets docs](https://oddspapi.io/en/docs/markets); [sportsapis.dev review](https://sportsapis.dev/apis/oddspapi); [dino.markets review](https://dino.markets/compare/oddspapi-review/)
- odds-api.io: advertises 250–500+ bookmakers (figures differ by page), pay-per-bookmaker pricing, soccer player props; Bet365 appears in its examples; Sky Bet and Paddy Power not seen ([SS], weak) — [odds-api.io](https://odds-api.io/); [player props docs](https://docs.odds-api.io/examples/player-props)
- OpticOdds: "direct feeds from 200+ sportsbooks, plus player props"; pricing unpublished; a competitor's comparison says "around $5,000/month per sport" ([SS], weak, community-reported figure) — [OpticOdds](https://www.opticodds.com); [odds-api.io comparison](https://odds-api.io/compare/optic-odds)
- SportsGameOdds: lists soccer props for shots, shots on goal, tackles, fouls committed and fouls drawn, naming bet365, PrizePicks and Novig; free tier 2,500 objects a month (8 leagues, 9 bookmakers); Rookie $149 and Pro $499 a month ([SS], vendor and third-party guide) — [SportsGameOdds Premier League coverage](https://sportsgameodds.com/blog/premier-league-betting-markets-api); [player props API](https://sportsgameodds.com/player-props-odds-api)
- TheStatsAPI: player-prop odds endpoint with tackles, fouls and shots; example shows a bet365 player-shots price ([SS]) — [TheStatsAPI player odds](https://www.thestatsapi.com/docs/api-reference/matches/player-odds)
- Sportradar Odds Comparison Player Props: soccer limited to top leagues, top US bookmakers the focus ([SS]) — [Sportradar docs](https://developer.sportradar.com/odds/reference/oc-player-props-overview)

**Value-bet scanners**
- RebelBetting's official FAQ lists supported markets as 2-way, 1X2, Asian handicap, European handicap, over/under plus middles and cross markets; no player props, shots or cards. About 120 bookmakers including Pinnacle, Betfair and Smarkets as sharp references ([SS], direct from official pages) — [RebelBetting supported markets](https://www.rebelbetting.com/faq/supported-markets); [bookmakers](https://www.rebelbetting.com/bookmakers)
- A third-party review says RebelBetting's "player props and exotic markets are limited" ([SS], weak) — [prorakeback review](https://prorakeback.com/reviews/rebelbetting)
- User reviews (anecdotal, unverified): one says the software "appears to just look for value against Pinnacle without any adjustment"; one Trademate user says "all soft bookies limited me after using Trademate Core"; a 2023 reviewer cites €199 a month for RebelBetting Pro ([SS], weak) — [Trustpilot RebelBetting](https://ca.trustpilot.com/review/rebelbetting.com); [Trustpilot Trademate](https://www.trustpilot.com/review/tradematesports.com)
- FootyMetrics: a player-props research platform with a props finder filtering by position, stat, odds and fixture and trend flags; no evidence it computes fair odds ([SS], weak) — [alternativeto listing](https://alternativeto.net/software/footymetrics/about)

**Screens and terms**
- Oddschecker: its own UK terms were not retrieved. A competitor's blog says scraping Oddschecker "violates its terms of service" and that the site uses anti-bot protection ([SS], weak) — [OddsPapi blog](https://oddspapi.io/blog/?p=3065)

### Inferences
- Because no sharp book prices football player shots, fouls or tackles, a "value scanner" for those markets can only compare soft books with each other, which is what StatsHub's outlier screen already does. A scanner cannot add a sharp anchor that does not exist.
- The realistic gain from a second odds feed is freshness and coverage of the three target books, not sharpness. On the fixture checked, StatsHub's Sky Bet prices were up to a day old and Bet365's player-market feed was flagged as last refreshed two days earlier while individual Bet365 prices showed ages of 3 minutes; a feed with per-price timestamps for Bet365, Sky Bet and Paddy Power would shorten the method's manual "nowOnScreen" check. Whether UK Odds API delivers that is untested.
- The Odds API is useful here for one thing only: timestamped Pinnacle and exchange prices on corner totals and goal lines, plus paid historical snapshots, at $30 a month. It is not a source of UK player-prop prices.

### Gaps
- OddsJam, Unabated, Betstamp, Pikkit, Bet Hero, Oddspedia, Oddsportal, BetBurger: no usable information retrieved (search returned nothing relevant before the budget ran out). Their UK-book and football-prop coverage, prices and API terms are unknown from this session.
- No independent review with verified results (Smart Betting Club, Buchdahl or similar) of any value scanner on UK football player props was found.
- UK Odds API: coverage of Paddy Power props, update frequency, timestamps, terms of use and whether its collection method is licensed by the bookmakers are all unverified.
- Terms of use of every odds vendor above (resale, automated use, personal-use limits) were not read.
- Whether Bet365, Sky Bet or Paddy Power prohibit automated reading of their own sites was not checked this session (expected to be covered by the bookmaker-mechanics notes).

## 3. Stats sources richer than Opta-style counts

### Takeaway
FBref stopped being an advanced-stats source on 20 January 2026 and now serves only basic tables; the free sources that still add something to StatsHub are Understat (shot-level data with situation and body part for the top five leagues), football-data.co.uk (team shots, corners, fouls, cards and referee per match for 25+ leagues) and the FPL Core Insights CSVs (per-player per-match shots, SoT, tackles, fouls and fouls won for Premier League clubs). Paid APIs start at about €29 a month (Sportmonks) but nothing found shows they hold stats StatsHub lacks.

### Cited Findings
**FBref**
- Sports Reference removed its provider's advanced data from FBref and Stathead on 20 January 2026 after the provider terminated access and required deletion; it said any advanced data it presents in future "will be on a dramatically smaller scale". Still served: Standard, Goalkeeping, Shooting (goals, shots, shots on target), Playing Time and Miscellaneous (cards, fouls committed and drawn, offsides, crosses, interceptions, tackles won). No longer served: passing, pass types, goal and shot creation, defensive actions, possession, advanced goalkeeping and all xG columns (direct, [FT], curated doc citing the Sports Reference blog post, repo last updated 1 Dec 2026) — [football-docs: FBref](https://github.com/withqwerty/football-docs/blob/main/docs/free-sources/fbref.md)
- Trade press named the provider as Opta/Stats Perform and reported the dispute as an agreement violation; one report speculated about AI scraping ([SS]) — [Awful Announcing](https://awfulannouncing.com/soccer/sports-reference-pulls-advanced-data-agreement-violation-dispute.html)
- The main scraper library dropped the removed tables: soccerdata 2026.43.0 (released 19 Oct 2026) offers FBref player match stats as `summary` and `keepers` only, team match stats as `schedule`, `shooting`, `keeper`, `misc`; FBref needs a Chrome browser and a 7-second rate limit (direct, [FT]) — [football-docs: soccerdata data sources](https://github.com/withqwerty/football-docs/blob/main/docs/soccerdata/data-sources.md); [PyPI soccerdata](https://pypi.org/project/soccerdata/)
- The R package worldfootballR (FBref, Transfermarkt, Understat) is archived and "will no longer be maintained" (direct, [FT]) — [worldfootballR README](https://github.com/JaseZiv/worldfootballR)

**Understat (free)**
- Every shot in the Premier League, La Liga, Bundesliga, Serie A, Ligue 1 (and Russian Premier League) from 2014/15: minute, coordinates, xG, result (Goal, SavedShot, MissedShots, BlockedShot, ShotOnPost), situation (OpenPlay, FromCorner, SetPiece, DirectFreekick, Penalty), shot type (RightFoot, LeftFoot, Head), last action. Per-match player rows give minutes, shots, xG, xA. Access by web scrape or the soccerdata reader (HTTP JSON) (direct, [FT]) — [football-docs: Understat](https://github.com/withqwerty/football-docs/blob/main/docs/free-sources/understat.md)
- Understat's shot counts matched ESPN's player by player in 99.8% of 617 player-matches (mean difference −0.002 shots; no "1+ shots" bet would settle differently) (direct, [FT], one developer's check, Oct 2026) — [Soccer_Stats docs/edge.md](https://github.com/phat-d0/Soccer_Stats/blob/claude/soccer-stats-scaffold/docs/edge.md)
- Commercial-use terms for Understat are listed as "Unclear" (direct, [FT]) — [football-docs: free sources overview](https://github.com/withqwerty/football-docs/blob/main/docs/free-sources/overview.md)

**football-data.co.uk (free CSV)**
- Per match for 25+ leagues and 20+ seasons: home/away shots, shots on target, corners, fouls committed, yellow and red cards, booking points, referee, plus 1X2, over/under 2.5 and Asian handicap odds including Pinnacle and closing columns. No corner or card odds columns appear in the column key. Odds are collected Friday afternoons for weekend games and Tuesday afternoons for midweek games. English and Scottish yellow counts exclude the first yellow when a second yellow becomes a red (direct, [FT], column key archived 15 Nov 2026) — [football-docs: football-data columns](https://github.com/withqwerty/football-docs/blob/main/docs/free-sources/football-data-columns.md); [overview](https://github.com/withqwerty/football-docs/blob/main/docs/free-sources/overview.md)

**Fantasy Premier League API and derived datasets (free)**
- FPL's JSON endpoints answered without key or login on 30 Nov 2026. Player fields include minutes, starts, expected goals and assists, tackles, recoveries, defensive contribution, `chance_of_playing_next_round` and news; there is a `/api/team/set-piece-notes/` endpoint. No shots or fouls fields are documented. The Premier League's terms bar commercial use and building a database beyond "reasonable private and personal use"; FPL publishes no API reference and fields change between seasons (direct, [FT]) — [football-docs: FPL API access](https://github.com/withqwerty/football-docs/blob/main/docs/fantasy-premier-league/api-access.md); [players](https://github.com/withqwerty/football-docs/blob/main/docs/fantasy-premier-league/players.md)
- FPL Core Insights (olbauday/FPL-Elo-Insights): free CSVs refreshed twice daily (07:30 and 17:30 UTC), seasons 2024-25 to 2026-27. `playermatchstats` has, per player per match: minutes played, start and finish minute, total shots, shots on target, xG, xGOT, touches in opposition box, tackles, tackles won, was fouled, fouls committed, offsides, duels. Covers Premier League clubs' league, domestic cup and European matches; described by its author as "manually curated match stats (Opta-like)". Last commit 8 Dec 2026 (direct, [FT]) — [FPL-Elo-Insights README](https://github.com/olbauday/FPL-Elo-Insights)
- The older vaastav FPL dataset stopped weekly updates after 2024-25 and now updates three times a season (direct, [FT]) — [vaastav/Fantasy-Premier-League](https://github.com/vaastav/Fantasy-Premier-League)

**Scrape-only sites and their limits**
- WhoScored: Opta-derived event stream (passes, shots, tackles with coordinates) and a missing-players table; needs a headed Chrome browser, strict rate limiting, Incapsula protection (direct, [FT]) — [football-docs: soccerdata overview](https://github.com/withqwerty/football-docs/blob/main/docs/soccerdata/overview.md); [data sources](https://github.com/withqwerty/football-docs/blob/main/docs/soccerdata/data-sources.md)
- Sofascore: the soccerdata reader exposes only leagues, seasons, table and schedule, not player match stats (direct, [FT]) — [football-docs: soccerdata data sources](https://github.com/withqwerty/football-docs/blob/main/docs/soccerdata/data-sources.md). Sofascore's help centre says its data use is governed by partner agreements ([SS]) — [Sofascore help: sports data API availability](https://sofascore.helpscoutdocs.com/article/129-sports-data-api-availability)
- FotMob: terms (dated September 2023) forbid using displayed data for scraping, reproduction or commercial purposes without written consent ([SS], direct from the terms file) — [FotMob terms](https://www.fotmob.com/tos.txt). FotMob does not name its statistics supplier (direct, [FT]) — [football-docs: FotMob provenance](https://github.com/withqwerty/football-docs/blob/main/docs/fotmob/data-provenance.md)
- Opta Analyst (theanalyst.com): its front end calls a Stats Perform feed with a static key; per-match endpoints return team and player stats, lineups, full event stream, per-shot xG and average positions. This is an unofficial access path with no SLA, the key can be rotated, and "data redistribution likely prohibited under Stats Perform terms" (direct, [FT]) — [football-docs: Opta API access](https://github.com/withqwerty/football-docs/blob/main/docs/opta/api-access.md)
- Transfermarkt: injuries, squads, market values; "explicitly prohibits automated scraping in their ToS" (direct, [FT]) — [football-docs: free sources overview](https://github.com/withqwerty/football-docs/blob/main/docs/free-sources/overview.md)
- ClubElo: CSV API moved behind authentication in September 2026 with registration closed; pages sit behind a Cloudflare challenge (direct, [FT]) — [football-docs: free sources overview](https://github.com/withqwerty/football-docs/blob/main/docs/free-sources/overview.md)

**Paid APIs**
- API-Football (API-SPORTS): direct plans Free 100 requests a day, Pro 7,500, Ultra 75,000, Mega 150,000 (checked 15 Oct 2026). Free is season-restricted: a 2026-season query returned zero results with a plan error. `/fixtures/players` gives per-player match statistics (minutes, position, rating, goals, passes, cards documented) and lineups carry positions (direct, [FT]) — [football-docs: API-Football access](https://github.com/withqwerty/football-docs/blob/main/docs/api-football/api-access.md); [data model](https://github.com/withqwerty/football-docs/blob/main/docs/api-football/data-model.md). A competitor quotes paid plans "from ~$19/month" ([SS], weak) — [Sportmonks comparison](https://www.sportmonks.com/football-api/alternatives/api-football/)
- Sportmonks: free plan covers the Danish Superliga and Scottish Premiership only; Starter €29 a month (any 5 leagues), Growth €99 (30 leagues), Pro €249 (120 leagues); xG and odds are add-ons; history older than three seasons is a one-time add-on; 14-day trial (direct, [FT], curated doc) — [football-docs: Sportmonks access](https://github.com/withqwerty/football-docs/blob/main/docs/sportmonks/api-access.md); contradicted by a search summary of the vendor's plans page showing Advanced €69 and All-In €129 ([SS]) — [Sportmonks plans](https://www.sportmonks.com/football-api/plans-pricing). The vendor lists expected lineups and referee stats among features ([SS]) — [Sportmonks football API](https://www.sportmonks.com/football-api/)
- StatsBomb (Hudl) open data: full event data for selected competitions only (World Cups, Euros, La Liga 2004/05–2020/21, select Premier League seasons); licence bars commercial exploitation and redistribution (direct, [FT]) — [football-docs: free sources overview](https://github.com/withqwerty/football-docs/blob/main/docs/free-sources/overview.md); [StatsBomb open-data README](https://github.com/statsbomb/open-data)
- Wyscout (Hudl): paid licence only, no free tier (direct, [FT]) — [football-docs: Wyscout access](https://github.com/withqwerty/football-docs/blob/main/docs/wyscout/api-access.md)
- SkillCorner: commercial tracking provider; the only free data is 10 A-League 2024/25 matches (direct, [FT]) — [SkillCorner opendata](https://github.com/SkillCorner/opendata)

### Inferences
- Understat's `situation` (FromCorner, SetPiece) and `shotType` (Head) per shot give the method's step 4 mechanism check a direct measure of set-piece and headed shots, replacing the StatsHub "headers" field the method itself labels Beta. Coverage is the top five leagues only.
- Understat's shot results allow a shots-on-target count (Goal plus SavedShot) and keep BlockedShot separate, matching the settlement rule the method records (blocked shots count as shots, not on target). Whether Understat's on-target classification matches Opta's at the margin was not tested; only total shots were compared.
- football-data.co.uk gives a free, long, machine-readable history of team corners, fouls, cards and referee per match. That is enough to measure the method's assumed venue factor (home 1.08 / away 0.92) and its shrinkage constants on team props without spending StatsHub calls.
- FPL Core Insights is the only free source found with per-player per-match fouls and fouls won, and it includes sub on/off minutes. It is limited to Premier League clubs and its provenance and licence are informal.
- Nothing found shows a paid stats API holding player-prop-relevant fields that StatsHub lacks. Tracking and event vendors (SkillCorner, Wyscout, StatsBomb, Opta) are club-priced and outside a sub-£10-stake use case.

### Gaps
- Whether FBref's per-player match logs still show shots, shots on target, fouls and tackles after January 2026 was not confirmed by opening the site; the curated doc lists the surviving table categories, not match-log columns.
- API-Football per-player match fields for shots, fouls drawn/committed and tackles are not in the curated field list read here; the provider's own documentation and price page were not opened. API-Football prices in 2026 are unconfirmed.
- Sportmonks prices conflict between sources; neither was verified on the vendor page.
- Sofascore and WhoScored terms of use were not read. FotMob's terms were seen as a search summary only.
- Which leagues each source covers below the top five (the user bets "any league") was established only for football-data.co.uk (25+ leagues, team level).

## 4. Lineup and team-news sources versus bookmaker reaction time

### Takeaway
The only accuracy comparison found is from the 2020/21 season: Fantasy Football Scout averaged 1.63 wrong players per predicted Premier League XI, ahead of Guardian Sport, Fantasy Football Pundits and RotoWire. Nothing was found on how fast bookmakers reprice props after team news, on leak timing, or on official release times by league.

### Cited Findings
- Fantasy Football Line-up Prediction tool (Andrew West), reported January 2021: errors per predicted line-up were Fantasy Football Scout 1.63 (263 line-ups), Guardian Sport 1.79 (256), Fantasy Football Pundits 1.82 (106), RotoWire 2.02 (244) ([SS], press-release style article, five seasons old) — [European Gaming, Jan 2021](https://europeangaming.eu/portal/latest-news/2021/01/08/84395/the-best-place-to-get-fpl-line-ups-predictions-a-new-tool-to-compare-the-rivals/)
- RotoWire publishes Premier League predicted line-ups each gameweek ([SS]) — [RotoWire predicted lineups](https://www.rotowire.com/soccer/article/premier-league-predicted-lineups-for-gameweek-27-80032)
- Machine-readable availability signals: the FPL API exposes `chance_of_playing_next_round`, `chance_of_playing_this_round` and a news field per Premier League player, free and without a key (direct, [FT]) — [football-docs: FPL players](https://github.com/withqwerty/football-docs/blob/main/docs/fantasy-premier-league/players.md)
- WhoScored exposes a missing-players table (injured and suspended, with reason and status) through the soccerdata reader (direct, [FT]) — [football-docs: soccerdata data sources](https://github.com/withqwerty/football-docs/blob/main/docs/soccerdata/data-sources.md)
- Sportmonks advertises "expected lineups" in its API ([SS], vendor) — [Sportmonks football API](https://www.sportmonks.com/football-api/)
- StatsHub on a matchday morning (8 Dec 2026, ~08:40 UTC): of 12 Champions League fixtures over two days, 7 had predicted line-ups, none confirmed, and 5 of that evening's 9 games had no predicted line-up yet (direct, [FT]) — [StatsHub fixtures 8 Dec 2026](https://www.statshub.com/?date=2026-12-08)

### Inferences
- StatsHub's predicted line-ups are not complete on the morning of a match (5 of 9 same-day games had none). A second predicted-XI source would fill gaps for the day-before scan, but the only ranked comparison is too old and too Premier League-specific to pick one with confidence.
- The FPL API's availability percentages are the only free, structured, first-party-adjacent team-news feed found; it covers the Premier League only.

### Gaps
- Official team-sheet release times by league in 2026/27 (Premier League, EFL, La Liga, Bundesliga, Serie A, Ligue 1, UEFA competitions): no source retrieved. Unverified background knowledge (not sourced here): the Premier League moved team-sheet publication to 75 minutes before kick-off from 2023/24 and most other major leagues publish about an hour before.
- Early-leak timing (journalists, club-adjacent accounts) and how quickly Bet365, Sky Bet and Paddy Power suspend or reprice player props after confirmed XIs: nothing found.
- Current accuracy of Sofascore, WhoScored, Fantasy Football Scout, RotoWire or StatsHub predicted XIs: no 2025–2026 comparison found.

## 5. Referee data sources

### Takeaway
football-data.co.uk's free CSVs carry the referee name alongside each match's fouls, yellow and red cards and booking points, which allows a self-built per-referee history by league; no dedicated referee-statistics site or API was verified this session beyond a vendor's claim (Sportmonks) to include referee stats.

### Cited Findings
- football-data.co.uk match files include `Referee`, `HF`/`AF` (fouls committed), `HY`/`AY`, `HR`/`AR` and `HBP`/`ABP` (booking points, 10 per yellow, 25 per red), "where available" by league and season; where fouls are unavailable (France second tier, Belgium, Greece) free kicks conceded are given instead and include offsides (direct, [FT]) — [football-docs: football-data columns](https://github.com/withqwerty/football-docs/blob/main/docs/free-sources/football-data-columns.md)
- Counting rule that affects card props: English and Scottish yellow-card figures exclude the first yellow when a second yellow becomes a red, while European games count it as a yellow plus a red (direct, [FT]) — [football-docs: football-data columns](https://github.com/withqwerty/football-docs/blob/main/docs/free-sources/football-data-columns.md)
- Sportmonks lists "coach & referee stats" among API features ([SS], vendor) — [Sportmonks football API](https://www.sportmonks.com/football-api/)
- StatsHub itself: card lines usually load about 48 hours before kick-off, and its referee page shows each referee's next-game card odds from one bookmaker (direct, [FT], connector explanation) — [StatsHub](https://www.statshub.com/?date=2026-12-08)

### Inferences
- A per-referee fouls and cards table by league can be rebuilt for free from football-data.co.uk and used to check StatsHub's `getReferee` figures and to estimate referee effects with shrinkage over several seasons rather than the last 10 games.
- The yellow-card counting difference between English data and European data is a settlement-alignment trap for card props: a model trained on football-data's English yellows undercounts relative to books that settle two yellows as two cards.

### Gaps
- Which leagues' files actually carry the `Referee` column in 2026/27 was not checked file by file (the key says "where available").
- Transfermarkt, WhoScored, Soccerbase or other referee pages, and any per-referee fouls-per-tackle data: not researched (search budget exhausted).
- No source found on how well referee history predicts fouls or cards out of sample.

## 6. Public projection sources as an independent second model

### Takeaway
No public projection source with a published accuracy record for football player props was found. The one documented test located is an open-source project whose own shots model, scored walk-forward against FanDuel's over prices, found no slice of lines close to fair.

### Cited Findings
- Statz (statz.ai) publishes player-prop projections for shots, shots on target and fouls per fixture and says it strips the bookmaker margin to compare like for like; pages dated October 2026; no track record seen ([SS], vendor) — [Statz player props](https://statz.ai/projections/player-props)
- scoutingstats.ai lists a player-props analyst tool ([SS], listing only) — [ScoutingStats](https://scoutingstats.ai/player-props)
- Oddschecker runs a tipster column ("EV Eagle") on shots, SoT, tackles and fouls; these are picks, not a model output ([SS], weak) — [Oddschecker EV Eagle](https://www.oddschecker.com/author/ev-eagle)
- Open-source evidence on a shots model against book prices: "No slice of FanDuel's player lines is close to fair. Of 87 slices, the best is heavy favourites at the close (odds ≤ 1.25): −13.8% ROI. It got worse in the holdout season (−16.6%)"; the author attributes FanDuel's roughly 10-point gap to margin, not data mismatch (direct, [FT], one developer, US book, Premier League, Oct 2026) — [Soccer_Stats docs/edge.md](https://github.com/phat-d0/Soccer_Stats/blob/claude/soccer-stats-scaffold/docs/edge.md)
- The same project documents a goalscorer model design usable as a template for a second model: negative binomial counts with mean = minutes/90 × exp(factors), factors including shrunk xG and shots per 90, team expected goals from a match model, opponent shots conceded, venue, start probability; walk-forward weekly refits with a locked holdout season (direct, [FT]) — [Soccer_Stats docs/player_props.md](https://github.com/phat-d0/Soccer_Stats/blob/claude/soccer-stats-scaffold/docs/player_props.md)
- The FPL API carries per-player expected goals and assists per 90 and availability percentages for the Premier League (direct, [FT]) — [football-docs: FPL players](https://github.com/withqwerty/football-docs/blob/main/docs/fantasy-premier-league/players.md)

### Inferences
- Since StatsHub's own models also publish no track record (per the current method), there is no pre-validated second model to buy. An independent second opinion has to be built (for example from Understat shots and minutes) and scored forward, or a projection site logged alongside the method's own probability and judged on log loss after a few hundred rows.
- The −13.8% best-slice result is against FanDuel, whose EPL shot overs appear to carry a margin near 10 points; it says nothing direct about Bet365, which the current method notes prices short overs longer than other UK books.

### Gaps
- Fantasy projection and expected-minutes models (FPL Review, Fantasy Football Hub, Fantasy Football Fix, RotoWire): no information retrieved on what they project, price, API access or accuracy.
- No published accuracy assessment of any football prop projection site was found.

## 7. Open-source code and datasets for prop modelling and backtesting

### Takeaway
No free dataset of historical football player-prop prices was found; historical prop prices exist only as paid snapshots (The Odds API, mostly FanDuel and other non-UK books) or must be logged forward. Outcome data for backtesting model probabilities is freely available (Understat, football-data.co.uk, FPL Core Insights), and Betfair's free Basic historic files could supply exchange corner and card prices back to 2016 if those markets are present.

### Cited Findings
- A dataset guide: free datasets "mostly give you results without prices; football-data.co.uk is the notable exception"; "player prop history ... lives with commercial providers" ([SS]) — [sportsapis.dev free sports datasets](https://sportsapis.dev/free-sports-datasets)
- The Odds API historical event odds do hold past prop prices: one developer cached FanDuel EPL player-shot lines for 44 matches in 2023/24, 355 in 2024/25 and 342 in 2025/26; a season of close-only snapshots for two prop markets costs about 7,600 credits (380 calls × 20 credits) (direct, [FT]) — [Soccer_Stats docs/player_props.md](https://github.com/phat-d0/Soccer_Stats/blob/claude/soccer-stats-scaffold/docs/player_props.md)
- phat-d0/Soccer_Stats: public repository with a Premier League match model, player shots and goalscorer models, an Odds API probe with credit caps, walk-forward evaluation and CLV against Pinnacle's fair close; last commit 3 Dec 2026 (direct, [FT]) — [Soccer_Stats repository](https://github.com/phat-d0/Soccer_Stats)
- Its finding on main markets, relevant to how much weight a model should get against a sharp price: on 3,142 matches no free signal earned blend weight beside Pinnacle's early price; the model's own picks lost 2–4% CLV; a random bet at Pinnacle's early price has CLV of about minus its margin (direct, [FT], one developer) — [Soccer_Stats docs/edge.md](https://github.com/phat-d0/Soccer_Stats/blob/claude/soccer-stats-scaffold/docs/edge.md)
- soccerdata (Python, Apache-2.0, v2026.43.0 on 19 Oct 2026): scrapers for FBref, Understat, WhoScored, ESPN, Sofascore, SoFIFA, football-data.co.uk returning DataFrames; carries a notice to comply with each site's terms and warns that site changes break it (direct, [FT]) — [soccerdata README](https://github.com/probberechts/soccerdata); [PyPI](https://pypi.org/project/soccerdata/)
- ESPN's public API via soccerdata returns line-ups with position, substitution times and per-player stats, plus team box-score stats per match (direct, [FT]) — [football-docs: soccerdata data sources](https://github.com/withqwerty/football-docs/blob/main/docs/soccerdata/data-sources.md)
- penaltyblog (Python, v1.13.2 on 23 Nov 2026): scrapers (Understat, Club Elo, FPL), goal models, ratings and functions to remove bookmaker overround (direct, [FT]) — [penaltyblog README](https://github.com/martineastwood/penaltyblog); [PyPI](https://pypi.org/project/penaltyblog/)
- sports-betting (georgedouzas, last commit 15 Nov 2026): dataloaders built from a statistics source and an odds source (football-data.co.uk in the example) and scikit-learn-style bettors for backtesting; usable from Python, a command line or an AI agent (direct, [FT]) — [sports-betting README](https://github.com/georgedouzas/sports-betting)
- ScraperFC (v4.5.0, 8 Apr 2026): scrapers for FBref, Sofascore, Transfermarkt, Understat, Capology, ClubELO (direct, [FT]) — [ScraperFC README](https://github.com/oseymour/ScraperFC)
- betfairlightweight (v2.24.0, 4 Sep 2026) is the maintained Python client for the Betfair API (direct, [FT], PyPI metadata) — [PyPI betfairlightweight](https://pypi.org/project/betfairlightweight/)
- Betfair historic data: all Exchange markets since 2016 including soccer, free Basic tier at 1-minute last traded price (direct, [FT]) — [Betfair Data Scientists: data sources](https://github.com/betfair-datascientists/betfair-datascientists.github.io/blob/master/src/modelling/dataSources.md)
- TheStatsAPI sells stored football odds with opening and last-seen values at match level, not player props ([SS]) — [TheStatsAPI historical odds](https://www.thestatsapi.com/odds-api/historical-football-odds)

### Inferences
- The method's model probabilities for shots and SoT can be backtested for calibration without any prices: Understat gives outcomes and minutes for the top five leagues since 2014/15, and FPL Core Insights adds fouls, fouls won and tackles for Premier League clubs since 2024-25. That tests the shrinkage constants, dispersion and minutes assumptions before any money is staked.
- Calibration against outcomes does not tell the user whether the price beats the book. Historical UK-book prop prices were not found anywhere, so the method's forward `calibrate` log remains the only route to measuring Bet365, Sky Bet and Paddy Power margins.
- For team props, football-data.co.uk outcomes plus Betfair's free historic exchange files (if corner and card markets are in them) would allow a backtest of corner and card totals against a low-margin price, which the user may value more than a soft-book close.

### Gaps
- Whether Betfair's historic files contain football corner and card markets with enough trades to be useful, and for which leagues, was not checked (the site could not be opened).
- No open-source repository specifically for football fouls, tackles or cards prop modelling was identified by me this session; GitHub search was not available and the web-search budget ran out.
- Kaggle or other hosted datasets of UK-book football prop odds: none found, and the search could not be repeated.
- Licence terms for commercial or betting use of Understat, ESPN's public API and FPL Core Insights are unclear or informal.
