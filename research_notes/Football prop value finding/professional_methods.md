# Professional methods for finding and sizing value bets against soft bookmakers (football props focus), as of December 2026

**Read this first (limits of these notes).** In this session every direct page fetch was blocked by the network policy (football-data.co.uk, arxiv.org, establishtherun.com, cran.r-project.org all refused), and the web-search allowance ran out before the last five queries. So **no source below was read in full**: every cited finding rests on search-result snippets or abstracts. Each finding carries three tags:
- READ: `snippet` (search-result extract or abstract only) or `title only` (the page exists and its title/description was seen, content not seen).
- TYPE: `evidence` (data or a test), `pro opinion` (a named professional's view), `weak` (affiliate, vendor or unnamed author), or `inference` (mine; these sit under Inferences).
- US: marks material from US sports props that is transferred to football, not football-specific.

Football-specific material from named professionals on shots/fouls/tackles/cards props was **not found**; that is a gap, not evidence of absence. Numbers in "Inferences" marked "computed" were calculated in this session, not taken from a source.

Current method under assessment (from the statshub-value-finder skill): one-sided market p = (1 / second-best fresh price) x (1 - 7%); final p = 0.4 market + 0.6 model; edge 5% two-way, 8-10% one-sided or odds > 3.0; edge must clear the threshold at shrinkage k = 0, 5 and 10; a best price 10%+ above second-best is treated as suspect.

---

## 1. Top-down betting: what reference do professionals use, especially for props?

### Takeaway
Top-down means trusting a sharp reference price (Pinnacle, or a blend of market-making books), removing its margin, and betting soft books that are longer than that fair price; it is well evidenced for football match odds (about 3-4% yield at a 2% threshold in Buchdahl's work). For props the professionals' own sources say sharp references are thin, so they fall back on a consensus of several books quoting the same line, or on their own projections.

### Cited Findings
- Buchdahl's "Wisdom of the Crowd" method treats Pinnacle's margin-removed price as the true price and bets other bookmakers when their price is at least 2% above it. — [football-data.co.uk bets page](https://football-data.co.uk/wisdom_of_crowd_bets); [original article](https://football-data.co.uk/blog/wisdom_of_the_crowd.php). Joseph Buchdahl; 2015 onwards. READ: snippet. TYPE: evidence (method description). Football 1X2.
- Backtest: betting every price longer than Pinnacle's fair price gave a 3.4% yield on 22,281 bets. The search summary warns this is a historical backtest and does not prove the price was obtainable. — [football-data.co.uk blog](https://football-data.co.uk/blog/wisdom_of_the_crowd.php). Buchdahl; 2015. READ: snippet. TYPE: evidence.
- Buchdahl later reports 3.7% profit over about 18,000 live suggestions since 2015 (his own claim, not independently audited). — [Pinnacle Odds Dropper article](https://www.pinnacleoddsdropper.com/blog/joseph-buchdahl's-betting-strategy). Buchdahl; date not captured. READ: snippet. TYPE: pro opinion / self-reported evidence.
- The weekly Wisdom of the Crowd selections stopped from the 2025/26 season because Pinnacle ended its free odds feed. — [football-data.co.uk bets page](https://football-data.co.uk/wisdom_of_crowd_bets). READ: snippet. TYPE: evidence.
- Kaunitz, Zhong and Kreiner used no sharp book at all: the reference was the average odds across bookmakers, and they bet a bookmaker whose price sat far enough above that average. Data: 479,440 football matches, 32 bookmakers, 818 leagues, ten years to 2015. Simulated return 3.5% against -3.32% for random bets; paper trading 5.5% on 407 bets; live betting reported by the press as 256 bets of $50, 47.2% winners, $957.50 profit, "8.5% return" (these press figures do not reconcile: $957.50 on $12,800 staked is 7.5%, so check the paper before quoting). Bookmakers then limited the accounts, some to stakes as small as $1.25. — [arXiv 1710.02824](https://arxiv.org/abs/1710.02824); [MIT Technology Review](https://www.technologyreview.com/2017/10/19/67760/the-secret-betting-strategy-that-beats-online-bookmakers/). Kaunitz, Zhong, Kreiner; Oct 2017. READ: snippet (abstract plus press coverage). TYPE: evidence. The exact distance-from-mean threshold was not recovered.
- The Unabated Line is a no-margin consensus built from several market-making books (named: Bookmaker, Circa, 3et, and a feed approximating Pinnacle), weighted per sport by which books reach the closing line fastest; weights are proprietary. Unabated's stated view: "de-vigging one market maker line does not a sharp consensus make". — [What Is The Unabated Line?](https://unabated.com/post/what-is-the-unabated-line); [tool page](https://unabated.com/tools/core/unabated-line). Unabated (Captain Jack Andrews / Rufus Peabody's firm); date not captured. READ: snippet. TYPE: pro opinion (and vendor description). US.
- For props, Unabated says there are "very few market-making books" and "very few market signals". — [Getting Precise About Closing Line Value](https://unabated.com/post/getting-precise-about-closing-line-value); [video](https://unabated.com/content/videos/you-re-using-closing-line-value-wrong). Unabated; date not captured. READ: snippet. TYPE: pro opinion. US.
- An Establish The Run article states that the top-down method (one sharp book as benchmark) "isn't really possible with props"; a second ETR extract says that finding a handful of books at the same number and price, then betting the book that differs, is a popular approach among serious prop bettors. — [ETR props ecosystem](https://establishtherun.com/understanding-the-current-ecosystem-of-nfl-player-props/); [ETR, Miller: Why Prop Betting Is Profitable](https://establishtherun.com/miller-why-prop-betting-is-profitable/). Author of the first not confirmed (Ed Miller wrote the second); about Sept 2023. READ: snippet; which sentence came from which ETR page is not certain. TYPE: pro opinion. US.
- Same ETR piece: many books take prop lines from the same supplier ("many prominent offshores also use an identical tool"), and a book with higher prop limits gets to efficient prices faster even when it starts from the same supplied numbers. — [ETR props ecosystem](https://establishtherun.com/understanding-the-current-ecosystem-of-nfl-player-props/). READ: snippet. TYPE: pro opinion. US.
- Unabated publishes "market-based prop projections" (a projection backed out of market prices) alongside a simulator that turns a mean projection into fair prices for every line. — [Introducing Market-Based Prop Projections](https://unabated.com/articles/introducing-market-based-prop-projections). READ: title only for the first; snippet for the simulator. TYPE: vendor description. US.
- Spanky (Gadoon Kyrollos) describes his approach as ignoring player and team stats and working from the lines and the differences between them, watching an Asian bookmaker because that market takes sharp money earlier. — [Covers interview](https://www.covers.com/industry/whats-the-difference-between-you-and-a-sharp-step-inside-the-mind-of-a-professional-bettor); [The Ringer, June 2019](https://www.theringer.com/2019/06/05/gambling/sports-betting-bettors-sharps-kicked-out-spanky-william-hill-new-jersey). READ: snippet. TYPE: pro opinion. US main markets.
- Pinnacle is said to offer some football player markets (anytime scorer, shots, assists) on top-tier matches, at roughly 4-6% margin; tackles and fouls were not mentioned. — [agentbets.ai guide](https://agentbets.ai/guides/pinnacle-prop-bets/). Unnamed author. READ: snippet. TYPE: weak. Treat as unverified.

### Inferences
- The current anchor (second-best price across 4+ fresh books, minus an assumed margin) is a consensus-outlier method of the Kaunitz type, not a sharp-reference method of the Buchdahl type. That is consistent with what US prop professionals describe doing when no sharp book exists. The weakness is not the idea but the untested 7%.
- The ETR point about shared suppliers matters: if Sky Bet, Paddy Power and several others take lines from one supplier, "4 fresh books agree" may be one opinion counted four times. Books that price independently (the skill already notes that bet365 and a few others form a separate pricing group from Sky Bet, Paddy Power and the rest) are worth more as references than a head-count of books.
- The user bets at three books but can still use every book StatsHub shows as the reference set. The reference and the betting venue are separate choices.
- Arithmetic on the current rules (computed): with final p = 0.4 x 0.93/second-best + 0.6 x model, and the best price equal to the second-best, the model's own edge at that price must be at least 13% to give a 5% blended edge, 18% for 8%, and 21% for 10%. If the best price is 5% above second-best the figures are 10%, 15% and 18%. A market-only pick can never qualify, because it would need a best price 13-18% above second-best, and the skill rejects gaps of 10% or more as suspect. So the top-down half of the method currently produces zero bets by construction; every pick must come from a large model disagreement.

### Gaps
- No named professional source was found describing which reference they use for football shots, fouls, tackles or cards props.
- Whether Pinnacle, Asian books or Betfair Exchange quote usable shots/fouls/tackles prices, and at what limits, is unverified (only a weak affiliate page).
- Buchdahl's results split by soft bookmaker (bet365 and others) were not recovered.

---

## 2. Margin removal: which method, and what to do with one-sided markets?

### Takeaway
Published tests disagree on the best method, but agree that the margin is not spread evenly: longer prices usually carry more of it, and how much depends on how competitive the market is. For a two-way market the choice of method moves the fair probability of a short-priced side by up to about 3 points; for one-sided props no tested professional method was found, only the advice to use other books' prices or an explicit assumed margin.

### Cited Findings
- Štrumbelj (2014, International Journal of Forecasting 30(4), 934-943) is credited by later papers with showing that Shin's method gives the best probability forecasts overall, better than simple normalisation (multiplicative) and regression approaches. — [arXiv 1802.08848 citing it](https://arxiv.org/pdf/1802.08848); [Annals of OR paper](https://link.springer.com/article/10.1007/s10479-022-04722-3); [citation](https://pypi.org/project/shin/0.1.0/). READ: snippet (second-hand descriptions; original abstract not seen). TYPE: evidence.
- Clarke, Kovalchik and Ingram (2017, American Journal of Sports Science 5(6), 45-49) tested the power method on three large bookmaker datasets from three sports: it beat the multiplicative method and matched or beat Shin. — [paper page](https://www.sciencepublishinggroup.com/article/10.11648/j.ajss.20170506.12). READ: snippet (abstract). TYPE: evidence. Not football-only.
- A later football study found Shin gives unbiased probabilities in the English Premier League, but in La Liga both normalisation and Shin still showed a bias towards favourites. — [Annals of Operations Research, 2022](https://link.springer.com/article/10.1007/s10479-022-04722-3). Authors not captured. READ: snippet. TYPE: evidence.
- Goto, Takeishi and Yairi (2026) tested methods on 90,014 football matches and five bookmakers (2012-2024): multiplicative conflicts with the observed favourite-longshot bias; the power method's assumption (no intercept) was rejected for every bookmaker; and all bias-adjusting methods (Shin, power, their own) under-estimated draw probabilities, suggesting the bias is weaker on draws. Their own method beat the existing ones for most bookmakers. — [arXiv 2604.17194](https://arxiv.org/abs/2604.17194). READ: snippet. TYPE: evidence (preprint; authors promoting their own method).
- Contradiction: Martin Eastwood's 2025 test on a football 1X2 dataset found the simple multiplicative method had the lowest ranked probability score (0.19724), with odds-ratio and logarithmic tied a close second. — [pena.lt](https://pena.lt/y/2025/09/14/from-biased-odds-to-fair-probabilities/). Martin Eastwood (author of the penaltyblog package); Sept 2025. READ: snippet. TYPE: evidence (blog test, differences small).
- Buchdahl's own method puts more margin on longer odds: fair odds = n x O / (n - M x O), with n outcomes and overround M; his example turns a quoted 6.25 into fair 7.5 in a three-way book. His updated paper also compares odds-ratio and logarithmic variants. — [BettingIsCool summary](https://trueodds.bettingiscool.com/); [football-data.co.uk blog](https://football-data.co.uk/blog/wisdom_of_the_crowd.php); [updated PDF](https://football-data.co.uk/The_Wisdom_of_the_Crowd_updated.pdf). Buchdahl; 2015 and later. READ: snippet. TYPE: evidence (method); his ranking of the variants was not recovered.
- Hegarty and Whelan: in European football the 1X2 market shows a strong favourite-longshot bias, but the Asian handicap market on the same matches shows none; they reject Shin's insider explanation and attribute the difference to customer base and competition (low margins in Asian handicap). A companion paper argues a monopolistic bookmaker will set odds with this bias and a competitive market will not. — [VoxEU column](https://cepr.org/voxeu/columns/forecasting-soccer-matches-betting-odds-tale-two-markets); [IJF 2025, 41(2), 803-820](https://econpapers.repec.org/RePEc:eee:intfor:v:41:y:2025:i:2:p:803-820); [companion paper](https://mpra.ub.uni-muenchen.de/117243/1/Monopoly.pdf). Hegarty and Whelan; working paper 2023, journal 2025. READ: snippet. TYPE: evidence.
- The R package "implied" documents the standard set (basic/multiplicative, Shin, power, additive, odds-ratio, and others) and warns that probabilities remain biased after margin removal because of the favourite-longshot bias. — [implied vignette](https://rdrr.io/cran/implied/f/vignettes/introduction.Rmd). Jonas Lindstrøm. READ: snippet. TYPE: evidence (documentation).
- One-sided markets: the only explicit guidance found says a single price cannot be de-vigged; you either assume a total margin (and the answer is very sensitive: +300 becomes fair +359, +451 or +1055 at 5%, 10% or 20% assumed margin) or you use other books' prices for the same selection. — [Copy Cat Bettor help page](https://copycatbettor.com/devig/help); similar advice from other tool vendors. Unnamed authors. READ: snippet. TYPE: weak.
- Unabated's prop simulator takes a mean projection, simulates 10,000 outcomes with a position-level spread, and prices every alternate line from that one distribution. — [Unabated props article](https://unabated.com/post/the-biggest-mistake-youre-making-when-betting-nfl-player-props). READ: snippet. TYPE: vendor description / pro opinion. US.

### Inferences
- Computed comparison for a two-way market quoted 1.25 / 3.60 (7.8% overround): fair probability of the 1.25 side is 74.2% multiplicative, 76.1% additive, 76.1% Shin, 76.1% Buchdahl proportional-to-odds, 76.3% odds-ratio, 77.3% power. At 1.40 / 2.75: 66.3%, 67.5%, 67.5%, 67.5%, 67.7%, 68.3%. For two outcomes Shin, additive and Buchdahl's method give the same answer. The spread between multiplicative and power is about 2-3 points on a short-priced side, which is the same size as the whole edge the method is looking for on 1.15-1.70 legs.
- The skill's choice of the power method for two-way team props is the most aggressive option on the short side (it gives the highest fair probability to the favourite). Given the mixed test results, Shin/additive is the middle-of-the-road choice for two-way markets; the skill's statement "prefer unders when quoted: overs carry most of the margin" is in line with the evidence that margin loads on the longer or more popular side.
- The flat 7% deduction on a single over price treats short and long prices alike. The favourite-longshot evidence, and Hegarty and Whelan's finding that the bias grows where competition is weak (props are low-competition, high-margin markets), both point to a smaller deduction on short-priced overs and a larger one on long-priced overs. A flat 7% therefore probably under-states fair probability on 1.2-1.7 legs and over-states it on 3.0+ singles. This is an inference; only the skill's planned "calibrate" mode can measure it.
- Three practical routes for one-sided props, in order of evidence: (1) where any book quotes both over and under on the same line, de-vig that book and use it as the reference for the others; (2) where a book quotes a ladder (over 0.5, 1.5, 2.5), fit one distribution (the skill's negative binomial) to all rungs at once, which gives an implied mean and an implied margin from that book alone, the same idea as Unabated's "one projection prices every line"; (3) only then fall back to an assumed margin, set per price band from measured results.

### Gaps
- No published test of margin-removal methods on player props or on over-only markets was found.
- Štrumbelj's original abstract, Clarke et al.'s full results and Buchdahl's ranking of his four variants were not read.
- No measured margin for bet365, Sky Bet or Paddy Power shots/fouls/tackles/cards markets was found.

---

## 3. Weighting your own model against the market

### Takeaway
The professional standard is to fit the weights from results rather than choose them: Benter's log-linear combination of model and public probabilities is the reference design, and the market gets more weight the sharper it is. No published weight for soft, low-limit prop markets was found, so 40/60 is neither supported nor contradicted.

### Cited Findings
- Benter's 1994 report describes a logit-based way of combining a fundamental model with the public's implied probabilities; he treats public odds as a sophisticated estimate that a model must rival, and reports significant profit over five years of live use. — [paper PDF](https://www.Gwern.net/doc/statistics/decision/1994-benter.pdf); [abstract](https://ideas.repec.org/h/wsi/wschap/9789812819192_0019.html). William Benter; 1994. READ: snippet (abstract; the equation itself was not seen this session). TYPE: evidence / pro opinion. Horse racing, transferred.
- Hubáček, Šourek and Železný (2019, IJF 35(2)) show profit improves when a model is trained to be less correlated with the bookmaker's implied probabilities, not just more accurate; the 2023 follow-up is titled "Beating the market with a bad predictive model". — [IJF record](https://ideas.repec.org/a/eee/intfor/v35y2019i2p783-796.html); [follow-up](https://arxiv.org/abs/2010.12508v1). READ: snippet. TYPE: evidence. NBA data, transferred.
- Wheatcroft (2020, IJF 36(3)) found shots and corners are better inputs than goals for forecasting over/under 2.5 goals, giving about 0.8% profit per bet over twelve years and roughly 68,672 bets in ten European leagues. — [LSE record](https://eprints.lse.ac.uk/103712/). Edward Wheatcroft; 2020. READ: snippet. TYPE: evidence. Football, but a main market.
- Buchdahl's position for football match odds is effectively 100% weight on the sharp market: Pinnacle's prices are accurate enough to stand in for true probabilities, so the work is removing the margin. — [Pinnacle Odds Dropper article](https://www.pinnacleoddsdropper.com/blog/joseph-buchdahl's-betting-strategy). READ: snippet. TYPE: pro opinion.
- Unabated's "market-based prop projections" exist as a product, which implies their professionals treat the prop market itself as an input worth blending with or checking against a model. — [Unabated](https://unabated.com/articles/introducing-market-based-prop-projections). READ: title only. TYPE: weak inference from a title. US.

### Inferences
- Disagreement to flag: Buchdahl (trust the sharp market entirely) versus originators such as Benter and Peabody (a model adds value when combined with the market). The two are reconciled by market sharpness: full market weight where the reference is sharp (Pinnacle match odds), more model weight where it is not. Football props at soft books sit at the soft end, which argues for meaningful model weight, but only for a model that has been checked against results.
- A linear 0.4/0.6 average of probabilities is not how the published method works; Benter-style blending is done on the log or logit scale with fitted coefficients. The skill already logs raw model p and market p for every pick, so the weights can be fitted by logistic regression of outcomes on logit(model p) and logit(market p) once a few hundred settled rows exist, including candidates that were priced but not bet.
- Hubáček's result suggests the useful part of the model is whatever the market does not already contain (lineup and role changes, set-piece dependence, same-slot-versus-opponent factors). Model components that just re-derive the market's view add little.
- Blending is itself a form of shrinkage. Shrinking the model towards the market and then also demanding a 5-10% edge on the shrunk number and agreement across three shrinkage settings applies the same caution three times.

### Gaps
- Benter's fitted coefficients and formula were not re-read; any numeric weights quoted elsewhere should be checked against the PDF.
- No named professional's statement of a model/market weight for props was found (a Rufus Peabody forum/AMA reply on this was located by title but not retrieved).

---

## 4. Edge thresholds, and whether "must hold under several shrinkage settings" is standard

### Takeaway
Published thresholds are 2% against a sharp reference (Buchdahl), 5% or more with peak profit near 8% for an own model (Data Golf, golf), and about 8% for boosts (media guidance); none of these is combined with a further robustness gate. No professional source was found that requires an edge to survive several shrinkage assumptions, and stacked on the blend it makes the current method far stricter than any published practice.

### Cited Findings
- Buchdahl's threshold is price at least 2% above Pinnacle's fair price. — [football-data.co.uk](https://football-data.co.uk/wisdom_of_crowd_bets). READ: snippet. TYPE: evidence (method).
- Buchdahl's analysis finds more high-value opportunities at longer odds, because the ratio of best market price to Pinnacle's fair price varies more there, and actual returns rise roughly in line with expected returns. — [updated PDF](https://football-data.co.uk/The_Wisdom_of_the_Crowd_updated.pdf). READ: snippet. TYPE: evidence.
- A Pinnacle article on football markets reports that only 6.6% of odds on average hold 10% or more value and 1.8% hold 20% or more, and that pricing errors broadly cancel out on average. — [Pinnacle Betting Resources](https://www.pinnacle.se/betting-resources/en/betting-strategy/how-much-value-is-there-in-soccer-betting-markets/b3d266z5ruaaxjna). Author not confirmed (probably Buchdahl); date not captured. READ: snippet. TYPE: evidence. What the percentages are measured against was not seen.
- Data Golf found that an expected-value threshold of 5% or higher was needed for meaningful profit with their model, with profit peaking at 8%. — [Data Golf, How sharp are bookmakers?](https://datagolf.com/how-sharp-are-bookmakers). Matt and Will Courchene; data from January 2019. READ: snippet. TYPE: evidence. Golf matchups, transferred.
- Action Network's guidance for boosts is to target 8% or more expected value, described as a matter of risk tolerance. — [Action Network](https://actionnetwork.com/education/how-to-calculate-which-odds-boosts-are-actually-worth-betting). READ: snippet. TYPE: weak (media/affiliate). US.
- One review notes there is no agreed threshold and that figures quoted without a source should be distrusted. — [Collatio Media](https://collatiomedia.com/blog/what-is-closing-line-value-clv-betting). READ: snippet. TYPE: weak.
- Baker and McHale (2013) deal with uncertainty in the probability estimate through stake size, not through the entry rule: the stake should be shrunk below Kelly in proportion to the uncertainty. — [Decision Analysis 10(3)](https://pubsonline.informs.org/doi/fpi/10.1287/deca.2013.0271). READ: snippet (abstract). TYPE: evidence.

### Inferences
- The pattern in the sources is: one threshold, sized to how trustworthy the fair price is (2% for a sharp reference, 5-8% for an own model), with remaining doubt handled by staking. Requiring the edge to clear the threshold at k = 0, 5 and 10 is equivalent to using whichever of the three gives the lowest edge, so it is a hidden extra margin of safety whose size varies from bet to bet. It is a reasonable diagnostic to report, but as a gate it over-filters.
- Combined effect (computed in section 1): a 5-10% threshold on the blended probability already equals a 13-21% edge on the raw model. Data Golf's finding that profit peaked around 8% model edge, and Buchdahl's that 10%+ value is rare, both suggest raw model edges of 13-21% that are real will be scarce; many of the candidates that do pass will be model error or missed information. This is the most likely single reason the method finds so few bets.
- Options consistent with professional practice: apply the threshold once, either to the raw model edge with a separate check that the market does not strongly disagree, or to the blended edge at a lower figure (about 3-5%); pick one shrinkage constant per stat from calibration and report the other settings as a note; scale the threshold with odds (Buchdahl's finding that dispersion grows with odds supports a higher bar at longer prices, which the skill already does for odds above 3.0).
- With stakes under £10 the cost of a false positive is small and the value of each settled bet as data is high; a lower entry bar with flat stakes gets to a calibration verdict faster than a strict bar that yields a handful of bets a month.

### Gaps
- No source states a threshold for football props specifically.
- No professional discussion of multi-scenario robustness gates was found, for or against.

---

## 5. Bottom-up (origination) for props: inputs that matter and where soft-book errors come from

### Takeaway
Prop specialists say the edge comes from context that changes a player's opportunity (playing time, role, who else is in the lineup) and from the sheer number of markets books must price, not from recent hit rates; a named professional calls hit-rate-based projection "a false edge". All of the specific testimony found is from US sports; nothing football-specific from a named professional was recovered.

### Cited Findings
- Rob Pizzola: projecting a prop from a player's last 10, 15 or 20 games "creates a false edge"; treating hit rates as probabilities is one of the most common and costly mistakes; the choice of window distorts results; the context inside those games matters more than the outcomes; alternate lines do not fix a flawed process. — [The Hammer / Circles Off video page](https://thehammer.bet/watch/the-biggest-mistake-bettors-make-with-player-props-w-rob-pizzola). Rob Pizzola (professional bettor); date not captured. READ: snippet (video description). TYPE: pro opinion. US.
- Unabated: sportsbook prop lines sit near a player's median outcome, while projections are usually means; for skewed count stats the mean is above the median, so comparing a mean projection with the line pushes bettors towards overs. The fix is to simulate the distribution. — [Unabated](https://unabated.com/post/the-biggest-mistake-youre-making-when-betting-nfl-player-props). Unabated; mid-2026 per search listing. READ: snippet. TYPE: pro opinion. US.
- A professional NBA prop bettor interviewed on Circles Off attributes his results to manual research on usage, playing time and injuries. — [Circles Off episode 143](https://www.betstamp.com/education/circles-off-episode-143-nba-player-prop-betting-specialist). READ: snippet (episode description). TYPE: pro opinion. US.
- An NBA prop bettor describes profiting when a team-mate's absence shifted a player's role, backing overs until books adjusted. — [Juice Reel interview](https://juicereel.beehiiv.com/p/full-interview-with-the-1-nba-props-bettor). Bettor's record not verifiable. READ: snippet. TYPE: weak. US.
- Ed Miller: it is "impossible to price seventeen thousand different props on every single college football game and do it all correct". — [Life is a Gamble podcast, episode 10](https://www.iheart.com/podcast/53-life-is-a-gamble-118177386/episode/life-is-a-gamble-ed-miller-episode-10-125985959). Ed Miller; date not captured. READ: snippet. TYPE: pro opinion. US.
- "Interception" (Miller and Davidow, 2023) lists a dozen angles including mismatches between a book's house rules and its model, data errors, in-play props, and models not updated after rule changes; its argument is that few sportsbook markets are truly liquid, so thinly traded lines are often flawed. It also names the book strategy of maximising the betting menu. — [Unabated review](https://unabated.com/post/interception-book); [angles piece](https://unabated.com/post/betting-angles-from-interception-using-unabated); [excerpt](https://unabated.com/post/interception-excerpt-when-rules-and-models-arent-aligned). READ: snippet (reviews and an excerpt, not the book). TYPE: pro opinion. US.
- Rufus Peabody says he started on props using a Poisson distribution after reading Stanford Wong, and that many game props "weren't priced well". — [Risk Takers podcast episode 137](https://podscan.fm/podcasts/the-risk-takers-podcast/episodes/sports-betting-legend-turned-sports-market-maker-rufus-peabody-joins-ep-137). READ: snippet (transcript extract). TYPE: pro opinion. US.
- Pizzola says he personally avoids props at scale, calling it "a skill issue". — [Scuttlebutt interview](https://daily.scuttlebutt.co/p/rob-pizzola-prediction-market-liquidity). READ: snippet. TYPE: pro opinion.
- A UK podcast episode with Jeevan Jeyaratnam (2025) covers "the mechanics behind player props and the value spots to target" and bet builders. — [Smart Betting Club podcast](https://smartbettingclub.com/the-smart-betting-club-podcast/). READ: title only. TYPE: lead, content not obtained. Football-relevant.

### Inferences
- The skill's structure matches the origination pattern professionals describe: minutes and role first, a mechanism for how the player gets his numbers, opponent adjustment, a count distribution instead of hit rates, simulation for joint prices. Its rule that screens are only a candidate pool is consistent with Pizzola's warning.
- However, the candidate pool itself is selected on high recent hit rates (hitRateFrom 40 or 70, trends windows). Players picked because they have recently run hot are exactly the ones a shrunk model will mark down, so the pool is biased towards candidates that fail the pricing step. Pools built from what professionals name as error sources would have a higher pass rate: role or position changes, new set-piece or penalty duties, a team-mate's absence, a change of opponent style, a referee assignment, and rule/settlement mismatches between books.
- Rule-versus-model mismatch (an "Interception" angle) has a direct football analogue the skill already tracks: non-starter void rules, substitution promotions and Opta definitions differ by book while the quoted price may come from a shared supplier that ignores them. A book whose settlement terms are more generous at the same price is a structural, repeatable source of value.
- The mean-versus-median point transfers to shots and fouls: these counts are right-skewed, so a "he averages 2.4 shots" figure overstates the chance of over 2.5. The skill's negative binomial pricing already handles this; hit-rate screens do not.

### Gaps
- No verified professional account of football shots, shots on target, fouls, tackles or card prop origination was found; the Jeyaratnam episode is the best lead and was not retrieved.
- No source quantified which input (minutes, role, opponent, referee) contributes most in football.

---

## 6. Derivative approach: pricing props from efficient main markets

### Takeaway
Professionals do use main-market moves as a signal for props that have not moved, and academic work shows shots and corners carry information about goals; but no published professional method for deriving football shots, corners or cards prices from match odds and totals was recovered. Evidence that corner markets themselves are mispriced is limited to a student thesis.

### Cited Findings
- Miller and Davidow: when a game's spread or total moves, check whether player props and first-quarter or first-half markets for that game moved too; profit comes from finding where the new information applies to a price that has not moved. — [Las Vegas Review-Journal](https://www.reviewjournal.com/sports/betting/logic-of-sports-betting-authors-offer-some-tips-2052527/). Ed Miller and Matthew Davidow; about 2019-2020. READ: snippet. TYPE: pro opinion. US.
- ETR: props lag main markets; after major news the spread and total are taken down immediately, while other books wait for price discovery at market-making books before re-posting. — [ETR props ecosystem](https://establishtherun.com/understanding-the-current-ecosystem-of-nfl-player-props/). READ: snippet. TYPE: pro opinion. US.
- A paid course names market-making books (Pinnacle, Bookmaker, BetOnline, Circa as of 2025) as the reference for derivative prices. — [Udemy course page](https://www.udemy.com/course/beyond-the-odds/). Author not captured. READ: snippet. TYPE: weak.
- Wheatcroft (2020): ratings built on shots and corners predict over/under 2.5 goals better than ratings built on goals. — [LSE record](https://eprints.lse.ac.uk/103712/). READ: snippet. TYPE: evidence. Football.
- A Lund University master's thesis models total corners with negative binomial regression and reports signs of mispricing and asymmetry in over/under corner odds. — [Lund student papers](https://lup.lub.lu.se/student-papers/search/publication/9127007). READ: snippet. TYPE: evidence (student thesis, treat as weak-to-moderate). Football.
- Winkelmann, Oetting and Deutscher (14 seasons, big five leagues) find main-market biases do not persist over time or across leagues. — [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3672233). READ: snippet. TYPE: evidence. Supports treating football main markets as the efficient anchor.

### Inferences
- The skill's "team anchor" step (expected team shots, corners and cards from match odds, totals and opponent figures, then player share of the team total) is a derivative design in the professional sense. Its weak point is the hand-set conversion (venue factors 1.08/0.92 and the shrink constant are flagged in the skill as assumptions). Fitting the relationship between main-market expectation (win probability, goal total) and team shots/corners/cards on historical matches would replace three assumptions with one measured mapping and remove the need for the k = 0/5/10 test on team means.
- The stale-derivative angle is a cheap candidate source the method does not use: when match odds or the goals line move materially between the day-before scan and the morning (team news, weather, rotation), re-price the team and player props for that match first, because the prop prices are the last to follow.
- Where a book's own team-total line and its player lines disagree (player shot prices summing to far more or less than the team shots line implies), that internal inconsistency is itself a signal, and needs no external reference.

### Gaps
- No professional or peer-reviewed mapping from football match odds/totals to shots, corners, fouls or cards was found.
- No evidence was found on how UK books actually generate player shot and foul prices (supplier feed versus in-house), beyond the US statement that suppliers are shared.

---

## 7. Line shopping across few books and alternate lines; boosts and promotions

### Takeaway
Price differences between books are the entire basis of the two best-evidenced strategies (Buchdahl, Kaunitz), and prop prices differ between books more than main-market prices, so shopping three books plus alternate lines is worthwhile; but no source measured the gain from only two or three books. Boosts can be positive value but professionals warn many are not; the evidence found is thin.

### Cited Findings
- Both Buchdahl's and Kaunitz's results are produced purely by taking the best outlying price against a reference, with no forecasting model. — [football-data.co.uk](https://football-data.co.uk/blog/wisdom_of_the_crowd.php); [arXiv 1710.02824](https://arxiv.org/abs/1710.02824). READ: snippet. TYPE: evidence. Football 1X2.
- SGP and prop pricing differs between operators more than straight spread pricing; one example quoted the same parlay at +369 and +580 at two books. — search summaries of general guides, e.g. [Action Network SGP guide](https://www.actionnetwork.com/education/same-game-parlay-guide). READ: snippet. TYPE: weak. US.
- Pizzola: alternate lines do not rescue a flawed projection process. — [The Hammer](https://thehammer.bet/watch/the-biggest-mistake-bettors-make-with-player-props-w-rob-pizzola). READ: snippet. TYPE: pro opinion. US.
- Boosts: the key question is whether the boosted price is actually above fair; some boosts remain negative value, and some "boosts" are at or below the book's normal price. — [ETR, How to approach odds boosts](https://establishtherun.com/how-to-approach-odds-boosts/) (title only); [How Gambling Works, "The Bogus Boost"](https://howgamblingworks.substack.com/p/sportsbook-con-101-the-bogus-boost) (title only; Isaac Rose-Berman, professional bettor); [Action Network](https://actionnetwork.com/education/how-to-calculate-which-odds-boosts-are-actually-worth-betting) (snippet). TYPE: pro opinion by title / weak. US.
- "Interception" lists arbitrage-style price comparison among its angles but warns it gets accounts limited. — [Unabated review](https://unabated.com/articles/interception-book). READ: snippet. TYPE: pro opinion. US.
- Kaunitz et al. were restricted after a few months of outlier betting. — [MIT Technology Review](https://www.technologyreview.com/2017/10/19/67760/the-secret-betting-strategy-that-beats-online-bookmakers/). READ: snippet. TYPE: evidence.

### Inferences
- With one distribution per player (section 2), every rung of every book's ladder can be priced at once, so "line shopping" becomes choosing the best edge among roughly 3 books x 3-4 lines per player per stat instead of one headline line. This multiplies candidates without loosening any standard, and is probably the cheapest route towards 15+ bets a week.
- The skill notes bet365 prices short overs long and Sky Bet/Paddy Power price them short. That implies the reverse may hold elsewhere on the ladder or on unders; systematic per-book, per-price-band bias (the "calibrate" mode) is the football equivalent of the Buchdahl/Kaunitz outlier signal.
- Boosts and enhanced prices at the three books should be run through the same fair-price step. Because the book chooses the selection, the model's weakest markets may be over-represented; no evidence was found on the hit rate of UK football boosts.
- Restriction risk is lower at under £10 stakes, but Kaunitz's outlier betting ended in limits and "Interception" gives the same warning; consistently taking only outlying prices is the behaviour books profile.

### Gaps
- No measurement of the value added by shopping two or three books versus many.
- No professional or academic evaluation of UK football price boosts, enhanced odds or bet-builder boosts was found.

---

## 8. Staking and variance for small-edge, high-uncertainty bets

### Takeaway
The published guidance is to stake below Kelly when the edge estimate is uncertain; for a bettor capped at under £10 a bet, flat staking is consistent with that and loses little. Variance at prop-level edges is large: 15 bets a week will not prove or disprove a 5% edge within a year from profit alone.

### Cited Findings
- Baker and McHale (2013): the Kelly rule ignores uncertainty in the win probability; the stake should be shrunk, with the shrinkage depending on the size of the uncertainty; shrunken Kelly beat raw Kelly in simulation and on tennis betting data; they give a back-of-envelope correction. A secondary summary says that under their model full Kelly is never optimal. — [Decision Analysis 10(3), 189-199](https://pubsonline.informs.org/doi/fpi/10.1287/deca.2013.0271); [Morse summary](https://stmorse.github.io/journal/odds4.html). READ: snippet (abstract). TYPE: evidence.
- Buchdahl: for an even-money bettor with a true 5% expected value it might take several thousand bets before chance can be confidently ruled out. — [Pinnacle Odds Dropper, CLV article](https://www.pinnacleoddsdropper.com/blog/closing-line-value--clv-demystified-by-expert-joseph-buchdahl). READ: snippet. TYPE: pro opinion.
- Data Golf: below about 5,000 bets randomness still plays a meaningful role. — [Data Golf, Analyzing betting odds](https://datagolf.com/analyzing-betting-odds). READ: snippet. TYPE: pro opinion / evidence. Golf.
- A calculator guide estimates about 2,200 bets to confirm a 4% return at near-even odds and about 35,000 for 1%. — [Compare n' Bet](https://comparenbet.pages.dev/guide-sample-size-significance). READ: snippet. TYPE: weak (consistent with the computed figures below).

### Inferences
- Computed, flat stakes, standard deviation per bet about sqrt(odds - 1): at average odds 2.0 and 780 bets (15 a week for a year) the standard error of yield is 3.6 points, so a true 5% edge still gives about an 8% chance of a losing year and a true 3% edge about 20%. At average odds 3.0 the figures are 16% and 28%. Bets needed for a two-standard-error result on a 5% edge: about 800 at odds 1.5, 1,600 at 2.0, 3,200 at 3.0. This agrees with the skill's own statement that profit proves nothing under roughly 1,000-2,500 bets.
- Because profit is such a slow test and the user rejects closing-line tracking for props, the fastest valid feedback is calibration: log every priced candidate (not just bets) and score model p, market p and blended p against outcomes by log loss. That uses perhaps five to ten times as many rows as bets placed.
- Flat stakes (the skill's validation rule) are in line with Baker and McHale's direction of travel. If stakes are ever varied, scaling down with odds (stake proportional to edge / (odds - 1), then a fraction of that) keeps variance per bet roughly level; with a £10 cap this mostly means smaller stakes on longer prices.
- More bets at a slightly lower average edge is the better trade for learning speed, since information accumulates with the number of independent bets while the cost per mistake is capped by the stake.

### Gaps
- No professional source specific to staking props at soft books was retrieved (Unabated and Buchdahl staking pieces were searched for but not found in results).

---

## 9. Same-game parlays / bet builders and accumulators, and what professionals say about prop closing lines

### Takeaway
Miller and Davidow argue bet builders and parlays are beatable and are good cover, because each leg and each correlation must be priced automatically across a huge menu; the mainstream view is that they are heavily negative value by default. The value case rests on legs that are individually good and correlations the book under-prices; no football-specific or UK evidence was found. On closing lines, Unabated's stated view is that closing-line value on esoteric props is close to meaningless.

### Cited Findings
- "Interception" (2023) argues that products books treat as safe, single-game parlays and in-game bets, can be beaten by informed bettors. — [Unabated review](https://unabated.com/post/interception-book). Miller and Davidow. READ: snippet. TYPE: pro opinion. US.
- Miller devotes a podcast segment to "how to beat same game parlays" and to "price discovery versus math models for making markets". — [The Power Rank, 1 March 2024](https://thepowerrank.com/2024/03/01/podcast-ed-miller-on-beating-the-modern-sports-book/). READ: title/outline only; the method itself was not obtained. TYPE: lead.
- The same authors are reported as arguing parlays have an undeserved "sucker bet" reputation and are good cover for a sharp bettor; parlays compound the edge of their legs, positive or negative. — [How Gambling Works](https://howgamblingworks.substack.com/p/understanding-parlays-americas-favorite); [ETR, The math behind parlay betting](https://establishtherun.com/the-math-behind-parlay-betting/). READ: snippet. TYPE: pro opinion (second-hand). US.
- Main lines (moneyline, spread, total) made up only 11% of same-game parlay legs in the 2021 NFL season; the rest were props and derivatives. — [ETR](https://establishtherun.com/understanding-the-current-ecosystem-of-nfl-player-props/). READ: snippet. TYPE: evidence (source of the figure not seen). US.
- Parlay hold is quoted at over 30% against 5-6% on singles (UNLV data via Covers), and UK bet-builder overround at roughly 10-30% for a three-leg build. — secondary guides, e.g. [Verdecto](https://verdecto.com/guides/bet-builder-correlation-explained), [Gamblitude](https://gamblitude.ai/resources/igaming-glossary/bet-builder/). READ: snippet. TYPE: weak. Note that hold is not the same as theoretical margin.
- A Smart Betting Club episode description says accumulators and player props help serious bettors "stay under the radar". — [Smart Betting Club podcast](https://smartbettingclub.com/the-smart-betting-club-podcast/). READ: snippet. TYPE: pro opinion (speaker not identified). UK.
- Closing lines on props: "the limits are too low for the sharpest of the sharp to make props a significant part" of their action, so "the more esoteric the prop, the more likely its CLV is meaningless"; an Unabated analyst is quoted saying CLV "doesn't mean anything in props". The same piece calls CLV a "truth serum" where it is reliable. — [Unabated, Getting Precise About Closing Line Value](https://unabated.com/post/getting-precise-about-closing-line-value); [video](https://unabated.com/content/videos/you-re-using-closing-line-value-wrong). READ: snippet. TYPE: pro opinion. US.
- A bettor's own stakes can move a low-limit prop line, making the close flatter him. — unnamed blog in the same search. READ: snippet. TYPE: weak.

### Inferences
- Disagreements to flag: (1) Miller and Davidow (builders are beatable, useful cover) against general guidance (strongly negative value by default); the two are compatible if only a small minority of builders qualify. (2) Unabated (prop closing lines near meaningless on thin props) against weaker sources (noisy but still informative). The user's position matches the Unabated view; the skill's "snapshot" and CLV review sections can be demoted to optional without contradicting professional opinion, with calibration as the primary test.
- The skill's builder design (simulate the match once, price the joint outcome, compare with the product of singles, require price at least 10% above fair) is the approach the correlation argument implies. Its stated target, positively correlated legs the book may under-correlate, is the only route to value that the sources describe; the "builder-eligible" rule (legs need not be value singly) relies entirely on that correlation error being larger than the builder's margin, which is unmeasured for UK books.
- For accumulators across matches there is no correlation to exploit, so the Miller/Davidow statement applies directly: value only if the legs are value. The skill's rule that every multiple leg needs positive expected value is consistent with that; requiring model and market p to agree within 5 points on top of a 3% edge is a further filter of the kind discussed in section 4.
- Staying at small stakes on builders and multiples has a secondary benefit named in the sources: that betting pattern looks recreational.

### Gaps
- Miller's actual method for beating same-game parlays was not retrieved (podcast and book not accessible).
- No measured margin or correlation-pricing study for bet365, Sky Bet or Paddy Power football bet builders was found; a search for a Buchdahl analysis returned nothing.
- Nothing was found on Star Lizard, Smartodds, Tony Bloom or Matthew Benham that bears on props; searches for exchange (Betfair, Smarkets, Matchbook) education on props were not run before the search allowance ended.
