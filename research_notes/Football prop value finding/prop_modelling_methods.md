# Statistical methods for pricing football player and team props, and an assessment of the current StatsHub value-finder method (as of 8 December 2026)

**Read this first: how the evidence is labelled, and what could not be accessed.**

- `[SNIPPET]` = I saw only a search-result summary or abstract, not the full text. Numbers under this label need checking against the paper before they are relied on.
- `[FULL]` = I read the full text (only possible for sources hosted on GitHub).
- `[MEASURED]` = I computed the number myself in this session from public data. The scripts are saved in `prop_modelling_methods_scripts/` beside this file (run `prep.py` first). These are direct evidence, but they are one researcher's quick analysis, not peer-reviewed.
- "Direct" = the source states or shows the thing. "Inference" = my reasoning from it. Inferences are kept in their own sub-sections.
- **Access limits.** Page fetching was blocked for every external site tried (arxiv.org, pmc.ncbi.nlm.nih.gov, statsbomb.com, twenty3.sport, nessis.org and others), and the shared web-search budget ran out after about 35 searches. So almost all published papers below are `[SNIPPET]`. Several planned searches never ran (Dixon-Coles decay details, Wheatcroft's GAP ratings, bet-builder suppliers, NFL "defence vs position" studies, Tony ElHabr's meta-analytics numbers, the Leeds bookings paper's results).
- **What I did instead.** Because most of the method's constants are untested placeholders, and the literature rarely gives them, I measured them on three public datasets:
  - **Team data:** a mirror of Football-Data.co.uk, 33,109 matches with shots, shots on target, corners, fouls, yellow cards and odds, in the Premier League, Championship, Bundesliga, Serie A, La Liga and Ligue 1, 2012/13 to 3 September 2026 ([mirror](https://github.com/xgabora/Club-Football-Match-Data-2000-2025), [primary](https://www.football-data.co.uk/)).
  - **Referee data:** Premier League matches with the referee named, 2012/13 to 2025/26, 5,320 matches ([datasets/football-datasets](https://github.com/datasets/football-datasets)).
  - **Player data:** FBref (Opta-supplied) player match logs for the Big 5 leagues ([worldfootballR_data releases](https://github.com/JaseZiv/worldfootballR_data)). The "misc" table (fouls, fouls won, cards, tackles won, crosses, minutes) covers 2017/18 to early 2025/26, 395,489 player-matches. The "summary" table (shots, shots on target, tackles) covers only 2024/25 (1,047 matches, about 60% of that season) plus 174 matches of 2025/26, 37,819 player-matches.
- **Limits of the measured numbers.** Shots, SoT and tackles rest on one partial season. Positions are FBref's six broad groups (striker, winger, attacking mid, central mid, full-back, centre-back), not exact slots. FBref minutes are capped at 90, so stoppage time is not counted. Starters were inferred from row order and minutes. League averages and venue factors were computed on the whole sample, a mild look-ahead. None of this was tested against bookmaker prices.
- **Vocabulary used below.** "Dispersion" (written φ) is variance divided by mean; 1.0 is Poisson. "k" is the shrinkage constant: the number of games at which a player's or team's own rate gets half the weight and the prior gets the other half. "Deviance" is mean Poisson deviance per observation, an out-of-sample error score where lower is better.

---

## 1. Count distributions: what fits each stat, and is a single dispersion of 1.2 reasonable?

### Takeaway
A single dispersion of 1.2 is not supported: it is about right for player shots and tackles, too wide for player SoT, fouls and fouls won (about 1.0 to 1.08), far too narrow for team shots (about 1.6) and team corners (about 1.45), and too wide for team cards, which are under-dispersed (below 1.0). The errors this causes are 2 to 3 percentage points on low lines, which is the size of the edge the method is looking for.

### Cited Findings

**Published and practitioner sources**
- A 2025 study of minute-by-minute shots and corners over 15 seasons in five leagues found Poisson failed both over-dispersion and zero-inflation tests, the negative binomial did not, and chose the negative binomial on fit and BIC. Team-level, not player-level. Skripnikov, Cemek and Gillman, August 2025. `[SNIPPET]`, direct. — [arXiv 2508.04008](https://arxiv.org/pdf/2508.04008)
- Corner counts per match have a variance-to-mean ratio of about 1.19, attributed to corners arriving in clusters; the authors fit a compound (geometric) Poisson and compare it with plain Poisson and negative binomial. Yip and co-author, Journal of the Operational Research Society 2024 (preprint December 2021). `[SNIPPET]`, direct. — [arXiv 2112.13001](https://arxiv.org/pdf/2112.13001)
- A Lund University thesis used negative binomial regression for corners because of over-dispersion, and found its models "not clearly better than a naive model betting consistently on the under". `[SNIPPET]`, direct. — [Lund student paper 9127007](https://lup.lub.lu.se/student-papers/record/9127007)
- Yellow cards per team in the Big 5 leagues, 2018 to 2022 (about 7,500 matches, 129 teams, 171 referees) are under-dispersed; the author uses a bivariate mean-parameterised Conway-Maxwell-Poisson model with a copula for this reason. Pete Philipson, "Yellow fever", reported by the search summary as JRSS Series A 2026. `[SNIPPET]`, direct. — [Newcastle eprint 312598](https://eprints.ncl.ac.uk/312598); slides: [NESSIS 2023](https://www.nessis.org/nessis23/Pete-Philipson-approved.pdf)
- A hobbyist Premier League simulation (2023 to 2026 data, repository dated October 2026) reports team shots over-dispersed with variance/mean 1.95 conditional on team strength (1.32 in a later 2024 to 2026 calibration table), and team goals slightly under-dispersed at 0.83 to 0.92. Author "james" (jnbrooker); no verifiable betting record. `[FULL]`, direct, weak provenance. — [jnbrooker/football-pred](https://github.com/jnbrooker/football-pred)
- A hobbyist player shots model states "shots vary more than a Poisson distribution allows, so a negative binomial is used when it fits the holdout better. This mostly affects the 2+ and 3+ lines." No dispersion value given. badim04, October 2026. `[FULL]`, direct, weak provenance. — [badim04/football-shots-model](https://github.com/badim04/football-shots-model)
- I found no published dispersion estimate for player shots, SoT, fouls or tackles, and no study fitting zero-inflated or Conway-Maxwell-Poisson models to player props. — search record: [arXiv 2508.04008](https://arxiv.org/pdf/2508.04008) was the closest hit

**Measured: player counts** (starters, Big 5; predictive dispersion fitted by maximum likelihood around a rate estimated from the player's other starts that season, shrunk to his position; the method's own form, variance = φ × mean) `[MEASURED]`, direct — [FBref logs via worldfootballR_data](https://github.com/JaseZiv/worldfootballR_data)

| Stat | Player-starts | Best φ, mean minutes assumed | Best φ, actual minutes known | In-sample φ (rate known exactly) |
|---|---|---|---|---|
| Shots | 16,629 | 1.14 | 1.10 | 1.04 |
| Shots on target | 16,629 | 1.04 | 1.02 | 0.98 |
| Tackles | 16,629 | 1.22 | 1.18 | 1.13 |
| Fouls committed | 74,339 | 1.04 | 1.02 | 1.01 |
| Fouls won | 74,339 | 1.08 | 1.04 | 1.00 |
| Tackles won | 74,339 | 1.12 | 1.08 | 1.06 |
| Crosses (not a method stat) | 224,232 | not fitted | not fitted | 1.42 |
| Yellow cards | 222,397 | not fitted | not fitted | 0.93 |

The in-sample column for fouls, fouls won and tackles won uses about 236,000 starts from 2017/18 on; the predictive columns for those stats use 2022/23 on. Player-seasons with 10 or more starts only.

- Dispersion rises with volume for tackles (1.14 for players averaging under 1 a game, 1.24 for those averaging 1.5 to 2.5) and is roughly flat for shots (1.10 to 1.18 across bands). `[MEASURED]` — [same data](https://github.com/JaseZiv/worldfootballR_data)
- Uncertain minutes add only about 0.02 to 0.04 to φ (compare the two middle columns). Most of the gap between in-sample and predictive dispersion is uncertainty about the player's true rate. `[MEASURED]` — [same data](https://github.com/JaseZiv/worldfootballR_data)
- What 1.2 costs on the over 0.5 line, observed frequency against model:

| Stat, line 1+ | Observed | Poisson | NB with φ = 1.2 | NB with best φ |
|---|---|---|---|---|
| Shots | 55.8% | 57.4% | 54.6% | 55.4% |
| Shots on target | 26.9% | 26.7% | 24.8% | 26.3% |
| Tackles | 70.8% | 73.4% | 70.5% | 70.2% |
| Fouls committed | 61.8% | 62.3% | 59.0% | 61.6% |
| Fouls won | 57.9% | 58.8% | 55.8% | 57.5% |

  `[MEASURED]` — [same data](https://github.com/JaseZiv/worldfootballR_data)
- A constant-φ negative binomial (the method's form) fitted as well as or better than the fixed-shape form for every stat (shots log-likelihood −1.26279 against −1.26370). `[MEASURED]` — [same data](https://github.com/JaseZiv/worldfootballR_data)
- SoT given shots behaves close to binomial: Pearson dispersion 1.07 on 8,490 player-matches with at least one shot. `[MEASURED]` — [same data](https://github.com/JaseZiv/worldfootballR_data)

**Measured: team counts per match** (six leagues, 2021/22 to 2025/26, 23,330 team-matches) `[MEASURED]`, direct — [Football-Data mirror](https://github.com/xgabora/Club-Football-Match-Data-2000-2025)

| Stat | Mean | Raw φ | Given match odds | Given odds plus team and opponent season effects | Best predictive φ around a season-to-date model |
|---|---|---|---|---|---|
| Team shots | 12.46 | 2.14 | 1.60 | 1.49 | 1.60 |
| Team SoT | 4.30 | 1.38 | 1.11 | 1.07 | 1.15 |
| Team corners | 4.90 | 1.63 | 1.41 | 1.36 | 1.45 |
| Team fouls | 11.67 | 1.24 | 1.16 | 0.97 | 1.05 |
| Team yellows | 2.01 | 0.95 | 0.92 | 0.87 | below 1 |

- Match totals are less dispersed than single-team counts because the two sides' shots and corners move in opposite directions: match corners 1.16 (this matches Yip's 1.19), match shots 1.37, match yellows 1.11, match fouls 1.36, match goals 1.00. `[MEASURED]` — [same data](https://github.com/xgabora/Club-Football-Match-Data-2000-2025)
- What 1.2 costs on team lines (observed against NB 1.2 against best φ): team shots over 9.5, 69.1% / 71.9% / 69.1%; over 18.5, 12.2% / 10.1% / 12.2%. Team corners over 3.5, 65.3% / 67.6% / 65.3%; over 8.5, 10.8% / 9.3% / 10.9%. Team yellows over 3.5, 13.6% observed against 15.7% Poisson and 17.0% NB 1.2. `[MEASURED]` — [same data](https://github.com/xgabora/Club-Football-Match-Data-2000-2025)

### Inferences
- The method's line "On 0.5 lines Poisson overstates the over; use NB" is true for shots and tackles (Poisson is 1.6 and 2.6 points too high) and false for SoT and fouls, where Poisson is within 0.5 points and NB 1.2 is 2 to 3 points too low. In price terms NB 1.2 makes an SoT 1+ leg look like 4.03 when 3.72 is fair (8% out) and a fouls 1+ leg 1.69 when 1.62 is fair (5% out).
- On low team lines NB 1.2 overstates the over by 2 to 3 points (team shots over 9.5: fair about 1.45, model says 1.39). The `legs` mode hunts short-priced team overs with a 3% EV gate, so this alone can manufacture the whole "edge".
- Player dispersion can be derived instead of assumed. If team shots have dispersion φ_team and a player takes share p of them, thinning gives φ_player ≈ 1 + p × (φ_team − 1). With p = 0.2 and φ_team = 1.6 that is 1.12, matching strikers' measured 1.12; with p = 0.04 it is 1.02, close to centre-backs' 1.06. Add a little for rate uncertainty when the sample is small.
- The method's step "disp from his last 10-15 values if available" is unsafe. For Poisson data the sample variance/mean ratio from 12 games has a standard deviation of roughly √(2/11) ≈ 0.43, so a single player's estimate can land anywhere from 0.4 to 1.9 by chance. Use a fixed value per stat.
- Zero-inflated and Conway-Maxwell-Poisson models look unnecessary for player counts given a starter: observed zero frequencies match Poisson almost exactly when the player's rate and minutes are known (shots 73.2% observed against 73.3%; 48.2% against 48.2%). The "extra zeros" come from not starting or playing few minutes, which belongs in the minutes model. Under-dispersed cards are the one place a CMP-type or simple Bernoulli treatment is justified.

### Gaps
- Shots, SoT and tackles dispersion rests on about 60% of one season. Repeat on the user's own multi-season logs.
- No published benchmark exists for any of these player-level values; the table above is the only evidence I have.
- Dispersion for first-half markets and for shots inside or outside the box was not measured.
- I could not read Yip's or Skripnikov's full text, so their fitted dispersion parameters are not recorded.

---

## 2. Minutes and substitution modelling

### Takeaway
Minutes are the largest single source of avoidable error after the player's base rate: knowing actual minutes cut shots error by 4.5%, about twice what the opponent adjustment achieved. Under five substitutes only 55% of outfield starters finish the match (35% of strikers and wingers), so price off a minutes distribution; using mean minutes overstates over 0.5 by about 1 point for attackers.

### Cited Findings

**Published sources**
- LaLiga: moving from three to five substitutions raised substitutions from 2.9 to 4.2 per team per match, with no change in the time of the first substitution. `[SNIPPET]`, direct; the search summary did not say which result this came from, most likely the first link. — [Int J Sports Med 2023; 44(05): 344-351](https://thieme-connect.de/products/ejournals/abstract/10.1055/a-1982-9808); other candidate: [PMC7844060](https://pmc.ncbi.nlm.nih.gov/articles/PMC7844060)
- World Cups and European Championships: 48% more substitutions under five subs (4.26 against 2.87), with a slight increase in average substitution time; 13.2% of goals were scored by substitutes. `[SNIPPET]`, direct. — [PMC11167463](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11167463/)
- Premier League 2023 to 2026 (hobbyist measurement): starters average 84 minutes; 37% are subbed off, at minute 75 on average (SD 14); 60% of forwards and wingers and 13% of centre-backs are subbed; 4.1 subs used per match, 15 minutes each (median 13). `[FULL]`, direct, weak provenance. — [jnbrooker/football-pred](https://github.com/jnbrooker/football-pred)
- An NBA prop model (transferred from basketball) models minutes "given that he plays" as a mean and a spread, draws minutes once per simulated game and shares the draw across all of the player's stats so they stay correlated. Author ashur-ad, December 2026; anonymous. `[FULL]`, direct, transferred, weak provenance. — [ashur-ad/nba-props-model](https://github.com/ashur-ad/nba-props-model)
- A study of suspension rules found that players one card away from a suspension commit fewer fouls. US Naval Academy working paper 2016-52. `[SNIPPET]`, direct. — [USNA WP 2016-52](https://www.usna.edu/EconDept/RePEc/usn/wp/usnawp52.pdf)

**Measured** (Big 5 outfield starters; FBref minutes capped at 90) `[MEASURED]`, direct — [FBref logs via worldfootballR_data](https://github.com/JaseZiv/worldfootballR_data)

| Era | Starts | Mean minutes | Played full 90 | Off by 60' | Off by 45' |
|---|---|---|---|---|---|
| Three subs, 2017/18 to 2018/19 | 73,030 | 83.8 | 70.7% | 6.8% | 3.2% |
| Premier League, three subs, 2020/21 to 2021/22 | 13,700 | 84.4 | 72.5% | 5.9% | 3.1% |
| Other four leagues, five subs, 2020/21 to 2021/22 | 57,800 | 81.0 | 56.6% | 10.2% | 4.7% |
| All five leagues, five subs, 2022/23 on | 89,560 | 80.9 | 55.5% | 9.8% | 4.7% |

Five-sub era by position:

| Position | Mean minutes | Played full 90 | Off by 60' | Off by 70' | Off by 80' | Median exit minute if subbed (25th to 75th percentile) |
|---|---|---|---|---|---|---|
| Striker | 77.3 | 34.7% | 11.9% | 30.0% | 49.8% | 72 (63 to 80) |
| Winger | 76.8 | 34.5% | 13.8% | 31.6% | 49.5% | 71 (62 to 80) |
| Attacking mid | 76.6 | 31.5% | 12.4% | 32.2% | 52.3% | 71 (63 to 80) |
| Central mid | 80.5 | 54.0% | 10.3% | 22.3% | 34.9% | 71 (61 to 80) |
| Full-back | 82.4 | 63.2% | 8.6% | 16.5% | 26.7% | 73 (61 to 81) |
| Centre-back | 86.1 | 84.6% | 5.3% | 8.2% | 11.8% | 69 (52 to 80) |

- Individual players differ a lot around those averages: among players with 10 or more starts, the 10th to 90th percentile of a player's own mean minutes is 70.7 to 87.0 for attacking mids and 81.4 to 90.0 for centre-backs; the between-player SD is 6 to 7 minutes for attackers. `[MEASURED]` — [same data](https://github.com/JaseZiv/worldfootballR_data)
- Value of minutes knowledge, shots, 14,490 player-starts in 2024/25: deviance 1.1603 with expected minutes, 1.1079 with actual minutes (4.5% lower). The team-level opponent and venue adjustment was worth 2.4% (1.1883 to 1.1603). For fouls won the minutes gain was 2.9%; for fouls committed 1.0%. `[MEASURED]` — [same data](https://github.com/JaseZiv/worldfootballR_data)
- Error from mean minutes instead of the minutes distribution (Poisson, starter, five-sub era): striker at 3.0 shots per 90, P(1+) 92.4% against 91.3% (fair 1.082 against 1.095), P(2+) 72.8% against 71.5%; striker or winger at 2.0 per 90, P(1+) 82.0% against 81.0%, P(2+) 51.2% against 50.7%; central mid at 1.0 per 90, P(1+) 59.1% against 58.6%; centre-back at 0.5 per 90, 38.0% against 37.9%. On 1.5 lines for low-rate players the sign reverses slightly. `[MEASURED]` — [same data](https://github.com/JaseZiv/worldfootballR_data)
- Substitutes produce at much higher per-90 rates than starters in the same position: shots 1.24 to 1.69 times, SoT 1.12 to 1.90 times, tackles 1.24 to 1.60 times, fouls 1.34 to 1.63 times, fouls won 1.14 to 1.30 times, yellow cards 1.42 to 2.23 times. `[MEASURED]` — [same data](https://github.com/JaseZiv/worldfootballR_data)
- Booked players: starters who received a yellow were slightly less likely to finish the match if defenders (centre-backs 83.1% against 86.3%, full-backs 60.5% against 64.4%) and more likely to finish if attackers (strikers 40.8% against 34.1%). Starters who left by half-time had 0.42 yellows per 90 against 0.17 for those who played 90. `[MEASURED]` — [same data](https://github.com/JaseZiv/worldfootballR_data)

### Inferences
- The method's "typical starter exits ~65', ~77', ~85'" misses the main fact: the biggest mass is at full time, and its size depends on position (85% of centre-backs, 35% of strikers). A simple empirical mixture per player (share of his recent starts finished, plus his own exit-minute spread) is enough.
- The mean-minutes error is about 1 point on over 0.5 for high-volume attackers, which is 1.2% of the price at 1.22. That is a third of the 3% leg threshold, always in the direction of overstating the over.
- Super Sub pricing needs the replacement's rate as a substitute, which is 25% to 70% higher per 90 than a starter rate. Pricing the replacement with a starter rate understates Super Sub overs.
- The booked-player numbers are confounded in both directions (staying on longer gives more time to be booked; a booked player is at risk of being taken off). The defender result, which survives the bias that works against it, suggests a real but small early-sub effect of 3 to 4 points. Card timing data would be needed to price it.
- Stoppage time (not in these minutes) lengthens exposure for those who finish, which the per-90 rates already absorb.

### Gaps
- No evidence found on fixture congestion or rotation effects on minutes or rates. badim04 uses rest days and "European game in the last 4 days" as features but reports no effect sizes.
- P(start) modelling before lineups was not researched.
- Whether per-minute rates are flat over a match (late-game shot rates are higher) was not separated from position mix.
- The measured minutes effect on SoT and tackles in price terms was not computed separately.

---

## 3. Share models: a player's share of team shots against an independent per-90 rate

### Takeaway
With team totals forecast from the team's own history, a share model and a per-90 rate model predict equally well (shots deviance 1.1868 against 1.1883). The share model wins when a better team total is available, because a player's count moves one-for-one with his team's total: plugging in the actual team total cut error by 13%.

### Cited Findings

**Published and practitioner sources**
- A thesis on Premier League player shot output builds a match-level expected team shot total and converts it to a player forecast, with expected minutes as a key input, and finds shot output differs systematically by position. `[SNIPPET]`, direct. — [eScholarship item 21j688ph](https://escholarship.org/uc/item/21j688ph)
- jnbrooker's simulation chain is team shots (negative binomial), then the player's share of them (in proportion to expected minutes × shots per 90), then integer shots. It reports that "a player's match-to-match shot share, net of Poisson noise, has a between-match sd of ~0 — the allocation is a plain multinomial, no Dirichlet wobble needed". `[FULL]`, direct, weak provenance. — [jnbrooker/football-pred](https://github.com/jnbrooker/football-pred)
- The same source gives position priors for share of team shots per 90 on the pitch: striker 0.199, attacking mid 0.162, winger 0.157, central mid 0.086, full-back 0.051, centre-back 0.041. `[FULL]`, direct, weak provenance. — [jnbrooker/football-pred](https://github.com/jnbrooker/football-pred)
- Penalties: 0.123 per team-match, 85.5% scored, 97% on target. On-target rate by situation: open play 35.5%, corner 24%, set piece 28%, direct free kick 30%. `[FULL]`, direct, weak provenance. — [jnbrooker/football-pred](https://github.com/jnbrooker/football-pred)
- badim04's model uses both the per-90 form and "the player's share of team shots and penalty duty" as features; a Poisson regression beat a simple "form × usual minutes × opponent" baseline on 2,617 holdout starters (shots deviance 1.32 against 1.57), and 75%-rated 1+ shots picks landed 74%, 85%-rated landed 88%. `[FULL]`, direct, weak provenance, small sample. — [badim04/football-shots-model](https://github.com/badim04/football-shots-model)
- Opta's public player predictions list as inputs opponent strength, home or away, recent involvement, expected minutes, tactical setup and likely position; the model form is not disclosed. `[SNIPPET]`, direct. — [Opta Analyst player stat predictions](https://theanalyst.com/premier-league-player-stat-predictions-opta)

**Measured** (2024/25 Big 5, 14,490 player-starts, rolling priors within the season) `[MEASURED]`, direct — [FBref logs via worldfootballR_data](https://github.com/JaseZiv/worldfootballR_data)

| Model | Shots | SoT | Tackles |
|---|---|---|---|
| Position average × expected minutes | 1.2728 | 0.8334 | 1.4079 |
| Own shrunk per-90 rate × expected minutes | 1.1883 | 0.8055 | 1.3433 |
| Own shrunk share × team's expected total × expected minutes | 1.1868 | 0.8037 | 1.3428 |
| Rate × opponent factor × venue × expected minutes | 1.1603 | 0.7976 | 1.3351 |
| Share × team total with opponent and venue × expected minutes | 1.1589 | 0.7957 | 1.3351 |
| Rate × opponent × venue × actual minutes | 1.1079 | 0.7776 | 1.2809 |
| Share × actual team total × expected minutes | 1.0140 | 0.6943 | 1.2039 |
| Share × actual team total × actual minutes | 0.9696 | 0.6778 | 1.1523 |

- Elasticity of a player's count to the surprise in his team's total: shots 0.97 (SE 0.02), SoT 1.02 (0.03), tackles 0.99 (0.02). `[MEASURED]` — [same data](https://github.com/JaseZiv/worldfootballR_data)
- Within a player-season, a starter's shots correlate +0.18 with the rest of his team's shots (striker 0.21, attacking mid 0.27, winger 0.18, centre-back 0.17) and +0.39 with the team total (striker 0.50). `[MEASURED]` — [same data](https://github.com/JaseZiv/worldfootballR_data)

### Inferences
- Use the share form, but for coherence and for the market anchor, not because it forecasts better on its own. When a bookmaker's team shots line or the match odds give a better team total than the team's averages (section 7 shows they do), a share model passes that information to the player and a stand-alone rate model does not.
- The +0.18 player-to-teammates correlation is what thinning an over-dispersed team total predicts (about 0.19 for a 20% share and team dispersion 1.6), so the method's "binomial thinning of team shots" structure for builders is supported.
- jnbrooker's "no Dirichlet wobble" finding suggests the method's share-noise check (the Beta draw with concentration 12) can be dropped, pending the user's own check.
- Penalty takers need an explicit add-on: about +0.12 shots and +0.12 SoT per match for the nominated taker while on the pitch. For a striker near 0.9 SoT per 90 that is roughly a 13% lift to his SoT mean.

### Gaps
- No peer-reviewed comparison of share against rate models was found.
- Free-kick-taker effects on shots are not quantified anywhere I could read.
- Role or position changes (a winger moved to striker) were not tested.
- The share test used a team total from season averages only; a test with market team-shots lines needs odds data I did not have.

---

## 4. Shrinkage: how fast player and team rates stabilise, and whether k = 10 and k = 25 are sensible

### Takeaway
The method's k = 10 for shots is inside the flat optimum (5 to 10). Its k = 25 for SoT is a little high (10 to 15 is best) and for tackles and fouls is two to five times too high (5 to 12 is best), so it over-shrinks those toward the position average; cards are the opposite and need k of 35 or more. Under-shrinking costs far more than over-shrinking.

### Cited Findings

**Published and practitioner sources**
- Shots per 90 had the strongest year-to-year relationship of the striker metrics tested (R² 0.435); goals per 90 was far weaker (R² 0.048). StatsBomb blog, 2013. `[SNIPPET]`, direct. — [StatsBomb archive, "Randomness and the fog of goals 2"](https://blogarchive.statsbomb.com/articles/soccer/randomness-and-the-fog-of-goals-2/)
- Shot stats still show noise until about seven matches, with a rough estimate of 10 matches for a striker's shot rate; defensive actions settle after about four matches. Twenty3 blog; informal. `[SNIPPET]`, direct. — [Twenty3, "In a new season, when do statistics settle down?"](https://twenty3.sport/?p=2357)
- Players with 900+ minutes in both seasons, Premier League: year-to-year correlation 0.92 for shots per 90 (regression strength "300 minutes-worth"), 0.87 for key passes per 90, 0.64 for xG per shot (30 shots), 0.41 for on-target rate (90 shots), 0.11 for finishing. `[FULL]`, direct, weak provenance. — [jnbrooker/football-pred](https://github.com/jnbrooker/football-pred)
- xG per 90: "a decent chance an ok inference could be made after ~20 games"; about 100 matches for a precise estimate. FPL Review. `[SNIPPET]`, direct. — [FPL Review, xG accuracy](https://fplreview.com/?p=14563)
- Tony ElHabr's "Meta-Analytics for Soccer" (September 2023) computes discrimination and stability for FBref stats, Big 5 2018/19 to 2022/23, following Franks et al. I could not retrieve the values. `[SNIPPET]`. — [ElHabr, Meta-Analytics for Soccer](https://tonyelhabr.rbind.io/posts/soccer-meta-analytics/)

**Measured: player k, in 90s of starts, prior = league-wide position-group average, within one season** (method of moments) `[MEASURED]`, direct — [FBref logs via worldfootballR_data](https://github.com/JaseZiv/worldfootballR_data)

| Stat | Striker | Winger | Att mid | Central mid | Full-back | Centre-back | No position prior |
|---|---|---|---|---|---|---|---|
| Shots | 6.0 | 4.3 | 4.9 | 5.9 | 6.5 | 12.0 | 1.6 |
| Shots on target | 9.3 | 9.2 | 10.6 | 12.4 | 14.7 | 54.6 | 2.9 |
| Tackles | 11.3 | 5.0 | 7.6 | 7.0 | 8.9 | 11.3 | 4.0 |
| Fouls committed | 4.8 | 5.2 | 5.0 | 8.0 | 9.7 | 10.1 | 5.8 |
| Fouls won | 4.3 | 3.7 | 3.4 | 4.4 | 4.8 | 7.2 | 3.0 |
| Tackles won | 10.9 | 7.4 | 11.3 | 9.1 | 10.0 | 11.8 | 5.3 |
| Yellow cards | 38 | 34 | 168 | 80 | 66 | 49 | 40 |

- Out-of-sample check of k (deviance by k, own rate × expected minutes): shots k=0.5 1.2575, k=2 1.2079, k=5 1.1883, k=8 1.1878, k=10 1.1900, k=15 1.1975, k=25 1.2112. SoT k=2 0.8425, k=5 0.8142, k=10 0.8055, k=15 0.8052, k=25 0.8084, k=40 0.8131. Tackles k=2 1.3724, k=5 1.3474, k=8 1.3433, k=12 1.3453, k=25 1.3584. `[MEASURED]` — [same data](https://github.com/JaseZiv/worldfootballR_data)
- On-target share (SoT divided by shots) barely differs between players within a position: true SD 0.04 to 0.055, equivalent to k of 78 shots for strikers, 139 for wingers, 102 to 110 for midfielders, and no detectable skill difference among centre-backs. `[MEASURED]` — [same data](https://github.com/JaseZiv/worldfootballR_data)
- Split-half reliability over halves of about 13.5 starts (6,095 player-seasons with 20+ starts): fouls committed per 90, 0.67 (0.64 within position); fouls won per 90, 0.80 (0.74); yellow cards per 90, 0.31 (0.26). `[MEASURED]` — [same data](https://github.com/JaseZiv/worldfootballR_data)

**Measured: team k, in matches, within one season, prior = league average** (six leagues, 2015/16 to 2025/26) `[MEASURED]`, direct — [Football-Data mirror](https://github.com/xgabora/Club-Football-Match-Data-2000-2025)

| Stat | k for "for" | k for "against" | True between-team spread (CV) |
|---|---|---|---|
| Shots | 6.5 | 6.8 | 15% |
| Shots on target | 6.8 | 12.2 | 20% for, 16% against |
| Corners | 14.6 | 14.2 | 14% |
| Fouls | 9.5 | 12.0 | 9 to 10% |
| Yellow cards | 33.8 | 30.1 | 11 to 12% |
| Goals | 8.8 | 19.5 | 29% for, 20% against |

### Inferences
- The method's team shrink of n/(n+10) is in a sensible range for shots (measured about 7) and too light for corners (about 14) and cards (about 30). One constant for every team stat is the weak point, not the value 10.
- The method prices SoT as "shots mean × shrunk on-target share". The share should be shrunk very hard (k of roughly 100 shots toward the position value), and centre-backs should simply get the position value. If the method's "SoT k = 25" is 25 games it is too heavy for a direct SoT rate; if it is 25 shots on the share it is far too light.
- A player's previous-season rate is a much better prior than a position average (year-to-year r of 0.92 for shots per 90 in jnbrooker's data). The method allows "or his 40-start rate" as the prior; that should be the default whenever it exists, with position average reserved for new players.
- The method's shrinkage sensitivity rule (reprice at k = 0, 5, 10 and require an edge at all three) uses k = 0, which is the worst model tested here by a wide margin (shots deviance 1.2575 at k = 0.5 against 1.188 at k = 5 to 8). The rule is a reasonable robustness filter but k = 0 is not a credible alternative; a band around the stat's own optimum (for example half and double) tests the same thing with models that could be true.
- Card history alone is nearly useless at the sample sizes the method uses: at k = 50 a full season of 30 starts gets 38% weight.

### Gaps
- All player k values are within-season and treat the true rate as fixed; k against a prior-season prior was not measured.
- The method's prior is "position-group average for his team", which I did not test; a team-specific prior has far fewer players behind it.
- ElHabr's stability numbers and any American Soccer Analysis stabilisation study were not retrieved.
- Shots, SoT and tackles k rest on one partial season (1,861 player-seasons).

---

## 5. Opponent adjustment: team-level conceded stats and position-vs-opponent splits

### Takeaway
A team-level opponent factor carries its full weight and should stay. The position-vs-opponent split carries 0% to 10% of its face value once the team-level factor is in, and applying it the way step 7 specifies made out-of-sample error worse for every stat tested (shots, tackles, fouls committed, fouls won, tackles won). Restricting it to the same venue made it weaker, not stronger.

### Cited Findings

**Published and practitioner sources**
- A fantasy-data vendor states that when it backtested NBA defence-vs-position data it was "mostly noise and not overly predictive", and points to pace, team defensive rating, usage and recent form instead. No method or sample published. `[SNIPPET]`, transferred from basketball, weak (vendor claim). — [fantasyteamadvice.com DvP page](https://fantasyteamadvice.com/nba/dvp)
- RotoWire takes the opposite view, that defence-vs-position trends become "increasingly reliable" as a season goes on; FantasyPros notes the tools force each player into one position and that its own example samples are small. Opinion pieces. `[SNIPPET]`, transferred, weak. — [RotoWire](https://www.rotowire.com/basketball/article/dfs-basketball-101-defense-vs-position-strategies-31305); [FantasyPros](https://fantasypros.com/2020/07/paying-attention-to-defense-in-dfs-lineup-building-fantasy-basketball)
- jnbrooker's design principle: "compare what a defence allows with league average and shrink toward league; a season of splits is noisy". Opponent adjustment is applied at team level only (shots allowed against league, shrunk; block and on-target ratio for SoT; fouls drawn for cards). `[FULL]`, direct, weak provenance. — [jnbrooker/football-pred](https://github.com/jnbrooker/football-pred)
- badim04 includes team and player head-to-head features "pulled toward 'no effect' until there are a few meetings", and says head-to-head "can only show its value once past seasons are in". No measured benefit reported. `[FULL]`, direct, weak provenance. — [badim04/football-shots-model](https://github.com/badim04/football-shots-model)
- I found no football study of matchup or position-vs-opponent factors for player props. — closest hit: [Opta Analyst player stat predictions](https://theanalyst.com/premier-league-player-stat-predictions-opta), which names opponent "defensive or disciplinary tendencies" as an input without evidence

**Measured: team-level opponent factor** (opponent's conceded per match against league average, shrunk n/(n+10), applied to the player's rate; the coefficient is how much of the factor the data supports, where 1 = all of it and 0 = none) `[MEASURED]`, direct — [FBref logs via worldfootballR_data](https://github.com/JaseZiv/worldfootballR_data)

| Stat | Player-starts | Coefficient on team-level opponent factor (SE) | Venue coefficient (SE) |
|---|---|---|---|
| Shots | 14,490 | 1.15 (0.07) | +0.213 (0.016), home ×1.24 |
| Shots on target | 14,490 | 0.89 (0.11) | +0.206 (0.028) |
| Tackles | 14,490 | 1.11 (0.10) | −0.006 (0.014) |
| Fouls committed | 173,981 | 0.90 (0.03) | −0.007 (0.005) |
| Fouls won | 173,981 | 1.02 (0.03) | +0.015 (0.005) |
| Tackles won | 173,981 | 0.83 (0.03) | −0.012 (0.005) |

**Measured: position-vs-opponent factor, an emulation of step 7** (opponent's last 8 matches this season; players starting against them in the same position group; actual divided by those players' own expected; then shrunk n/(n+20) toward the team factor and capped at ±15% as the method says) `[MEASURED]`, direct — [same data](https://github.com/JaseZiv/worldfootballR_data)

| Stat | Venue filter | Coefficient once team factor is in (SE) | Deviance before | Deviance with step 7 factor | Noise in the raw factor (SD of log) |
|---|---|---|---|---|---|
| Shots | all | 0.04 (0.02) | 1.1594 | 1.1663 | 0.39 |
| Shots | same venue | −0.01 (0.02) | 1.1498 | 1.1584 | 0.45 |
| Tackles | all | 0.10 (0.02) | 1.3356 | 1.3390 | 0.33 |
| Tackles | same venue | 0.09 (0.02) | 1.3325 | 1.3351 | 0.36 |
| Fouls committed | all | 0.105 (0.008) | 1.1749 | 1.1775 | 0.30 |
| Fouls committed | same venue | 0.083 (0.007) | 1.1742 | 1.1773 | 0.33 |
| Fouls won | all | 0.084 (0.008) | 1.1718 | 1.1756 | 0.33 |
| Fouls won | same venue | 0.054 (0.007) | 1.1703 | 1.1751 | 0.35 |
| Tackles won | all | 0.082 (0.008) | 1.1887 | 1.1917 | 0.36 |
| Tackles won | same venue | 0.057 (0.007) | 1.1887 | 1.1927 | 0.38 |

- Even at the best-fitting weight the gain was tiny: fouls committed 1.1749 to 1.1735, fouls won 1.1718 to 1.1708. `[MEASURED]` — [same data](https://github.com/JaseZiv/worldfootballR_data)
- This emulation was more generous than step 7: it pooled a whole position group (median 12 to 16 player-games behind each factor, against the method's roughly 5 to 8 for one exact slot) and used each comparison player's full-season rate as his baseline instead of his last 10. `[MEASURED]` — [same data](https://github.com/JaseZiv/worldfootballR_data)

### Inferences
- Step 7 as written gives the factor a weight of n/(n+20), about 0.2 to 0.3 at 5 to 8 player-games and 0.44 at 16. The data support 0.00 to 0.10. A raw factor whose noise is 30% to 45% then routinely hits the ±15% cap in a random direction. Exact-slot matching at smaller n can only be noisier.
- The method's own example ("1 of 5 RCBs won 1+ foul at the Bernabéu this season") is five observations of a roughly 55% event; its standard error is about 22 points.
- The same-venue restriction halves the sample and loses signal in every test. Whatever is real in the factor is not venue-specific.
- The team-level coefficient of 1.15 for shots suggests the n/(n+10) shrink is slightly heavy there, consistent with the team k of about 7 in section 4.
- Step 7 is also the most expensive step (about 11 tool calls per finalist). Dropping it to an occasional diagnostic costs nothing measurable and frees most of a scan's call budget.
- The "long-range shooter scaled by opponent's outside-box shots conceded" and similar mechanism splits in step 4 are further small-sample opponent splits of the same kind; by analogy they probably add little beyond the team-level factor, but I did not test them.

### Gaps
- Exact slot (right centre-back against right centre-back) could not be tested; FBref gives position, not side.
- Shots and tackles used one partial season; the fouls tests used seven seasons and are much firmer.
- No NFL or peer-reviewed NBA study was retrieved; the transferred evidence is vendor opinion only.
- A strong tactical mismatch known from news (a named full-back against an elite dribbler) is a different kind of information and is not covered by these tests.

---

## 6. Home advantage after 2020, by stat

### Takeaway
The assumed 1.08 / 0.92 is too small for shots, SoT and corners (measured about 1.11 / 0.90 since 2021/22) and has the wrong sign for cards (0.93 / 1.07) and no effect for fouls (0.985 / 1.015). Home advantage in these stats collapsed in the empty-stadium season and has fully returned.

### Cited Findings

**Published sources**
- Premier League without crowds: home teams won 0.7 fewer corners, took 1.3 fewer shots and 0.4 fewer shots on target per match; far fewer fouls were given against away teams, while home teams fouled more but received similar numbers of yellows. McCarrick and colleagues (Leeds and Northumbria), 2021. `[SNIPPET]`, direct. — [Northumbria press release](https://www.northumbria.ac.uk/about-us/news-events/news/football-without-the-fans-new-study-reveals-effect-of-empty-stadiums-during-pandemic/); [PMC8422080](https://pmc.ncbi.nlm.nih.gov/articles/PMC8422080)
- European top flights without spectators: the home-away differences were "eliminated (if not reversed)" for fouls, yellow cards and red cards and "clearly decreased" for shots and shots on target. PLOS ONE 2021. `[SNIPPET]`, direct. — [PLOS ONE](https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0248590)
- A Scientific Reports study put the fall in the home shot advantage at about 1.35 shots per game and the corners fall at about 0.80. `[SNIPPET]`, direct. — [Nature Scientific Reports, 2021](https://www.nature.com/articles/s41598-021-00784-8)
- Premier League 2023 to 2026: home sides take 14.4 shots to the away side's 11.9 (×1.21) at identical xG per shot (0.125 against 0.124) and a slightly lower on-target rate (×0.96). "Home advantage is volume." `[FULL]`, direct, weak provenance. — [jnbrooker/football-pred](https://github.com/jnbrooker/football-pred)
- I found no published study of these ratios for 2021 to 2026 with crowds back. — search record: [PMC9261922](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9261922/) covers the restricted-attendance season only

**Measured: home divided by away, six leagues pooled** `[MEASURED]`, direct — [Football-Data mirror](https://github.com/xgabora/Club-Football-Match-Data-2000-2025)

| Era | Matches | Shots | SoT | Corners | Fouls | Yellows | Goals |
|---|---|---|---|---|---|---|---|
| 2012/13 to 2018/19 | 16,642 | 1.243 | 1.244 | 1.263 | 0.965 | 0.862 | 1.305 |
| 2019/20 | 1,979 | 1.210 | 1.203 | 1.218 | 0.959 | 0.878 | 1.222 |
| 2020/21, empty stadia | 2,676 | 1.120 | 1.141 | 1.109 | 1.018 | 0.988 | 1.134 |
| 2021/22 to Sept 2026 | 11,812 | 1.227 | 1.218 | 1.239 | 0.970 | 0.867 | 1.232 |

Since 2021/22 by league:

| League | Shots | SoT | Corners | Fouls | Yellows |
|---|---|---|---|---|---|
| Premier League | 1.209 | 1.182 | 1.200 | 0.966 | 0.866 |
| Championship | 1.239 | 1.219 | 1.243 | 0.954 | 0.834 |
| Bundesliga | 1.241 | 1.271 | 1.248 | 0.970 | 0.886 |
| Serie A | 1.202 | 1.170 | 1.243 | 0.958 | 0.845 |
| La Liga | 1.270 | 1.304 | 1.302 | 1.003 | 0.920 |
| Ligue 1 | 1.196 | 1.175 | 1.196 | 0.975 | 0.858 |

- Equivalent symmetric venue factors (home / away), all six leagues since 2021/22: shots 1.108 / 0.903, SoT 1.104 / 0.906, corners 1.113 / 0.899, fouls 0.985 / 1.015, yellows 0.931 / 1.074, goals 1.110 / 0.901. `[MEASURED]` — [same data](https://github.com/xgabora/Club-Football-Match-Data-2000-2025)
- Player level: home adds about 24% to a player's shots and 23% to SoT relative to away, and nothing to tackles, fouls committed or tackles won (coefficients within ±0.015). `[MEASURED]` — [FBref logs via worldfootballR_data](https://github.com/JaseZiv/worldfootballR_data)
- The method as written (1.08 / 0.92, k = 10, average of season and venue models) is biased by −0.37 shots for home teams and +0.28 for away teams, and −0.18 / +0.17 corners. If the same factor is applied to cards and fouls the bias is +0.37 / −0.23 yellows and +1.2 / −1.0 fouls. `[MEASURED]` — [Football-Data mirror](https://github.com/xgabora/Club-Football-Match-Data-2000-2025)

### Inferences
- The method lists "expected team shots, shots inside/outside box, corners, cards" as outputs of the team anchor and gives one venue factor. If that factor reaches cards or fouls it points the wrong way. Use a factor per stat.
- League differences are modest (shots 1.20 to 1.27); a per-league factor is a refinement, a per-stat factor is essential.
- A team-specific venue effect is not worth modelling: see section 12, where the venue-split model lost to the all-venue model on every stat.

### Gaps
- Leagues outside these six, cup ties and European matches were not measured.
- Shots inside or outside the box and first-half splits by venue were not measured.

---

## 7. Game state and match odds: deriving team prop means from prices

### Takeaway
Match odds are strong predictors of team volumes and the method has no explicit term for them. For corners and SoT the 1X2 and over/under 2.5 prices alone beat the team's own for-and-against averages out of sample; combining the two was best for every stat. Favourites shoot and win corners more; underdogs and low-scoring matches draw more cards.

### Cited Findings

**Published and practitioner sources**
- Fifteen seasons of minute-by-minute data: score differential, red-card differential, home or away, pre-match win probability and game minute were all statistically significant for shots (and in most cases for corners); offensive output declines as the score differential moves from −3 to +3, and the red-card effect is larger still. Shots and corners taken while trailing are discounted by factors of 0.70 to 0.90 in the authors' adjustment. Skripnikov, Cemek and Gillman, 2025; a 2026 follow-up does the same for xG and SoT. `[SNIPPET]`, direct. — [arXiv 2508.04008](https://arxiv.org/pdf/2508.04008); [Journal of Sports Analytics 2026](https://journals.sagepub.com/doi/10.1177/22150218261454824)
- Teams leading by one take 46.6% of shots and 47.85% of shots on target, yet score 52.94% of goals. StatsBomb blog, one season. `[SNIPPET]`, direct. — [StatsBomb archive, "Score Effects"](https://blogarchive.statsbomb.com/articles/soccer/score-effects/)
- Top five leagues 2017/18, 9,256 match segments: leading teams "consistently underperformed in terms of blocked shots and corner kicks". `[SNIPPET]`, direct. — [Frontiers in Psychology 2023](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2023.1223369/full)
- Premier League 2023 to 2026, relative to a side's own average: trailing sides shoot at ×1.13 with 0.110 xG per shot, level ×1.00 at 0.121, leading ×0.87 at 0.147; on-target rates 31.5%, 33.1%, 36.8%. Goals per minute are nearly flat across states. Shots are near zero-sum between the sides (correlation −0.39 raw, −0.16 given strength); goals are independent (−0.015). `[FULL]`, direct, weak provenance. — [jnbrooker/football-pred](https://github.com/jnbrooker/football-pred)
- Yip uses cross-market betting odds as covariates to improve corner forecasts. `[SNIPPET]`, direct. — [arXiv 2112.13001](https://arxiv.org/pdf/2112.13001)
- Buraimo, Forrest and Simmons (2010) found that apparent referee favouritism in cards may reflect "excessive and illegal aggressive behaviour by players in teams that are behind in score". `[SNIPPET]`, direct. — [Lancaster eprint 45039](https://eprints.lancs.ac.uk/id/eprint/45039)

**Measured: odds-only model** (Poisson regression of a team's count on supremacy = its devigged win probability minus its lose probability, the devigged probability of over 2.5 goals, venue and league; 2021/22 to 2025/26) `[MEASURED]`, direct — [Football-Data mirror](https://github.com/xgabora/Club-Football-Match-Data-2000-2025)

| Change in the odds | Shots | SoT | Corners | Fouls | Yellows |
|---|---|---|---|---|---|
| Supremacy up by 0.30 | ×1.17 | ×1.21 | ×1.18 | ×0.97 | ×0.94 |
| P(over 2.5) from 0.45 to 0.65 | ×1.10 | ×1.19 | ×1.05 | ×0.90 | ×0.89 |

- Illustration, home team, P(over 2.5) = 0.52, draw held near 25%: at a 15% win chance the model gives about 10.0 shots, 3.8 corners and 2.11 yellows; at 45%, 13.8, 5.3 and 1.87; at 75%, 18.4, 7.1 and 1.67. `[MEASURED]`, approximate grid — [same data](https://github.com/xgabora/Club-Football-Match-Data-2000-2025)

**Measured: odds against team averages, out of sample** (fitted on 2014/15 to 2020/21, tested on 2021/22 to 2025/26, 23,330 team-matches) `[MEASURED]`, direct — [same data](https://github.com/xgabora/Club-Football-Match-Data-2000-2025)

| Model | Shots | SoT | Corners | Fouls | Yellows |
|---|---|---|---|---|---|
| League average × venue only | 1.9827 | 1.3633 | 1.6090 | 1.1889 | 1.0580 |
| Team for × opponent against (best recency weighting) | 1.6428 | 1.2061 | 1.4919 | 1.0654 | 1.0349 |
| Match odds only | 1.6592 | 1.1918 | 1.4807 | 1.1651 | 1.0470 |
| Odds plus team averages | 1.6054 | 1.1780 | 1.4610 | 1.0595 | 1.0301 |

- In the combined model the weight on the team-averages term was 0.85 for shots, 0.72 for corners, 0.62 for SoT and about 1.0 for fouls and yellows; the over/under term was −0.54 for yellows and −0.28 for fouls. `[MEASURED]` — [same data](https://github.com/xgabora/Club-Football-Match-Data-2000-2025)
- Team cards are barely predictable from team data: the best model removed only 2.6% of the deviance of "league average × venue" (no referee in this model). Shots: 19%. Corners: 9%. Fouls: 11%. `[MEASURED]` — [same data](https://github.com/xgabora/Club-Football-Match-Data-2000-2025)

### Inferences
- The method says "Favourites and high totals mean more attacking volume" but builds the mean only from for-and-against ratios. Adding a supremacy and totals term is the best-supported single improvement to the team anchor: about 2% to 3% lower error on shots, SoT and corners, and it is free because `getMatchOdds` is already called.
- "High totals mean more volume" is true for shots (+10%) and SoT (+19%) and close to false for corners (+5%). High totals mean fewer cards and fouls (about −10%).
- Pre-match game state is already inside the odds: a heavy favourite will spend more time leading, which lowers its late shot rate, and the supremacy coefficient nets that out. A separate per-player "game-state dependent" adjustment from 10 to 15 games (step 4) risks double counting and is fitted on very little data.
- Trailing sides shoot more but worse (lower on-target rate), so game state moves shots more than SoT.
- Because team cards are so hard to predict, team-card "edges" from team averages deserve the most suspicion of any market here.

### Gaps
- I could not read the Skripnikov paper's coefficient tables, so exact per-goal multipliers are not recorded; the 0.70 to 0.90 range comes from a search summary.
- No corner, shot or card market prices were available, so I could not test whether these models beat bookmaker lines.
- In-play or half-specific effects were not measured.

---

## 8. Referee effects on cards and fouls; derby and stakes effects

### Takeaway
Referee effects are real but small and slow to learn in the Premier League: the true spread between referees is about 6% for yellows and 4% for fouls, and a referee's card rate needs roughly 80 to 95 matches before it deserves half the weight. A 10-game referee sample should get about 10% weight. I found no usable effect size for derbies or end-of-season stakes.

### Cited Findings

**Published sources**
- Dawson, Dobson, Goddard and Wilson (JRSS Series A, 2007), Premier League 1996 to 2003: the hypothesis that the incidence of disciplinary sanction does not vary between referees is rejected; home-team bias also varies between referees. Uses Poisson and negative binomial models, including bivariate versions. `[SNIPPET]`, direct. — [OUP, JRSS A 170(1)](https://academic.oup.com/jrsssa/article/170/1/231/7085267)
- Philipson, Big 5 2018 to 2022: teams and referees are "similarly heterogeneous" in yellow cards; Serie A referees are the least variable; home and away yellows are positively associated in every league (Kendall's tau-b from 0.08 in Ligue 1 to 0.18 in the Bundesliga). `[SNIPPET]`, direct. — [Newcastle eprint 312598](https://eprints.ncl.ac.uk/312598); [NESSIS 2023 slides](https://www.nessis.org/nessis23/Pete-Philipson-approved.pdf)
- Dean Markwick's hierarchical Poisson model of yellow cards on 6,636 English league matches from 2015/16 (blog, October 2018): referees with few games "have a major shift in their rate for the partially pooled model", veterans barely move; a Poisson model was judged adequate for match card totals. No effect sizes printed in the text. `[FULL]`, direct. — [dm13450.github.io](https://dm13450.github.io/2018/10/24/Referee-Cautions.html)
- Ferrari and De Luca (Journal of Sports Analytics, 2026) model the chance a player gets at least one yellow with a mixed-effects logistic regression and referee random effects, with a second step for escalation to a second yellow. Found by one search and not by a second; unverified. `[SNIPPET]`. — [SAGE](https://journals.sagepub.com/doi/10.1177/22150218261504093)
- Empty stadia: referees cautioned visiting players less, "by over a third of a yellow card per match". `[SNIPPET]`, direct; the search summary did not name the paper, and this link is my best match from its result list. — [Stirling research file](https://www.stir.ac.uk/research/hub/file/1969461)
- German stadia with running tracks: home teams attract more yellow and red cards than in grounds with the crowd closer. Buraimo, Forrest and Simmons 2010. `[SNIPPET]`, direct. — [Lancaster eprint 45039](https://eprints.lancs.ac.uk/id/eprint/45039)
- A Tübingen working paper studies derby effects in German football; I could not see its card results. `[SNIPPET]`. — [Tübingen, "Beating thy Neighbor"](https://uni-tuebingen.de/de/34459)
- A betting guide calls the referee's cards per game "the largest single factor". Tipster-style content; no fitted weights. Weak. `[SNIPPET]`. — [Statsbench blog](https://blog.statsbench.com/yellow-card-prediction-guide/)

**Measured** (Premier League 2012/13 to 2025/26, 5,320 matches, 43 referees with 5+ matches) `[MEASURED]`, direct — [datasets/football-datasets](https://github.com/datasets/football-datasets)

| Quantity | Yellow cards | Fouls |
|---|---|---|
| True SD of the referee multiplier, raw | 6.4% | 3.9% |
| True SD after removing the two teams' season averages | 5.8% | 3.5% |
| Matches needed for half weight on the referee's own rate | 79 (95 after team adjustment) | 42 (51) |
| Raw range across referees with 50+ matches | 0.78 to 1.20 | 0.90 to 1.10 |
| Correlation of a referee's rate one season to the next (196 pairs, mean 22 matches a season) | 0.20 | 0.38 |

- League-wide card levels move a lot between seasons: Premier League yellows per match were 2.87 in 2020/21, 3.40 in 2021/22, 4.17 in 2023/24, 4.05 in 2024/25 and 3.75 in 2025/26; yellows per foul rose from about 0.15 before 2020 to 0.17 to 0.19 since 2021. `[MEASURED]` — [same data](https://github.com/datasets/football-datasets)
- For comparison, the true spread between teams within a season is 11% to 12% for yellows and 9% to 10% for fouls. `[MEASURED]` — [Football-Data mirror](https://github.com/xgabora/Club-Football-Match-Data-2000-2025)

### Inferences
- Shrink the referee factor as (n × referee ratio + k × 1) / (n + k) with k about 80 for cards and 45 for fouls, where n is his matches in that competition. The method's `getReferee (recentGames 10)` gets a weight near 10 / 90 = 11%; a raw 10-game referee average will mostly be noise.
- A plausible referee multiplier for cards therefore sits between about 0.90 and 1.10 for almost every Premier League official, even though raw career averages span 0.78 to 1.20.
- The baseline matters more than the referee: a "league average" from an older season can be 20% off the current level. Always use the current season's league card rate.
- My Premier League estimate (referee spread about half the team spread) is smaller than Philipson's "similarly heterogeneous" across the Big 5. The Premier League's small professional referee group may be more uniform than other leagues', and pooling 14 seasons may hide drift. Treat k = 80 as a Premier League figure and expect smaller k (more referee signal) elsewhere.

### Gaps
- Derby, rivalry and stakes effects on cards: no effect size found. This has to be measured (flag derbies in the user's own data and fit a single coefficient).
- Referee effects outside the Premier League were not measured.
- Referee effects on an individual player's card probability, and referee-by-team interactions, were not found.
- I could not read Dawson et al. or Philipson in full, so their variance estimates are not recorded.

---

## 9. Corners: the best published and measured models

### Takeaway
Model team corners from match odds plus slow-moving team for-and-against averages, with a per-team dispersion near 1.4 and a negative link between the two sides' corners; the match total is then close to 1.16 to 1.19. Corners follow shots closely within a match, more closely than the method's simulation assumes.

### Cited Findings

**Published sources**
- Yip and co-author: a compound Poisson (geometric-Poisson) regression in which corners arrive in clusters; variance/mean about 1.19; a varying shape parameter captures serial correlation between matches; cross-market odds improve predictions; the league average corner count enters with a negative effect; a betting simulation table shows returns of roughly 4.7% and 5.6% for two variants (setup unconfirmed). `[SNIPPET]`, direct. — [arXiv 2112.13001](https://arxiv.org/pdf/2112.13001)
- Lund thesis: negative binomial corner models did not clearly beat always backing the under. `[SNIPPET]`, direct. — [Lund student paper 9127007](https://lup.lub.lu.se/student-papers/record/9127007)
- Corners respond to game context like shots do: score differential, red cards, venue, pre-match win probability and minute are significant in the vast majority of cases. `[SNIPPET]`, direct. — [arXiv 2508.04008](https://arxiv.org/pdf/2508.04008)
- Leading teams underperform on blocked shots and corner kicks. `[SNIPPET]`, direct. — [Frontiers in Psychology 2023](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2023.1223369/full)
- Predicted shots on target, shots off target and corners are informative for forecasting match results. Wheatcroft. `[SNIPPET]`, direct. — [arXiv 2001.09097](https://ar5iv.arxiv.org/html/2001.09097)
- I found no published corner model using crosses or blocked shots as predictors. — closest hit: [Patreon Excel tutorial using shots and possession](https://www.patreon.com/ExcelLADZ/posts/predicting-using-94652720), weak

**Measured** (six leagues, 2021/22 to 2025/26) `[MEASURED]`, direct — [Football-Data mirror](https://github.com/xgabora/Club-Football-Match-Data-2000-2025)
- A team's corners against its own shots in the same match: correlation 0.53 raw, 0.46 after removing what the odds explain. 0.395 corners per shot on average; each extra shot goes with 0.30 extra corners.
- Home corners against away corners: −0.26 raw, −0.20 after odds. A team's shots against the opponent's corners: −0.30 raw, −0.20 after odds.
- A team's corners against its own goals: 0.01 raw, −0.11 after odds. Match corners against match goals: −0.02.
- Team corners dispersion 1.41 given odds, 1.45 around a season-to-date model; match-total corners 1.16.
- Supremacy +0.30 multiplies corners by 1.18; P(over 2.5) from 0.45 to 0.65 multiplies them by only 1.05.
- Odds alone (deviance 1.4807) beat team averages (1.4919); both together 1.4610. The team shrink constant for corners is about 14 matches, twice that of shots.
- Best recency half-life for corners is 20 to 40 matches (section 12).

### Inferences
- A workable corner model without event data: log(mean) = log(league average × venue factor) + a × supremacy + b × P(over 2.5) + c × log(shrunk team ratio × shrunk opponent ratio), with roughly a = 0.24, b = 0.08, c = 0.72 from the combined fit, priced with a negative binomial at φ about 1.4 per team.
- For match-total corner lines, simulate the two sides with a negative link or price the total directly at φ about 1.16 to 1.2. Summing two independent team distributions at φ 1.4 would overstate the spread of the total.
- Corners and goals are essentially unrelated in total, and a team's corners fall slightly when it scores more than expected (it leads and stops attacking). A builder that treats "team corners over" and "team to win or score" as positively linked is assuming something the data does not show.
- The published "always back the under" result and the method's own note that overs carry the margin point the same way.

### Gaps
- Blocked shots and crosses as corner predictors: no evidence found; the user's Opta-style data would allow a direct test.
- I could not confirm Yip's betting results or covariate coefficients.
- First-half corner models were not researched.

---

## 10. Player card probability models

### Takeaway
A player's card chance is best built from position, his fouls rate, minutes, the opponent's tendency to draw fouls, the match odds and a heavily shrunk referee factor; his own card history adds little because it is too noisy. Published work models it as a logistic regression with referee random effects.

### Cited Findings

**Published sources**
- Mixed-effects logistic regression for "at least one yellow" per player-match with referee random effects, plus a separate conditional step for a second yellow. Ferrari and De Luca 2026; unverified beyond the abstract. `[SNIPPET]`. — [SAGE](https://journals.sagepub.com/doi/10.1177/22150218261504093)
- StatsBomb 2024 conference paper proposes an expected yellow card (xYC) probability per player, calibrated with logistic regression; players committing more dangerous fouls are booked after fewer fouls. `[SNIPPET]`, direct. — [StatsBomb, "The coach's dilemma"](https://blogarchive.statsbomb.com/uploads/2024/11/Research-Paper-StatsBomb-2024.pdf)
- A Poisson model for fouls combined with a logistic model for cards; players one card from suspension commit fewer fouls. `[SNIPPET]`, direct. — [USNA WP 2016-52](https://www.usna.edu/EconDept/RePEc/usn/wp/usnawp52.pdf); see also [CEPR column](https://cepr.org/voxeu/columns/impact-suspension-rules-fouls-football-case-study-premier-league)
- A Leeds working paper applies modified Dixon-Coles models to team bookings and cites a Weibull count model for better fit. Results not seen. `[SNIPPET]`. — [White Rose eprint 229624](https://eprints.whiterose.ac.uk/id/eprint/229624/1/Modelling_bookings_in_association_football.pdf)
- jnbrooker's card page: yellows per 90 "heavily regressed toward position", Poisson on minutes, opponent adjustment by fouls drawn per match (shrunk); no referee effect in version 1. `[FULL]`, direct, weak provenance. — [jnbrooker/football-pred](https://github.com/jnbrooker/football-pred)

**Measured** (Big 5 starters, 2022/23 on unless stated) `[MEASURED]`, direct — [FBref logs via worldfootballR_data](https://github.com/JaseZiv/worldfootballR_data)

| Position | Yellows per 90 | Fouls per 90 | Yellows per foul | Chance of a yellow per start |
|---|---|---|---|---|
| Central mid | 0.240 | 1.38 | 0.174 | 21.1% |
| Centre-back | 0.204 | 0.96 | 0.212 | 19.0% |
| Full-back | 0.189 | 1.05 | 0.180 | 17.0% |
| Winger | 0.158 | 1.13 | 0.140 | 13.3% |
| Attacking mid | 0.159 | 1.18 | 0.135 | 13.3% |
| Striker | 0.143 | 1.26 | 0.114 | 12.1% |

- Chance of a yellow by the player's fouls in that match: 0 fouls 4.0%, 1 foul 19.2%, 2 fouls 29.0%, 3 fouls 34.8%, 4 fouls 36.7%, 5 or more 43.7% (89,560 starts).
- Split halves of a season (about 13.5 starts each, 6,095 player-seasons): a player's cards per 90 in one half correlates 0.31 with his cards per 90 in the other (0.26 within position). His fouls per 90 in one half predicts his cards per 90 in the other just as well: 0.30 (0.30 within position).
- Shrinkage constant for a player's own card rate against his position average: 34 to 80 starts for most positions (168 for attacking mids).
- Player yellow counts are under-dispersed (0.93), as expected for an event that mostly happens at most once.
- Substitutes are booked at 1.4 to 2.2 times the per-90 rate of starters.
- Team level: a team's yellows correlate 0.33 with its own fouls after odds, 0.18 with the opponent's yellows, and about 0.03 to 0.05 with the opponent's shots or corners. Underdogs and low-total matches see more cards (section 7).

### Inferences
- A practical structure: P(card) = 1 − exp(−rate × minutes / 90), with rate = position yellows-per-foul × the player's shrunk fouls per 90 × opponent fouls-drawn factor × odds factor × shrunk referee factor × current-season league level, then blended lightly with his own card rate at k of 40 or more. This uses the stable input (fouls, reliability 0.67) to predict the noisy one (cards, 0.31).
- Because fouls predict cards about as well as cards do, both should be used; neither alone is enough.
- The method lists "opponent dribblers" nowhere and I found no evidence for or against a dribbler effect. The team-level "opponent fouls won" factor (coefficient 0.90 on fouls committed, section 5) is the supported version of that idea.
- Card overs should be priced with Poisson or a Bernoulli, never with NB 1.2, which fattens a tail that is thinner than Poisson.

### Gaps
- No market-efficiency study of player card prices was found.
- Dribbler or direct-opponent effects on a defender's card chance: no evidence found; must be measured.
- Suspension-threshold effects (a player on four yellows) are documented only in an abstract; size unknown.
- Card timing, needed for "booked then subbed" and second-yellow risk, was not available.

---

## 11. Correlation for same-game multiples

### Takeaway
Simulating from shared latent factors, as the method does, is a sound approach and thinning team shots to players is supported by the data. But the method's specific factor loadings understate the link between a team's shots and its corners by more than half and under-disperse corners, and it omits several measured links (the two sides' corners, the two sides' cards, fouls and cards).

### Cited Findings

**Published and industry sources**
- A November 2026 basketball paper (transferred) fits a Gaussian copula to joint player box-score stats, refitted before each game: the independence model "systematically under predicts the observed frequency of joint exceedance"; the copula and a simple empirical joint-frequency method are both well calibrated, with the copula slightly better when training games are few. `[SNIPPET]`, direct, transferred. — [arXiv 2611.10152](https://arxiv.org/pdf/2611.10152)
- A bookmaker's public guide says same-game parlays are priced with its own correlation model, not by multiplying legs, and that some props are excluded when the model cannot price their correlation; its example shows a positively correlated three-leg bet paying $46 to $58 on $10 against $70 under independence. Marketing material. `[SNIPPET]`, direct. — [Caesars guide](https://www.caesars.com/sportsbook-and-casino/betting-guide/same-game-parlay)
- A Substack claims the Gaussian copula is "the most widely deployed copula in sports trading engines" and estimates bet-builder overround at 15% to 20% on a three-leg build; no sources given. Weak, unverified. `[SNIPPET]`. — [sharpbetsclub Substack](https://sharpbetsclub.substack.com/p/the-bet-builder-margin-trap-event)
- jnbrooker's engine uses a latent "dominance" draw so the two sides' shots are negatively correlated (SD 0.16) plus a small independent wobble (0.10), and a game-state feedback; it notes "an NFL-style shared tempo draw would give a positive shot correlation", which the data contradict. `[FULL]`, direct, weak provenance. — [jnbrooker/football-pred](https://github.com/jnbrooker/football-pred)
- The NBA model by ashur-ad draws minutes once per simulated game and shares them across a player's stats so they stay correlated. `[FULL]`, direct, transferred, weak provenance. — [ashur-ad/nba-props-model](https://github.com/ashur-ad/nba-props-model)
- I found no peer-reviewed paper on pricing football bet builders. — nearest: [arXiv 1811.03931](https://arxiv.org/pdf/1811.03931) (in-play pricing with independent Poisson goals, no multi-leg products)

**Measured: correlations between counts in the same match** (six leagues, 2021/22 to 2025/26; "after odds" removes what the 1X2 and over/under prices predict) `[MEASURED]`, direct — [Football-Data mirror](https://github.com/xgabora/Club-Football-Match-Data-2000-2025)

| Pair | Raw | After odds |
|---|---|---|
| Team shots, same team's corners | 0.53 | 0.46 |
| Team shots, same team's SoT | 0.66 | 0.59 |
| Team shots, same team's goals | 0.27 | 0.13 |
| Team SoT, same team's goals | 0.57 | 0.49 |
| Team corners, same team's goals | 0.01 | −0.11 |
| Home shots, away shots | −0.32 | −0.20 |
| Home corners, away corners | −0.26 | −0.20 |
| Team shots, opponent's corners | −0.30 | −0.20 |
| Home yellows, away yellows | 0.18 | 0.18 |
| Home fouls, away fouls | 0.09 | 0.04 |
| Team fouls, same team's yellows | 0.36 | 0.33 |
| Team shots, opponent's yellows | 0.05 | 0.05 |
| Team goals, same team's yellows | −0.10 | −0.04 |
| Home goals, away goals | −0.07 | 0.02 |

- Match totals: corners with goals −0.02; corners with shots 0.34; yellows with fouls 0.40; yellows with goals −0.04; shots with goals 0.25.
- Player with team (within player-season): a starter's shots correlate 0.39 with his team's total shots (striker 0.50, attacking mid 0.53, winger 0.43, centre-back 0.31) and 0.18 with his team-mates' shots. `[MEASURED]` — [FBref logs via worldfootballR_data](https://github.com/JaseZiv/worldfootballR_data)

### Inferences
- **What the method's simulation implies against what is measured.** With the shared gamma factor at variance 0.05, team shots mean 12.5 and corners mean 4.9:
  - Team shots dispersion: implied 1 + 12.5 × 0.05 ≈ 1.6. Measured 1.6. Good at the top of the method's stated 0.03 to 0.06 range; at 0.03 it is 1.4, too low.
  - Team corners dispersion (corners use the factor to the power 0.7): implied about 1.12. Measured 1.36 to 1.45. Too low.
  - Team shots with team corners: implied about 0.20. Measured 0.46. Far too low.
  - Team shots with opponent shots (opponent uses the factor to the power −0.5): implied about −0.21. Measured −0.20. Good.
- Corners are generated mechanically by shots (blocks and saves go out for corners), not only by shared tempo. Simulating corners as a thinning of shots plus an independent part reproduces both the 0.46 link and the higher dispersion; a shared tempo factor alone cannot.
- Consequence for the builders the method likes best ("player shots + his team's corners over", "CB shots + team corners over", "team shots + team corners"): the model understates the joint probability, so it quotes fair odds that are too long and will reject builders that are fair. This errs on the safe side but hides the correlation edge the method is trying to find.
- If a player's link to team corners runs only through team shots, a striker's shots-to-team-corners correlation would be roughly 0.5 × 0.46 ≈ 0.23. This is an inference; I could not join player logs to corner counts.
- Missing structure worth adding: negative link between the two sides' corners (−0.20); positive link between the two sides' cards (+0.18, consistent with Philipson's 0.08 to 0.18); fouls driving cards within a team (+0.33); a single minutes draw per player shared across his legs.
- Copula against simulation: a Gaussian copula needs a correlation per pair of legs, which the table above supplies for team legs; a mechanistic simulation keeps identities (SoT ≤ shots, player ≤ team) and handles conditional legs naturally. With correct loadings either would do. The independence shortfall documented in the basketball paper is the reason neither can be skipped.
- The method's instruction to calibrate each simulated marginal to the market before computing the joint is sound and should stay.

### Gaps
- How UK bookmakers actually price builders is not documented in any source I could verify; the Substack claims are unsourced.
- Player-to-corners, player-to-cards and cross-team player correlations were not measured.
- No football evidence on whether books under- or over-price positive correlation; the method's planned "builder price divided by product of singles" log is the right way to find out.
- Whether these correlations differ for first-half legs was not measured.

---

## 12. Recency weighting, season-to-season carryover, transfers and league strength

### Takeaway
For team stats the best weighting is slow: an exponential half-life of 10 to 20 matches for shots and fouls and 20 to 40 for corners and cards, carried across the summer break. That beat season-to-date averages, and short windows of 3 to 5 matches were clearly worse. Splitting by venue also made things worse.

### Cited Findings

**Published and practitioner sources**
- The Dixon and Coles (1997) time-decay constant, tuned on match results, corresponds to a half-life of about one year. Reported second-hand by a 2026 paper. `[SNIPPET]`, indirect. — [arXiv 2605.16066](https://arxiv.org/pdf/2605.16066)
- A final-standings model uses a "half period" of 390 days, cited as optimal in prior work. `[SNIPPET]`, direct. — [arXiv 2101.10597](https://arxiv.org/pdf/2101.10597)
- A shot-success (finishing) model found a half-life of 60 days best among those tried. `[SNIPPET]`, direct. — [arXiv 2101.02104](https://arxiv.org/pdf/2101.02104)
- badim04 weights player form with a half-life of 3 games alongside a slower long-run rate, and has a script to compare half-lives of 1, 2, 3, 5 and 8; no comparison results published. `[FULL]`, direct, weak provenance. — [badim04/football-shots-model](https://github.com/badim04/football-shots-model)
- jnbrooker: player shots per 90 carries over between seasons at r = 0.92; "a player's volume is his own within a few matches; his finishing never is". Every rate is weighted by "a season curve times a per-team match decay". `[FULL]`, direct, weak provenance. — [jnbrooker/football-pred](https://github.com/jnbrooker/football-pred)
- A paper on forecasting the effect of a player transfer exists ("Transfer Portal", arXiv 2201.11533); I could not retrieve its findings. `[SNIPPET]`. — [arXiv 2201.11533](https://arxiv.org/pdf/2201.11533)

**Measured: team stats, out-of-sample deviance by weighting scheme** (test seasons 2021/22 to 2025/26, 23,330 team-matches; prediction = league average × venue × shrunk team-for ratio × shrunk opponent-against ratio) `[MEASURED]`, direct — [Football-Data mirror](https://github.com/xgabora/Club-Football-Match-Data-2000-2025)

| Weighting | Shots | SoT | Corners | Fouls | Yellows |
|---|---|---|---|---|---|
| Season to date, reset each summer | 1.6607 | 1.2272 | 1.5154 | 1.0824 | 1.0420 |
| Half-life 3 matches | 1.7125 | 1.2565 | 1.5414 | 1.0994 | 1.0471 |
| Half-life 5 | 1.6682 | 1.2322 | 1.5230 | 1.0808 | 1.0435 |
| Half-life 10 | 1.6384 | 1.2113 | 1.5022 | 1.0652 | 1.0384 |
| Half-life 20 | 1.6427 | 1.2061 | 1.4919 | 1.0653 | 1.0349 |
| Half-life 40 | 1.6621 | 1.2092 | 1.4906 | 1.0762 | 1.0345 |
| All history, equal weight | 1.7303 | 1.2344 | 1.5104 | 1.1283 | 1.0450 |

**Measured: venue split** (matches where both teams had 5+ games that season, 20,270 team-matches) `[MEASURED]`, direct — [same data](https://github.com/xgabora/Club-Football-Match-Data-2000-2025)

| Model | Shots | SoT | Corners | Fouls | Yellows |
|---|---|---|---|---|---|
| All matches, measured venue factor, stat-specific k | 1.6278 | 1.2094 | 1.5070 | 1.0613 | 1.0402 |
| Venue-split (team at this venue, opponent at the other) | 1.6914 | 1.2407 | 1.5328 | 1.0893 | 1.0469 |
| Average of the two | 1.6389 | 1.2122 | 1.5100 | 1.0660 | 1.0411 |
| Method as written: 1.08/0.92, k = 10, average of the two | 1.6606 | 1.2177 | 1.5192 | 1.1750 | 1.0973 |

### Inferences
- A flat "last 10" window has an average age of about 5 matches and behaves like a half-life of roughly 4 to 5, which the table shows is worse than season-to-date. The method's `getTeamPerformance (last 10)` inputs are therefore too short as the main estimate; they are fine as a cross-check.
- Carrying last season forward helps most in the first 10 or so matches, exactly when the n/(n+10) shrink is otherwise falling back on a league average.
- The method's step 3 averages a "season model" with a "venue model". The venue model halves the sample for no gain, and the average is worse than the season model alone on all five stats. Drop the venue model and use a per-stat league venue factor.
- For players, the high year-to-year carryover of shots per 90 argues for a long memory with the previous season as the prior. A 3-game form half-life (badim04) is unsupported by anything I could verify, and the team-level result (short windows lose) is a warning against it.
- For transfers and league changes, the supportable default is: keep the player's share and role-based rates only when his position is unchanged, rebuild the team total from the new team, and widen the uncertainty (smaller effective sample) until 5 to 10 starts are in. This is my inference; no numbers found.

### Gaps
- Optimal recency weighting for player rates was not measured (the shots data is one partial season). It has to be measured on the user's own logs.
- League-strength conversion factors for these stats: nothing retrieved.
- Promoted teams and new managers were not treated separately.
- Dixon and Coles' original parameter was not checked against the primary source.

---

## 13. Cheap calibration checks one person can run without closing prices

### Takeaway
Every constant in the method can be tested on historical match logs alone, with walk-forward predictions scored by log loss, Brier score, reliability bins and one regression per adjustment factor. Beating a naive baseline this way is necessary but not sufficient: the one honest model-against-market comparison I could read found the market still won.

### Cited Findings
- An NBA prop model (transferred, anonymous, December 2026) beat a last-10-games Poisson baseline clearly (points CRPS 3.45 against 3.81 on 44,500 player-games) and still lost to the devigged closing market on 120,503 props (Brier 0.256 against 0.247). A market-plus-model blend fitted on one season and tested on the next gave the model a weight of 0.07. The author's conclusions: "Beating a naive baseline is easy; beating a market is not", and "Measure probability quality, not hit rate" (one subset showed +1.4% ROI with a confidence interval including zero while closing line value was clearly negative). `[FULL]`, direct, transferred, weak provenance. — [ashur-ad/nba-props-model](https://github.com/ashur-ad/nba-props-model)
- The same source: the best closing price across nine books returned −0.5% to −1% on model picks, against a 6.8% margin at a single book. `[FULL]`, direct, transferred. — [ashur-ad/nba-props-model](https://github.com/ashur-ad/nba-props-model)
- badim04 stores every prediction with a timestamp and reports, per line, picks hit against picks expected (75%-rated 1+ shots landed 74%; 85%-rated landed 88%; 2,617 holdout starters). `[FULL]`, direct, weak provenance. — [badim04/football-shots-model](https://github.com/badim04/football-shots-model)
- jnbrooker scores every model "date by date out of sample" against a trailing average and reports mean absolute error, bias, CRPS, 10-to-90 coverage and Brier; at team level its 1X2 log loss was 0.929 to 1.026 against the closing market's 0.900 to 1.014, capturing "~85–90% of the market's information over base rates". `[FULL]`, direct, weak provenance. — [jnbrooker/football-pred](https://github.com/jnbrooker/football-pred)
- The Gaussian-copula basketball paper evaluates joint predictions with log loss and calibration plots against independence and empirical benchmarks. `[SNIPPET]`, direct, transferred. — [arXiv 2611.10152](https://arxiv.org/pdf/2611.10152)
- The checks below were all run in this session on free data in a few hundred lines of Python, which shows they are feasible for one person. `[MEASURED]` — scripts beside this file; data: [worldfootballR_data](https://github.com/JaseZiv/worldfootballR_data), [Football-Data mirror](https://github.com/xgabora/Club-Football-Match-Data-2000-2025)

### Inferences
A minimal test kit, in order of value:
1. **Walk-forward log.** For each historical player-start, build the model mean using only earlier matches, then record the model probability for each line (1+, 2+, 3+) and whether it hit. Score with log loss and Brier; compare with two baselines: position average, and the player's own shrunk rate with nothing else.
2. **Reliability table.** Bin model probabilities (for example 10 bins) and compare with hit rates, separately per stat and per line. This is where a wrong dispersion shows up: the 1+ bins run low or high in a consistent direction.
3. **Factor regression.** For any multiplicative adjustment (opponent, position-vs-opponent, referee, mechanism, venue), fit a Poisson regression of the outcome on log(factor) with the rest of the model as an offset. A coefficient near 1 means the factor earns its full weight, near 0 means noise. This is the single cheapest way to decide whether step 7 or the mechanism classification stays, and it is how sections 5 and 7 were produced.
4. **Dispersion fit.** Fit φ by maximum likelihood around the walk-forward means, per stat. Refit yearly.
5. **Constant sweeps.** Re-score at several k values, half-lives and venue factors, as in sections 4, 6 and 12.
6. **Blend weight.** Once the forward log has both model and market probabilities, regress outcomes on logit(model) and logit(market). The fitted weights replace the untested 0.6 / 0.4.
- Sample sizes: the standard error of a hit rate in one bin is √(p(1−p)/n). To see a 2-point miscalibration at p = 0.7 with two standard errors needs about 2,100 observations in that bin. Historical logs supply this easily (a season of one league has about 7,500 outfield starts); a forward bet log of 150 to 300 does not, which is why the historical backtest should come first.
- Cluster by match when computing uncertainty; players in the same match are correlated (section 11).
- The transferred NBA result is a caution for the method's 0.6 model / 0.4 market blend. It is not directly comparable (a sharp multi-book close against a UK second-best retail price with an assumed 7% margin), but it is the only measured blend weight I found and it is 0.07, not 0.6.

### Gaps
- No football player-prop study compares a model with closing prices; the user's own forward log is the only way to get this.
- Whether StatsHub exposes enough history per player to run the walk-forward log at scale was not checked.
- Proper scoring of builders (joint events) needs far more data than singles; no shortcut found.

---

## 14. Where the current method is likely wrong, over-complicated or missing something

### Takeaway
The structure (team anchor, shrunk player rate, minutes, count distribution, simulation for builders) matches what the better practitioner models do. The weaknesses are in the constants and in two steps that add noise: step 7 (position-vs-opponent) and the venue-split team model. The most valuable additions are a match-odds term in the team anchor and stat-specific dispersion.

### Cited Findings

**Likely wrong (constants or direction)**

| # | Method element | What the evidence says | Size of the error | Evidence |
|---|---|---|---|---|
| 1 | Venue factor 1.08 / 0.92 for team means | Shots 1.108 / 0.903, SoT 1.104 / 0.906, corners 1.113 / 0.899, fouls 0.985 / 1.015, yellows 0.931 / 1.074 | Home shots −0.37, away +0.28 per match; wrong sign if used for cards | `[MEASURED]` section 6 |
| 2 | One dispersion of 1.2 for everything | Player: shots 1.14, SoT 1.04, tackles 1.22, fouls 1.04, fouls won 1.08. Team: shots 1.6, corners 1.45, SoT 1.15, fouls 1.05, yellows below 1 | SoT 1+ 2 points low; fouls 1+ 3 points low; team shots and corners low lines 2 to 3 points high | `[MEASURED]` section 1 |
| 3 | "Disp from his last 10-15 values" | A 12-game variance/mean ratio has a sampling SD near 0.43 | Per-player dispersion is mostly noise | Inference, section 1 |
| 4 | "On 0.5 lines Poisson overstates the over; use NB" as a general rule | True for shots and tackles; false for SoT and fouls | As row 2 | `[MEASURED]` section 1 |
| 5 | Step 7 weight n/(n+20), cap ±15% to ±30% | Supported weight is 0.00 to 0.10; same-venue filter weakens it | Out-of-sample error rose on all five stats tested | `[MEASURED]` section 5 |
| 6 | Average of season model and venue model | Venue model is worse on every stat; the average is worse than the season model alone | Shots deviance 1.6389 against 1.6278 | `[MEASURED]` section 12 |
| 7 | Player k: SoT 25, tackles and fouls 25 | Best k: SoT 10 to 15, tackles about 8, fouls 5 to 10, fouls won 3 to 7. Shots k = 10 is fine | Tackles deviance 1.3584 at k = 25 against 1.3433 at k = 8 | `[MEASURED]` section 4 |
| 8 | Team shrink n/(n+10) for every stat | About 7 for shots, 14 for corners, 30 for cards | Small for shots; cards under-shrunk threefold | `[MEASURED]` section 4 |
| 9 | Referee via `getReferee (recentGames 10)` with no stated shrink | Needs about 80 matches for half weight (cards); year-to-year r = 0.20 | A raw 10-game referee factor is about 90% noise | `[MEASURED]` section 8 |
| 10 | Builder simulation: corners = Poisson(mean × g^0.7) | Implies shots-corners correlation about 0.20 and corner dispersion about 1.12; measured 0.46 and 1.4 | Joint probabilities of shots-plus-corners builders understated | `[MEASURED]` section 11 |
| 11 | Final p = 0.6 model + 0.4 market | Untested; the only measured blend I found (NBA, sharp close) gave the model 0.07 | Unknown; must be measured | `[FULL]`, transferred, weak, section 13 |

**Over-complicated (cost without demonstrated benefit)**
- Step 7 costs about 11 tool calls per finalist and is required for every pick. Evidence: row 5. — [FBref logs via worldfootballR_data](https://github.com/JaseZiv/worldfootballR_data)
- The venue-split model doubles the `getTeamPerformance` work for a worse forecast. Evidence: row 6. — [Football-Data mirror](https://github.com/xgabora/Club-Football-Match-Data-2000-2025)
- The share-noise Beta check in the builder simulation: one practitioner source measured between-match share noise of about zero beyond Poisson, and my thinning check agrees. — [jnbrooker/football-pred](https://github.com/jnbrooker/football-pred)
- The mechanism classification (set-piece, long-range, box, game-state) from 10 to 15 starts: I found no published or practitioner evidence for or against it, and its opponent sub-splits resemble step 7. Untested, not refuted. — nearest evidence: [jnbrooker/football-pred](https://github.com/jnbrooker/football-pred) (on-target rate differs by situation: corner 24%, open play 35.5%)

**Missing**
- A match-odds term in every team mean (supremacy and total goals). Lowers error 2% to 3% beyond team averages; for corners and SoT the odds alone beat the averages. — [Football-Data mirror](https://github.com/xgabora/Club-Football-Match-Data-2000-2025)
- Stat-specific direction for totals and favourites: high totals add little to corners (+5%) and reduce cards and fouls (about −10%); underdogs get more cards. — [same data](https://github.com/xgabora/Club-Football-Match-Data-2000-2025)
- Slow recency weighting with carryover from last season (half-life 10 to 40 matches), in place of last-10 windows. — [same data](https://github.com/xgabora/Club-Football-Match-Data-2000-2025)
- A minutes distribution by position and player (55% of outfield starters finish; 35% of strikers), and separate, higher per-90 rates for substitutes when pricing Super Sub books. — [FBref logs via worldfootballR_data](https://github.com/JaseZiv/worldfootballR_data)
- A card model built on fouls rate and position, with the current season's league card level as the base. — [same data](https://github.com/JaseZiv/worldfootballR_data); [datasets/football-datasets](https://github.com/datasets/football-datasets)
- A penalty-taker add-on (about +0.12 shots and SoT per match). — [jnbrooker/football-pred](https://github.com/jnbrooker/football-pred)
- Previous-season rate as the default player prior, and a heavy shrink (about 100 shots) on on-target share. — [jnbrooker/football-pred](https://github.com/jnbrooker/football-pred); [FBref logs via worldfootballR_data](https://github.com/JaseZiv/worldfootballR_data)
- In the builder simulation: corners driven by shots, a negative link between the two sides' corners, a positive link between the two sides' cards, fouls driving cards, one minutes draw per player. — [Football-Data mirror](https://github.com/xgabora/Club-Football-Match-Data-2000-2025)
- A historical walk-forward backtest before any forward CLV test (section 13). — [ashur-ad/nba-props-model](https://github.com/ashur-ad/nba-props-model)

**Supported as it stands**
- Opponent stats always in the team mean: the team-level opponent factor earns a coefficient of 0.83 to 1.15 across six stats. — [FBref logs via worldfootballR_data](https://github.com/JaseZiv/worldfootballR_data)
- Shrinking player rates at all (k = 0.5 was the worst setting tested), and k = 10 for shots. — [same data](https://github.com/JaseZiv/worldfootballR_data)
- Negative binomial at about 1.2 for player shots and tackles. — [same data](https://github.com/JaseZiv/worldfootballR_data)
- Thinning team shots to players in the builder simulation, and the opponent-shots loading of −0.5. — [same data](https://github.com/JaseZiv/worldfootballR_data); [Football-Data mirror](https://github.com/xgabora/Club-Football-Match-Data-2000-2025)
- "Never use raw accuracy %" for SoT. — [same data](https://github.com/JaseZiv/worldfootballR_data)
- Pricing each player on his own starts, not sub appearances. — [same data](https://github.com/JaseZiv/worldfootballR_data)
- "Prefer unders when quoted" for corners is consistent with the Lund thesis result. — [Lund student paper 9127007](https://lup.lub.lu.se/student-papers/record/9127007)
- Judging by calibration and closing line value, not profit, at these sample sizes. — [ashur-ad/nba-props-model](https://github.com/ashur-ad/nba-props-model)

### Inferences
- Several of these errors push the same way on the method's favourite bets. Short-priced overs on team shots and corners (the `legs` pool) are overstated by the 1.2 dispersion (2 to 3 points) and, for attackers' 0.5 lines, by mean minutes (about 1 point). Against a 3% leg threshold and a 5% single threshold these are not second-order.
- Others push the opposite way: SoT 1+ and fouls 1+ are understated by 2 to 3 points, so the method is probably rejecting some fair or good prices on those lines.
- Order of work that the evidence supports, cheapest first: (1) per-stat venue factors and dispersion, a table lookup; (2) drop the venue model and make step 7 optional; (3) add the odds term to the team anchor; (4) per-stat k; (5) minutes mixture; (6) rebuild the corners part of the builder simulation; (7) run the walk-forward backtest on the user's own data to confirm or overturn every number here.
- None of the measured numbers has been tested against bookmaker prices. They say the model would describe the world better, not that it would beat the market; section 13's transferred evidence says those are different things.

### Gaps
- The mechanism classification, the "CB shots = thinning of team corners" rule and the first-half rules were not tested.
- The 7% margin assumption and the second-best-price anchor are market questions outside this brief and were not assessed.
- Player-level results for shots, SoT and tackles come from one partial season in five leagues; lower leagues and cups, where the user also bets, may differ.
- Exact-slot matchups, derby effects, fixture congestion, transfers and league-strength adjustments remain unmeasured and unsourced.
- To verify the `[SNIPPET]` items, the session would need network access to arxiv.org, pmc.ncbi.nlm.nih.gov, academic.oup.com, blogarchive.statsbomb.com, twenty3.sport, tonyelhabr.rbind.io, eprints.ncl.ac.uk and nessis.org, and a fresh web-search allowance.
